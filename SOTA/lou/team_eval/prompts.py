"""Team prompt spec p8s-v2 (C→Q) / p8s-v3 (Q→C) + closed-book, exactly as the 11/22 engine ``build()``."""
from __future__ import annotations

import hashlib
import importlib.util

from .config import MAX_NEW_TOKENS, ModelSpec

V2_MD5 = "20959a4c34203ea0866d030baf23595d"   # P9 steer_v3/code/p8s_prompt.py == repo prompt/p8s_prompt.py
V3_MD5 = "a4798fc7d4ad"                       # SOTA_다영/hk/results_ext/v3_QC/p8s_prompt_v3.py (12-char prefix)


def _load(path: str, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_prompt_modules(P: dict):
    f2, f3 = P["P9"] + "steer_v3/code/p8s_prompt.py", P["QC_DIR"] + "p8s_prompt_v3.py"
    h2 = hashlib.md5(open(f2, "rb").read()).hexdigest()
    h3 = hashlib.md5(open(f3, "rb").read()).hexdigest()
    assert h2 == V2_MD5, f"p8s_prompt.py md5 {h2} ≠ {V2_MD5}"
    assert h3.startswith(V3_MD5), f"p8s_prompt_v3.py md5 {h3[:12]} ≠ {V3_MD5}"
    PP, PP3 = _load(f2, "p8s_prompt"), _load(f3, "p8s_prompt_v3")
    # same checks as the 11/22 engine: only the context-turn order differs between v2 and v3
    assert PP.PROMPT_VERSION == "p8s-v2" and PP3.PROMPT_VERSION == "p8s-v3"
    assert PP3.USER_TMPL.startswith("Question: {q}\nContext:")
    assert (PP3.SYSTEM_PROMPT, PP3.SYSTEM_PROMPT_CB, PP3.USER_TMPL_CB) == (PP.SYSTEM_PROMPT, PP.SYSTEM_PROMPT_CB, PP.USER_TMPL_CB)
    assert PP.MAX_NEW_TOKENS == PP3.MAX_NEW_TOKENS == MAX_NEW_TOKENS
    return PP, PP3, {"p8s_prompt.py": h2[:12], "p8s_prompt_v3.py": h3[:12]}


class PromptBuilder:
    def __init__(self, tok, spec: ModelSpec, PP, PP3):
        self.tok, self.spec, self.PP, self.PP3 = tok, spec, PP, PP3

    def _render(self, msgs):
        if not self.spec.system_role and msgs and msgs[0]["role"] == "system":
            # Gemma-2's template has no system turn: prepend the system text to the first user turn
            sys_txt, rest = msgs[0]["content"], [dict(m) for m in msgs[1:]]
            rest[0]["content"] = sys_txt + "\n\n" + rest[0]["content"]
            msgs = rest
        return self.tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, **self.spec.chat_kwargs)

    def build(self, order: str, q: str, ctx: str | None) -> str:
        """ctx None = closed-book (same for both orders); order 'cq' = p8s-v2, 'qc' = p8s-v3."""
        if ctx is None:
            return self._render(self.PP.build_messages_cb(q))
        mod = self.PP3 if order == "qc" else self.PP
        return self._render(mod.build_messages(q, ctx))

    def check_order(self):
        for o in ("cq", "qc"):
            p = self.build(o, "Q?", "C.")
            assert (p.index("Question: Q?") < p.index("Context: C.")) == (o == "qc"), f"{o} 프롬프트 순서 불일치"
        assert "Answer from your own knowledge" in self.build("cq", "who wrote hamlet", None)
