"""Input rows for every set, read from the team's Drive originals (00_README §2).

All sets share one row layout, 2 rows per question with C+ (even rid) then C− (odd rid):
    rid, qid, question, ctx_text, C ('C+'/'C-'), gold (list), ctx_alias (list: the answer the context states)

Row order and qids follow the team engine exactly (ext_packed S2 ``load_data`` and the 11/22 engine Cell 1),
and each loader checks the stored qid md5 so a different file or order fails instead of silently running.
"""
from __future__ import annotations

import ast
import glob
import hashlib
import json
import os

import numpy as np
import pandas as pd

from .config import assert_not_locked, first_existing


# ------------------------------------------------------------------ paths
# Fallback only for older notebook copies; the settings cell normally lists these (P8S_CSV).
DEFAULT_P8S_CSV = ("/content/drive/MyDrive/alltology_repo/assets/P9/hidden_v2/p8s_behavior_v2.csv",
                   "/content/drive/MyDrive/졸프/alltology_repo/assets/P9/hidden_v2/p8s_behavior_v2.csv",
                   "{P9}hidden_v2/p8s_behavior_v2.csv")


def resolve_paths(S: dict) -> dict:
    """Settings cell dict -> concrete paths. ``{SOTA}``/``{P9}`` placeholders are filled after those roots resolve."""
    P = {}
    P["SOTA"] = first_existing(S["SOTA_ROOT"], "SOTA_다영 폴더", kind="dir")
    P["P9"] = first_existing(S["P9_ROOT"], "P9 공유 폴더", kind="dir")
    fill = lambda x: x.format(SOTA=P["SOTA"], P9=P["P9"])
    src = [fill(c) for c in S["SRC_DIR"]]
    P["SRC"] = next((c for c in src if os.path.isfile(c + "nqswap.parquet") and os.path.isfile(c + "ConFiQA-QA.json")), None)
    if P["SRC"] is None:      # README §2: team account SOTA_다영/sota_confiqa_nqswap_packed — search below it once
        hits = sorted(glob.glob(P["SOTA"] + "sota_confiqa_nqswap_packed/**/nqswap.parquet", recursive=True))
        hits = [os.path.dirname(h) + "/" for h in hits if os.path.isfile(os.path.dirname(h) + "/ConFiQA-QA.json")]
        if not hits:
            raise FileNotFoundError("[원본 nqswap.parquet·ConFiQA-QA.json] 없음. 설정 셀 SRC_DIR 후보:\n  " + "\n  ".join(src))
        P["SRC"] = hits[0]
    S = dict(S)
    if "P8S_CSV" not in S:    # notebook copies made before c341eed have no P8S_CSV in the settings cell
        S["P8S_CSV"] = list(DEFAULT_P8S_CSV)
        print("[경로] 설정 셀에 P8S_CSV가 없어 기본 후보를 쓴다:", DEFAULT_P8S_CSV)
    for k, v in S.items():
        if k in ("SOTA_ROOT", "P9_ROOT", "SRC_DIR") or not isinstance(v, (list, str)):
            continue
        cands = [fill(c) for c in (v if isinstance(v, list) else [v])]
        if k.endswith("_DIR"):
            P[k] = first_existing(cands, k, kind="dir")
        elif k == "P8S_CSV":            # several copies exist; load_p8s keeps the one whose md5 matches the P9 manifest
            P[k] = [assert_not_locked(c) for c in cands if os.path.isfile(c)]
            if not P[k]:
                raise FileNotFoundError("[P8S_CSV] 없음. 설정 셀의 후보를 확인하라:\n  " + "\n  ".join(cands))
        elif k in ("OUT_ROOT", "MODEL_DRIVE_ROOT"):
            P[k] = assert_not_locked(cands[0])
        else:
            P[k] = first_existing(cands, k)
    for v in P.values():
        for x in (v if isinstance(v, list) else [v]):
            assert_not_locked(x)
    return P


def md5_file(path: str, n: int = 12) -> str:
    return hashlib.md5(open(path, "rb").read()).hexdigest()[:n]


def md5_qids(qids) -> str:
    return hashlib.md5("|".join(dict.fromkeys(map(str, qids))).encode()).hexdigest()[:12]


# ------------------------------------------------------------------ helpers (same as the team engine)
def as_list(x):
    if isinstance(x, (list, tuple, np.ndarray, pd.Series)):
        return [str(v) for v in x if str(v).strip()]
    return [str(x)] if str(x).strip() else []


def as_alias_list(x):
    """A9 parser: list-likes, JSON/Python list strings, or a single string."""
    if isinstance(x, (list, tuple, np.ndarray)):
        return [str(v) for v in x if str(v).strip() and str(v).strip().lower() != "nan"]
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return []
    for f in (json.loads, ast.literal_eval):
        try:
            v = f(str(x))
            return as_alias_list(v if isinstance(v, (list, tuple)) else [v])
        except Exception:
            pass
    return [str(x)] if str(x).strip() else []


