"""Lou steering under the team evaluation protocol: constants, model registry, path checks.

Every Drive path comes from the notebook settings cell (``colab_team_eval.ipynb``).
This module holds no data paths of its own, only the rules that apply to them.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field

import numpy as np

# ------------------------------------------------------------------ models
# key -> HF repo, steering layer (0-based index into model.model.layers, as in upstream),
# local folder name (same names as upstream project_paths.MODEL_DIR_NAMES).
@dataclass(frozen=True)
class ModelSpec:
    key: str
    hf_id: str
    layer: int
    dir_name: str
    system_role: bool = True          # False: chat template rejects a system turn -> merged into the user turn
    chat_kwargs: dict = field(default_factory=dict)
    attn: str = "sdpa"
    team_eos: bool = False            # True: EOS = {eos, <|eot_id|>} exactly as the team engine (Llama)


MODELS: dict[str, ModelSpec] = {
    "llama3.1-8b-it": ModelSpec("llama3.1-8b-it", "meta-llama/Llama-3.1-8B-Instruct", 10,
                                "Meta-Llama-3.1-8B-Instruct", team_eos=True),
    "qwen3-8b": ModelSpec("qwen3-8b", "Qwen/Qwen3-8B", 21, "Qwen3-8B",
                          chat_kwargs={"enable_thinking": False}),
    "gemma2-9b-it": ModelSpec("gemma2-9b-it", "google/gemma-2-9b-it", 16, "Gemma2-9b-it",
                              system_role=False, attn="eager"),
    "mistral-7b-instruct-v0.3": ModelSpec("mistral-7b-instruct-v0.3", "mistralai/Mistral-7B-Instruct-v0.3", 16,
                                          "Mistral-7B-Instruct-v0.3"),
}
# The existing team K labels (ROWS_4STATE, *_cb.parquet) are Llama-3.1-8B-Instruct closed-book outputs.
TEAM_LABEL_MODEL = "llama3.1-8b-it"

# ------------------------------------------------------------------ protocol
MAX_NEW_TOKENS = 192                  # team spec (p8s_prompt.MAX_NEW_TOKENS); checked against the module at load
ALPHAS = [float(a) for a in np.round(np.arange(-3.0, 3.0 + 1e-9, 0.2), 1)]   # 31 values, includes 0.0
ORDERS = ("cq", "qc")                 # cq = C→Q (p8s-v2), qc = Q→C (p8s-v3)
DATASETS = ("nqswap", "confiqa", "p8s")
TAGS = ("best", "par", "ctx")         # best = max dev overall strict EM (main), par/ctx = appendix
GATE_MIN = 0.95                       # α=0 dev output vs stored team dev base (CK-PLUG gate threshold)

# evaluation sets: name -> (data whose dev chose α, short file prefix)
EVAL_SETS = {
    "p8s": "p8s",
    "test_confiqa": "confiqa",
    "test_nqswap": "nqswap",
    "cffinal": "confiqa",
    "nqfinal": "nqswap",
}
DEV_OF = {"nqswap": "dev_nqswap", "confiqa": "dev_confiqa", "p8s": "p8s"}   # p8s: dev = eval (user decision)

# ------------------------------------------------------------------ locked confirmation set
# plan_1123 holds the final confirmation sets. They must never appear in any path this pipeline touches.
LOCKED_TOKENS = ("plan_1123", "cffinal2_split", "nqfinal2", "nq_reserve_qids", "lock_1123")


def assert_not_locked(path: str) -> str:
    low = str(path)
    for t in LOCKED_TOKENS:
        if t in low:
            raise RuntimeError(f"잠금 세트 경로는 쓰지 않는다: {path}")
    return path


def first_existing(cands: list[str], what: str, kind: str = "file") -> str:
    """Return the first candidate that exists (file or dir). Fails loudly with every candidate listed."""
    for c in cands:
        assert_not_locked(c)
        if (os.path.isfile(c) if kind == "file" else os.path.isdir(c)):
            return c
    raise FileNotFoundError(f"[{what}] 없음. 설정 셀의 후보를 확인하라:\n  " + "\n  ".join(cands))


# ------------------------------------------------------------------ file names
def afmt(a: float) -> str:
    return f"{a:+.1f}"


def eval_stem(set_name: str, order: str, tag: str, layer: int) -> str:
    """README §5 rule {set}_{order}_{data}_{method}_{setting}: e.g. test_cq_nqswap_LOUbest_L10."""
    split, data = (set_name.split("_", 1) if set_name.startswith("test_") else (set_name, EVAL_SETS[set_name]))
    return f"{split}_{order}_{data}_LOU{tag}_L{layer}"
