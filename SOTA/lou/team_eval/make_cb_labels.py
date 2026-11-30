"""Closed-book outputs for models other than Llama-3.1-8B-Instruct (whose team K labels already exist).

Same procedure as the team NQ-final K (11/22 Cell 6): one closed-book prompt per question (team p8s
``build_messages_cb``), greedy, max_new 192. Output ``OUT/<model>/cb/{set}_cb.parquet`` with qid, raw, n_tok.
K itself (strict EM against gold) is computed by the Drive scoring module, like every other set.

Note: the Llama test K comes from Seryeong's E20 v5 closed-book prompt (ROWS_4STATE), while these labels use
the team CB prompt for every set. The label standard for non-Llama test rows therefore differs slightly.
"""
from __future__ import annotations

import os
import time

import pandas as pd


def make_cb(ctx, set_name: str) -> str:
    f = ctx.out + f"cb/{set_name}_cb.parquet"
    if os.path.exists(f):
        print(f"[cb] {set_name} 있음 → 건너뜀"); return f
    df = ctx.data(set_name)
    q = df.drop_duplicates("qid")[["qid", "question"]].reset_index(drop=True)
    t0 = time.time()
    res = ctx.eng.gen([ctx.pb.build("cq", x, None) for x in q.question], rids=range(len(q)))
    out = q[["qid"]].assign(raw=[r for r, _ in res], n_tok=[k for _, k in res], model=ctx.spec.key)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    out.to_parquet(f, index=False)
    print(f"[cb] {set_name} {len(out)}질문 {time.time() - t0:.0f}s → {f}")
    return f