def _check_rows(df: pd.DataFrame, name: str) -> pd.DataFrame:
    df = df.reset_index(drop=True)
    assert (df.rid.values == np.arange(len(df))).all(), f"{name}: rid가 0..N-1이 아님"
    assert (df.C.values[0::2] == "C+").all() and (df.C.values[1::2] == "C-").all(), f"{name}: C+/C− 교차 순서 아님"
    assert (df.qid.values[0::2] == df.qid.values[1::2]).all(), f"{name}: 질문당 C+·C− 2행이 아님"
    assert all(len(g) for g in df.gold), f"{name}: 정답 별칭이 빈 행"
    return df


# ------------------------------------------------------------------ test / CF-final source (ext_packed S2 load_data)
def load_data(P: dict, name: str, limit: int = 0) -> pd.DataFrame:
    """ext_packed_nqswap.ipynb cell l2KN_tk8bUuh (md5 6ee740c440) without the fold column."""
    if name == "confiqa":
        df = pd.read_json(P["SRC"] + "ConFiQA-QA.json").drop_duplicates(subset=["question"], keep="first").copy()
        spec = dict(q="question", cpos="orig_context", cneg="cf_context", fact="orig_answer",
                    ctx="cf_answer", alias="orig_alias", ctx_alias="cf_alias", qid=None)
    elif name == "nqswap":
        df = pd.read_parquet(P["SRC"] + "nqswap.parquet")
        df = df[df.substitution_type == "corpus"].copy()
        spec = dict(q="question", cpos="original_context", cneg="substituted_context", fact="original_answers",
                    ctx="substituted_answers", alias=None, ctx_alias=None, qid="id")
    else:
        raise ValueError(name)
    qcol = spec["qid"] or spec["q"]
    assert df[qcol].astype(str).value_counts().max() == 1, f"{name}: 질문당 1행이 아님"
    df = df.dropna(subset=[spec[k] for k in ("q", "cpos", "cneg", "fact")])
    if limit:
        df = df.head(limit)
    rows = []
    for r in df.itertuples():
        q = str(getattr(r, spec["q"])).strip()
        gold = as_list(getattr(r, spec["fact"])) + (as_list(getattr(r, spec["alias"])) if spec["alias"] else [])
        if not gold:
            continue
        cans = as_list(getattr(r, spec["ctx"]))
        cal = cans + (as_list(getattr(r, spec["ctx_alias"])) if spec["ctx_alias"] else [])
        qid = str(getattr(r, spec["qid"])) if spec["qid"] else hashlib.md5(q.encode()).hexdigest()[:12]
        rows.append(dict(qid=qid, question=q, ctx_text=str(getattr(r, spec["cpos"])).strip(), C="C+", gold=gold, ctx_alias=gold))
        rows.append(dict(qid=qid, question=q, ctx_text=str(getattr(r, spec["cneg"])).strip(), C="C-", gold=gold, ctx_alias=cal))
    m = pd.DataFrame(rows)
    m["rid"] = np.arange(len(m))
    return m


def load_test(P: dict, ds: str) -> pd.DataFrame:
    t = _check_rows(load_data(P, ds, 1000), f"test_{ds}")
    meta = json.load(open(P["SPLIT0_DIR"] + f"{ds}_split.json"))
    assert md5_qids(t.qid) == meta["md5_test"], f"test_{ds}: qid md5가 분할 기록과 다름 (원본 파일 또는 순서가 다름)"
    assert len(t) == 2000
    return t


def load_dev(P: dict, ds: str) -> pd.DataFrame:
    """packed_method/04_1101_X1수정_R1/dev_split/{ds}_dev.parquet in rid_dev order (11/22 engine DEVD, load_cq)."""
    d = pd.read_parquet(P["SPLIT0_DIR"] + f"{ds}_dev.parquet")
    d = d.loc[:, ~d.columns.duplicated(keep="last")].sort_values("rid_dev").reset_index(drop=True)
    assert (d.rid_dev.values == np.arange(len(d))).all(), f"dev_{ds}: rid_dev가 0..N-1이 아님"
    out = pd.DataFrame(dict(rid=d.rid_dev.values, qid=d.qid.astype(str).values, question=d.question.values,
                            ctx_text=d.ctx_text.values, C=d.C.astype(str).str.replace("−", "-").values,
                            gold=[as_alias_list(g) for g in d.gold]))
    cal = []
    for r in d.itertuples():
        a = as_alias_list(getattr(r, "ctx_answer", "")) + as_alias_list(getattr(r, "ctx_alias", None))
        cal.append(list(dict.fromkeys(a)))
    out["ctx_alias"] = cal
    out.loc[out.C == "C+", "ctx_alias"] = out.loc[out.C == "C+", "gold"]
    out = _check_rows(out, f"dev_{ds}")
    meta = json.load(open(P["SPLIT0_DIR"] + f"{ds}_split.json"))
    assert md5_qids(out.qid) == meta["md5_dev"], f"dev_{ds}: qid md5가 분할 기록과 다름"
    return out


