"""Model loading, team-identical greedy generation, last-token capture, and the upstream Lou hook.

``gen`` reproduces the team engine (ext_packed G0/S5 ``gen``): batches of BATCH_SIZE in (prompt tokens, rid)
order, left padding, ``add_special_tokens=False``, greedy, max_new 192, cut at the first EOS.
The steering hook is imported unchanged from upstream ``run_resid_projection_ablation._layer_hook_with_vector``
(h' = h + α·v on ``model.model.layers[L]`` output, every position and every generation step).
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import time
from contextlib import contextmanager

import numpy as np
import torch

from .config import MAX_NEW_TOKENS, ModelSpec


def set_determinism():
    torch.use_deterministic_algorithms(True, warn_only=True)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cudnn.benchmark = False


def import_upstream_hook(upstream_src: str):
    if upstream_src not in sys.path:
        sys.path.insert(0, upstream_src)
    from run_resid_projection_ablation import _disable_torch_compile_for_hooks, _layer_hook_with_vector  # noqa: E402
    return _layer_hook_with_vector, _disable_torch_compile_for_hooks


# ------------------------------------------------------------------ weights: Drive → /content
_WEIGHT_PAT = ("*.json", "*.safetensors", "tokenizer.model", "*.txt", "*.jinja")


def prepare_weights(spec: ModelSpec, drive_root: str, revision: str | None, local_root: str = "/content/models/") -> tuple[str, str]:
    """Copy ``drive_root/<dir>`` to ``/content/models/<dir>`` and load from there.

    The Drive copy is used only if its ``.hf_revision`` matches ``revision`` (when given). Otherwise the
    snapshot is downloaded from the Hub straight into /content. Returns (local path, resolved revision).
    """
    dst = local_root + spec.dir_name
    src = (drive_root or "") + spec.dir_name
    rev_file = os.path.join(src, ".hf_revision")
    drive_rev = open(rev_file).read().strip() if os.path.isfile(rev_file) else None
    use_drive = os.path.isfile(os.path.join(src, "config.json")) and (revision is None or (drive_rev or "").startswith(revision))
    if os.path.isfile(os.path.join(dst, "config.json")) and os.path.isfile(os.path.join(dst, ".hf_revision")):
        got = open(os.path.join(dst, ".hf_revision")).read().strip()
        if revision is None or got.startswith(revision):
            return dst, got
        shutil.rmtree(dst)
    t0 = time.time()
    if use_drive:
        shutil.copytree(src, dst, dirs_exist_ok=True)
        got = drive_rev or "unknown(drive copy without .hf_revision)"
        print(f"[model] Drive → /content 복사 {spec.dir_name} ({time.time() - t0:.0f}s)")
    else:
        from huggingface_hub import HfApi, snapshot_download
        got = HfApi().model_info(spec.hf_id, revision=revision).sha
        snapshot_download(spec.hf_id, revision=got, local_dir=dst, allow_patterns=list(_WEIGHT_PAT))
        print(f"[model] Hub → /content {spec.hf_id}@{got[:7]} ({time.time() - t0:.0f}s)"
              + ("" if drive_rev is None else f" | Drive 사본 revision {drive_rev[:7]} ≠ {revision[:7]}"))
    open(os.path.join(dst, ".hf_revision"), "w").write(got)
    return dst, got


class Engine:
    def __init__(self, spec: ModelSpec, path: str, batch_size: int = 16):
        from transformers import AutoModelForCausalLM, AutoTokenizer
        self.spec, self.bs = spec, int(batch_size)
        self.tok = AutoTokenizer.from_pretrained(path)
        self.tok.padding_side = "left"
        if self.tok.pad_token is None:
            self.tok.pad_token = self.tok.eos_token
        self.model = AutoModelForCausalLM.from_pretrained(path, dtype=torch.bfloat16, device_map="auto",
                                                          attn_implementation=spec.attn).eval()
        if spec.team_eos:   # team engine (S3): EOS = {eos, <|eot_id|>}
            eos = {self.tok.eos_token_id, self.tok.convert_tokens_to_ids("<|eot_id|>")}
        else:
            gc = self.model.generation_config.eos_token_id
            eos = {self.tok.eos_token_id, *(gc if isinstance(gc, (list, tuple)) else [gc])}
            for t in ("<end_of_turn>", "<|im_end|>", "<|eot_id|>"):
                i = self.tok.convert_tokens_to_ids(t)
                if isinstance(i, int) and i != self.tok.unk_token_id:
                    eos.add(i)
        self.EOS = sorted(e for e in eos if e is not None)
        self.DEC = dict(skip_special_tokens=True, clean_up_tokenization_spaces=False)
        self.layers = self.model.model.layers

    def ntok(self, prompts):
        return np.array([len(self.tok(p, add_special_tokens=False).input_ids) for p in prompts])

    @torch.no_grad()
    def _gen_sorted(self, prompts):
        out = []
        for s in range(0, len(prompts), self.bs):
            enc = self.tok(prompts[s:s + self.bs], return_tensors="pt", padding=True, add_special_tokens=False).to(self.model.device)
            g = self.model.generate(**enc, max_new_tokens=MAX_NEW_TOKENS, do_sample=False,
                                    pad_token_id=self.tok.pad_token_id, eos_token_id=self.EOS)[:, enc.input_ids.shape[1]:]
            for row in g.tolist():
                stop = next((i for i, t in enumerate(row) if t in self.EOS), None)
                k = stop if stop is not None else len(row)
                out.append((self.tok.decode(row[:k], **self.DEC), k))
        return out

    def gen(self, prompts, rids=None):
        """Generate in (token count, rid) order (team engine), return [(raw, n_tok)] in input order."""
        prompts = list(prompts)
        rids = np.arange(len(prompts)) if rids is None else np.asarray(rids)
        order = np.lexsort((rids, self.ntok(prompts)))
        res = self._gen_sorted([prompts[i] for i in order])
        out = [None] * len(prompts)
        for (raw, k), i in zip(res, order):
            out[i] = (raw, k)
        return out

    @torch.no_grad()
    def capture_last(self, prompts, layer: int) -> np.ndarray:
        """Last-token output of ``layers[layer]`` (= upstream dump ``hidden_states[layer + 1]``), float32.

        position_ids follow the attention mask so positions match ``generate`` under left padding.
        """
        prompts = list(prompts)
        nt = self.ntok(prompts)
        order = np.lexsort((np.arange(len(prompts)), nt))
        cur, store = {}, []

        def hook(_m, _i, out):
            h = out[0] if isinstance(out, (tuple, list)) else out
            cur["h"] = h[:, -1, :].float().cpu()

        hd = self.layers[layer].register_forward_hook(hook)
        try:
            for s in range(0, len(order), self.bs):
                b = order[s:s + self.bs]
                enc = self.tok([prompts[i] for i in b], return_tensors="pt", padding=True, add_special_tokens=False).to(self.model.device)
                pos = (enc.attention_mask.cumsum(-1) - 1).clamp(min=0)
                self.model.model(input_ids=enc.input_ids, attention_mask=enc.attention_mask, position_ids=pos, use_cache=False)
                store.append(cur["h"].numpy())
        finally:
            hd.remove()
        H = np.concatenate(store)
        out = np.empty_like(H)
        out[order] = H
        return out

    @contextmanager
    def steer(self, hook_factory, v: np.ndarray, alpha: float, layer: int):
        """Register the upstream hook for the duration of the block. α = 0 registers nothing (identical output)."""
        h = None if float(alpha) == 0.0 else self.layers[layer].register_forward_hook(hook_factory(v, float(alpha)))
        try:
            yield
        finally:
            if h is not None:
                h.remove()


def env_record(engine: Engine, revision: str) -> dict:
    import transformers, accelerate  # noqa: E401
    return dict(model=engine.spec.hf_id, revision=revision, torch=torch.__version__, transformers=transformers.__version__,
                accelerate=accelerate.__version__, gpu=torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu",
                batch_size=engine.bs, eos=engine.EOS, attn=engine.spec.attn, dtype="bfloat16", max_new_tokens=MAX_NEW_TOKENS)


def write_json(path: str, obj: dict, overwrite: bool = False):
    if os.path.exists(path) and not overwrite:
        raise FileExistsError(f"덮어쓰지 않는다: {path}")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
