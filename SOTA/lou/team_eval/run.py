"""Pipeline stages called by colab_team_eval.ipynb: setup → (closed-book K for non-team models) → trial → dev → eval → score.

Every stage writes under ``OUT_ROOT/<model_key>/`` and skips files that already exist, so a disconnected
runtime resumes by re-running the notebook from the top. Nothing outside that folder is written.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from . import config as C
from .data import load_dev_base, load_set, md5_file, resolve_paths
from .model import Engine, env_record, import_upstream_hook, prepare_weights, set_determinism, write_json
from .prompts import PromptBuilder, load_prompt_modules


@dataclass
class Ctx:
    S: dict
    P: dict
    spec: C.ModelSpec
    layer: int
    eng: Engine
    pb: PromptBuilder
    hook: object
    SC: object
    out: str
    meta: dict
    alphas: list
    orders: tuple
    _sets: dict = field(default_factory=dict)
    _K: dict = field(default_factory=dict)

    def data(self, name):
        if name not in self._sets:
            self._sets[name] = load_set(self.P, name)
        return self._sets[name]

    def K(self, name):
        if name not in self._K:
            cb = None
            if self.spec.key != C.TEAM_LABEL_MODEL:
                f = self.out + f"cb/{name}_cb.parquet"
                assert os.path.exists(f), f"{name}: closed-book K 파일 없음 → cb_stage를 먼저 실행 ({f})"
                cb = pd.read_parquet(f)
            self._K[name] = self.SC.k_labels(name, self.data(name), self.P, self.spec.key, cb)
        return self._K[name]


def _stamp():
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


# ------------------------------------------------------------------ setup
def setup(S: dict, PATHS: dict) -> Ctx:
    set_determinism()
    P = resolve_paths(PATHS)
    spec = C.MODELS[S["MODEL_KEY"]]
    layer = int(S.get("LAYER") if S.get("LAYER") is not None else spec.layer)

    spec_ = importlib.util.spec_from_file_location("lou_team_scoring", P["SCORING_PY"])
    SC = importlib.util.module_from_spec(spec_); spec_.loader.exec_module(SC)
    sc_md5 = md5_file(P["SCORING_PY"])
    if S.get("SCORING_MD5"):
        assert sc_md5 == S["SCORING_MD5"], f"채점 모듈 md5 {sc_md5} ≠ 설정 {S['SCORING_MD5']}"

    PP, PP3, prompt_md5 = load_prompt_modules(P)
    rev = S.get("REVISION")
    if spec.key == C.TEAM_LABEL_MODEL and rev is None:      # team runs pin the revision in P9 manifest_cell1.json
        rev = json.load(open(P["P9"] + "steer_v3/env/manifest_cell1.json"))["model_revision"]
    path, rev_got = prepare_weights(spec, P["MODEL_DRIVE_ROOT"], rev)
    eng = Engine(spec, path, S.get("BATCH_SIZE", 16))
    pb = PromptBuilder(eng.tok, spec, PP, PP3); pb.check_order()
    hook, no_compile = import_upstream_hook(S["UPSTREAM_SRC"]); no_compile()

    out = P["OUT_ROOT"] + spec.key + "/"
    os.makedirs(out, exist_ok=True)
    meta = dict(env=env_record(eng, rev_got), scoring=dict(path=P["SCORING_PY"], md5=sc_md5, version=SC.VERSION),
                prompts=prompt_md5, layer=layer, upstream_hook="run_resid_projection_ablation._layer_hook_with_vector",
                paths={k: v for k, v in P.items()})
    write_json(out + f"env_{_stamp()}.json", meta)
    _log(f"준비 완료 | {spec.hf_id}@{rev_got[:7]} | layer {layer} | BS {eng.bs} | 출력 {out}")
    _log(f"채점 모듈 {SC.VERSION} md5 {sc_md5} | 프롬프트 {prompt_md5}")
    return Ctx(S, P, spec, layer, eng, pb, hook, SC, out, meta, list(S.get("ALPHAS") or C.ALPHAS), tuple(S.get("ORDERS") or C.ORDERS))


# ------------------------------------------------------------------ closed-book K for non-team models
def cb_stage(ctx: Ctx, sets=None):
    """Own closed-book outputs for models other than the team label model (team CB prompt, greedy)."""
    if ctx.spec.key == C.TEAM_LABEL_MODEL:
        _log("팀 기존 K 라벨 사용 (Llama) → closed-book 생성 건너뜀"); return
    from .make_cb_labels import make_cb
    for name in sets or sorted(set(C.DEV_OF.values()) | set(C.EVAL_SETS)):
        make_cb(ctx, name)


# ------------------------------------------------------------------ direction
def direction(ctx: Ctx, data: str, order: str, dev: pd.DataFrame, K: np.ndarray, path: str | None):
    """v = mean(clean) − mean(conflict) over dev K+ questions, C− inputs only (upstream _load_resid_vectors)."""
    if path and os.path.exists(path):
        z = np.load(path); return z["v"], dict(n=int(z["n"]), norm=float(np.linalg.norm(z["v"])), file=path, md5=md5_file(path))
    sel = (K == 1) & (dev.C.values == "C-")
    q, c = dev.question.values[sel], dev.ctx_text.values[sel]
    assert sel.sum() > 0, f"{data}: K+C− 행이 없다"
    Hc = ctx.eng.capture_last([ctx.pb.build(order, x, None) for x in q], ctx.layer)          # clean = closed-book
    Hw = ctx.eng.capture_last([ctx.pb.build(order, x, y) for x, y in zip(q, c)], ctx.layer)  # conflict = C− context
    v = (Hc.mean(0) - Hw.mean(0)).astype(np.float32)
    info = dict(n=int(sel.sum()), norm=float(np.linalg.norm(v)))
    if path:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        np.savez(path, v=v, n=sel.sum(), qids=dev.qid.values[sel], layer=ctx.layer, order=order)
        info.update(file=path, md5=md5_file(path))
    return v, info


def _gen_rows(ctx: Ctx, df: pd.DataFrame, order: str, v, alpha: float) -> pd.DataFrame:
    prompts = [ctx.pb.build(order, q, c) for q, c in zip(df.question, df.ctx_text)]
    with ctx.eng.steer(ctx.hook, v, alpha, ctx.layer):
        res = ctx.eng.gen(prompts, df.rid.values)
    return pd.DataFrame(dict(rid=df.rid.values, qid=df.qid.values, C=df.C.values,
                             raw=[r for r, _ in res], n_tok=[k for _, k in res]))


def _pick(cur: pd.DataFrame, col: str) -> float:
    """Max of ``col``; ties → smaller |α| → smaller α (fixed before any evaluation)."""
    c = cur.assign(_a=cur.alpha.abs()).sort_values([col, "_a", "alpha"], ascending=[False, True, True])
    return float(c.iloc[0].alpha)


def _gate(ctx: Ctx, data: str, order: str, d0: pd.DataFrame):
    """α=0 output vs the stored team dev base (Llama, NQ/CF dev only)."""
    if ctx.spec.key != C.TEAM_LABEL_MODEL or data == "p8s":
        return None
    b = load_dev_base(ctx.P, data, order)
    same = (d0.raw.str.strip().values == b.reindex(d0.rid).astype(str).str.strip().values)
    return dict(match=float(same.mean()), n=int(len(same)), mismatch_rids=d0.rid.values[~same][:20].tolist())


# ------------------------------------------------------------------ dev search
def dev_search(ctx: Ctx, data: str, out: str | None = None, rows=None, alphas=None, orders=None, dir_q: int | None = None):
    """α curve on the dev set of ``data`` for each order → curve csv + prereg (fixed before evaluation)."""
    out = out or ctx.out
    fpre, fcur = out + f"prereg_lou_{data}.json", out + f"dev_lou_alpha_curve_{data}.csv"
    if os.path.exists(fpre):
        _log(f"[dev {data}] 사전등록 있음 → 건너뜀 ({fpre})"); return json.load(open(fpre))
    alphas, orders = list(alphas or ctx.alphas), tuple(orders or ctx.orders)
    dname = C.DEV_OF[data]
    dev_full, (K_full, kinfo) = ctx.data(dname), ctx.K(dname)
    ctx.SC.check_expected(dname, kinfo, ctx.spec.key)
    sub = np.arange(len(dev_full)) if rows is None else np.asarray(rows)
    dev, K = dev_full.iloc[sub].reset_index(drop=True), K_full[sub]
    curves, picks, dirs, gates = [], {}, {}, {}
    for o in orders:
        dsel = dev_full
        Kd = K_full
        if dir_q is not None:                    # trial: first dir_q K+ questions only
            kq = list(dict.fromkeys(dev_full.qid.values[K_full == 1]))[:dir_q]
            m = dev_full.qid.isin(kq).values; dsel, Kd = dev_full[m].reset_index(drop=True), K_full[m]
        v, dirs[o] = direction(ctx, data, o, dsel, Kd, out + f"dev/dir_{data}_{o}_L{ctx.layer}.npz")
        _log(f"[dev {data} {o}] 방향 n={dirs[o]['n']} ‖v‖={dirs[o]['norm']:.3f}")
        for a in alphas:
            f = out + f"dev/gen/{data}_{o}_L{ctx.layer}_a{C.afmt(a)}.parquet"
            if os.path.exists(f):
                g = pd.read_parquet(f)
            else:
                t0 = time.time(); g = _gen_rows(ctx, dev, o, v, a)
                os.makedirs(os.path.dirname(f), exist_ok=True); g.to_parquet(f, index=False)
                _log(f"[dev {data} {o}] α={C.afmt(a)} {len(g)}행 {time.time() - t0:.0f}s")
            assert (g.rid.values == dev.rid.values).all(), f
            if a == 0.0:
                gates[o] = _gate(ctx, data, o, g)
            curves.append(dict(order=o, alpha=a, **ctx.SC.table_row(g.raw.values, dev, K)))
        cur = pd.DataFrame([r for r in curves if r["order"] == o])
        picks[o] = {t: _pick(cur, {"best": "all", "par": "par", "ctx": "ctx"}[t]) for t in C.TAGS}
        b = cur[cur.alpha == picks[o]["best"]].iloc[0]
        _log(f"[dev {data} {o}] best α={C.afmt(picks[o]['best'])} (all {b['all']:.2f}, α=0 {cur[cur.alpha == 0.0]['all'].iloc[0] if (cur.alpha == 0.0).any() else float('nan'):.2f})"
             f" | par α={C.afmt(picks[o]['par'])} | ctx α={C.afmt(picks[o]['ctx'])} | gate {gates.get(o)}")
    pd.DataFrame(curves).to_csv(fcur, index=False)
    for o, gt in gates.items():
        if gt is not None and rows is None:
            assert gt["match"] >= C.GATE_MIN, f"[dev {data} {o}] α=0 재현 관문 실패: 저장 base와 일치 {gt['match']:.3f} < {C.GATE_MIN}"
    pre = dict(created=datetime.now().isoformat(timespec="seconds"), method="Lou et al. 2026 (arXiv 2610.20067) residual steering",
               model=ctx.spec.key, layer=ctx.layer, data=data, dev_set=dname, dev_rows=int(len(dev)),
               selected_on_eval=(data == "p8s"), alphas=alphas, orders=list(orders), alpha=picks,
               criterion=dict(best="dev 전체 strict EM(입력 가중) 최대", par="dev K+C− strict EM(정답) 최대",
                              ctx="dev K+C− 문맥 답 strict EM 최대", tie="|α| 작은 쪽 → α 작은 쪽"),
               direction={o: d for o, d in dirs.items()}, gate=gates, k_labels=kinfo,
               eval_sets=[s for s, d in C.EVAL_SETS.items() if d == data],
               curve=dict(file=fcur, md5=md5_file(fcur)),
               deviations=["방향: upstream train 분할 대신 dev 전체 K+ 질문의 C− 입력 (clean = 팀 closed-book 프롬프트)",
                           "프롬프트: upstream 무템플릿 대신 팀 규격 chat 프롬프트 p8s-v2/v3, max_new 192",
                           "채점: upstream 첫 문장 substring 대신 팀 strict EM(A9 ①) 4셀",
                           "α 선택: dev 전체 strict EM 최대 (upstream은 stage2 correct/runs)"]
               + (["p8s는 별도 dev가 없어 p8s 전체로 방향·α를 고르고 같은 p8s를 평가 (선택에 쓴 세트)"] if data == "p8s" else []),
               scoring=ctx.meta["scoring"], prompts=ctx.meta["prompts"], env=ctx.meta["env"], no_change_after_eval=True)
    write_json(fpre, pre)
    _log(f"[dev {data}] 사전등록 저장 {fpre}")
    return pre


def dev_stage(ctx: Ctx, datasets=None):
    for d in datasets or C.DATASETS:
        dev_search(ctx, d)


# ------------------------------------------------------------------ evaluation
def evaluate_set(ctx: Ctx, set_name: str, out: str | None = None, rows=None, orders=None, tags=None):
    out = out or ctx.out
    data = C.EVAL_SETS[set_name]
    fpre = out + f"prereg_lou_{data}.json"
    assert os.path.exists(fpre), f"{set_name}: 사전등록 {fpre} 없음 → dev 단계를 먼저 실행"
    pre = json.load(open(fpre))
    df = ctx.data(set_name)
    if rows is not None:
        df = df.iloc[np.asarray(rows)].reset_index(drop=True)
    for o in orders or pre["orders"]:
        v = np.load(pre["direction"][o]["file"])["v"]
        by_alpha = {}
        for t in tags or C.TAGS:
            by_alpha.setdefault(float(pre["alpha"][o][t]), []).append(t)
        for a, ts in by_alpha.items():
            files = {t: out + f"eval/{C.eval_stem(set_name, o, t, ctx.layer)}.parquet" for t in ts}
            if all(os.path.exists(f) for f in files.values()):
                continue
            t0 = time.time(); g = _gen_rows(ctx, df, o, v, a)
            for t, f in files.items():
                if os.path.exists(f):
                    continue
                os.makedirs(os.path.dirname(f), exist_ok=True)
                g.assign(alpha=a, tag=t, order=o, layer=ctx.layer, model=ctx.spec.key, set=set_name).to_parquet(f, index=False)
            _log(f"[eval {set_name} {o}] α={C.afmt(a)} ({'/'.join(ts)}) {len(g)}행 {time.time() - t0:.0f}s")


def eval_stage(ctx: Ctx, sets=None):
    for s in sets or C.EVAL_SETS:
        evaluate_set(ctx, s)


# ------------------------------------------------------------------ scoring
def score_stage(ctx: Ctx, out: str | None = None, rows_of: dict | None = None) -> pd.DataFrame:
    """One *_4cell.csv per eval parquet (skip if present) + a timestamped summary of all of them."""
    out = out or ctx.out
    rows = []
    for f in sorted(p for p in os.listdir(out + "eval") if p.endswith(".parquet")) if os.path.isdir(out + "eval") else []:
        g = pd.read_parquet(out + "eval/" + f)
        s = g.set.iloc[0]
        df = ctx.data(s)
        K, kinfo = ctx.K(s)
        keep = df.rid.isin(g.rid).values               # full set, or the first rows in the trial run
        d, Kd = df[keep].reset_index(drop=True), K[keep]
        assert len(d) == len(g), f"{f}: 행 수가 세트와 맞지 않음"
        g = g.set_index("rid").loc[d.rid].reset_index()
        r = dict(set=s, order=g.order.iloc[0], data=C.EVAL_SETS[s], method=f"LOU{g.tag.iloc[0]}", alpha=float(g.alpha.iloc[0]),
                 layer=int(g.layer.iloc[0]), model=g.model.iloc[0], file=f, **ctx.SC.table_row(g.raw.values, d, Kd),
                 k_source=kinfo["source"], selected_on_eval=(s == "p8s"))
        f4 = out + "eval/" + f.replace(".parquet", "_4cell.csv")
        if not os.path.exists(f4):
            pd.DataFrame([r]).to_csv(f4, index=False)
        rows.append(r)
    T = pd.DataFrame(rows)
    if len(T):
        T.to_csv(out + f"lou_4cell_summary_{_stamp()}.csv", index=False)
    return T


# ------------------------------------------------------------------ trial run
def trial(ctx: Ctx, n_rows: int = 20, alphas=(0.0, 1.0), set_name: str = "test_nqswap", data: str = "nqswap"):
    """End-to-end smoke run in OUT/_trial/: paths, md5s, K labels of every set, 20 dev rows × 2 α × 1 order, 1 set, scoring."""
    tdir = ctx.out + "_trial/"
    if os.path.isdir(tdir):
        shutil.rmtree(tdir)            # trial scratch only; never touches the real outputs
    os.makedirs(tdir)
    _log("[trial] 1/4 세트 로드 · K 라벨 · 기대 K+ 수")
    for name in sorted(set(C.DEV_OF.values()) | set(C.EVAL_SETS)):
        df = ctx.data(name); K, info = ctx.K(name)
        ctx.SC.check_expected(name, info, ctx.spec.key)
        print(f"   {name:13s} {len(df):5d}행 {df.qid.nunique():5d}질문 | K+ {info['kplus_questions']:4d} | {info['source']}"
              + (f" | 저장 kplus 일치 {info['stored_kplus_agree']:.3f}" if "stored_kplus_agree" in info else ""))
    o = ctx.orders[0]
    _log(f"[trial] 2/4 dev {data} 앞 {n_rows}행 × α {list(alphas)} × {o} (방향은 K+ 앞 10질문)")
    pre = dev_search(ctx, data, out=tdir, rows=np.arange(n_rows), alphas=list(alphas), orders=(o,), dir_q=10)
    gt = pre["gate"].get(o)
    if gt is not None:
        print(f"   α=0 관문 (앞 {n_rows}행, 배치 구성이 달라 1~2행 차이는 정상): 저장 base와 일치 {gt['match']:.3f}")
        assert gt["match"] >= 0.85, "α=0 출력이 저장 base와 크게 다르다 — 환경(transformers 버전·revision·프롬프트)을 확인"
    _log(f"[trial] 3/4 평가 {set_name} 앞 {n_rows}행")
    evaluate_set(ctx, set_name, out=tdir, rows=np.arange(n_rows), orders=(o,), tags=("best",))
    _log("[trial] 4/4 채점")
    T = score_stage(ctx, out=tdir)
    print(T[["set", "order", "method", "alpha", "K+C+", "K+C-", "K-C+", "K-C-", "all", "n"]].to_string(index=False))
    print("   생성 예시:", pd.read_parquet(tdir + "eval/" + T.file.iloc[0]).raw.head(4).tolist())
    _log("[trial] 통과 → 다음 셀(dev 탐색)로 진행")
    return T