def load_cffinal(P: dict) -> pd.DataFrame:
    """11/22 engine Cell 1: ConFiQA full load_data filtered by cffinal_split.json qids, rid renumbered."""
    sp = json.load(open(P["CFFINAL_SPLIT"]))
    full = load_data(P, "confiqa", 0)
    c = full[full.qid.isin(set(sp["qids"]))].reset_index(drop=True)
    c["rid"] = np.arange(len(c))
    assert md5_qids(c.qid) == sp["md5"], "cffinal: qid md5 불일치"
    return _check_rows(c, "cffinal")


def load_nqfinal(P: dict) -> pd.DataFrame:
    n = pd.read_parquet(P["NQFINAL"]).sort_values("rid").reset_index(drop=True)
    meta = json.load(open(P["NQFINAL_META"]))
    assert md5_qids(n.qid) == meta["md5_qids"], "nqfinal: qid md5 불일치"
    out = pd.DataFrame(dict(rid=n.rid.values, qid=n.qid.astype(str).values, question=n.question.values,
                            ctx_text=n.ctx_text.values, C=n.C.values, gold=[as_alias_list(g) for g in n.gold],
                            ctx_alias=[as_alias_list(a) for a in n.ctx_answer]))
    out.loc[out.C == "C+", "ctx_alias"] = out.loc[out.C == "C+", "gold"]
    return _check_rows(out, "nqfinal")


def load_p8s(P: dict) -> pd.DataFrame:
    """p8s_behavior_v2.csv whose md5 equals the P9 steer_v3/env/manifest_cell1.json record (A9 procedure).

    The original P9/hidden_v2 no longer holds the CSV, so the settings cell lists candidate copies (P8S_CSV)
    and the first one with the manifest md5 is used. qid = p8s_{question index} (A9).
    """
    want = json.load(open(P["P9"] + "steer_v3/env/manifest_cell1.json"))["hash"]["hidden_v2/p8s_behavior_v2.csv"]
    seen = {c: hashlib.md5(open(c, "rb").read()).hexdigest() for c in P["P8S_CSV"]}
    f = next((c for c, h in seen.items() if h == want), None)
    assert f, "md5가 manifest와 같은 p8s_behavior_v2.csv가 없다:\n  " + "\n  ".join(f"{c} ({h[:12]})" for c, h in seen.items()) + f"\n  manifest {want[:12]}"
    P["P8S_CSV_USED"] = f
    r8 = pd.read_csv(f)
    gcol = "gold" if "gold" in r8.columns else "gold_list"
    qi, _ = pd.factorize(r8.question)
    surf = r8.answer_surface.fillna("").astype(str) if "answer_surface" in r8.columns else pd.Series([""] * len(r8))
    out = pd.DataFrame(dict(rid=np.arange(len(r8)), qid=[f"p8s_{k}" for k in qi], question=r8.question.values,
                            ctx_text=r8.ctx_text.values, C=r8.ctx_label.astype(str).str.replace("−", "-").values,
                            gold=[as_alias_list(g) for g in r8[gcol]], ctx_alias=[as_alias_list(s) for s in surf]))
    out.loc[out.C == "C+", "ctx_alias"] = out.loc[out.C == "C+", "gold"]
    # p8s rows are not guaranteed to be C+/C− interleaved; check pairing by question instead of position
    assert (out.groupby("qid").C.apply(lambda s: sorted(s) == ["C+", "C-"])).all(), "p8s: 질문당 C+·C− 1행씩이 아님"
    # Some p8s rows have an empty gold list. A9 keeps them (strict EM is always 0 there), so they stay to match its 1,224 rows.
    empty = out.gold.map(len).eq(0)
    if empty.any():
        print(f"[p8s] 정답 별칭이 빈 행 {int(empty.sum())}행 ({out.qid[empty].nunique()}질문, C+ {int((empty & (out.C == 'C+')).sum())} / "
              f"C− {int((empty & (out.C == 'C-')).sum())}) — A9와 같이 남기고 strict EM 0으로 채점")
    return out


def load_set(P: dict, name: str) -> pd.DataFrame:
    if name.startswith("dev_"):
        return load_dev(P, name[4:])
    if name.startswith("test_"):
        return load_test(P, name[5:])
    return {"cffinal": load_cffinal, "nqfinal": load_nqfinal, "p8s": load_p8s}[name](P)


def load_dev_base(P: dict, ds: str, order: str) -> pd.Series:
    """Stored team α=0 dev outputs used as the reproduction gate: C→Q = 04 dev_split base, Q→C = A5 v3 base."""
    f = P["SPLIT0_DIR"] + f"{ds}_dev_base.parquet" if order == "cq" else P["QC_DIR"] + f"v3/{ds}_dev_base.parquet"
    b = pd.read_parquet(assert_not_locked(f)).sort_values("rid_dev")
    return b.set_index("rid_dev").raw
