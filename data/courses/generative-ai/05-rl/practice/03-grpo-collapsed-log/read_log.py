# /// script
# requires-python = ">=3.10"
# ///
"""Read a collapsed GRPO run from its metrics CSV and print the numbers the exercise asks about.

The slice is rows 1-110 of rasbt/reasoning-from-scratch ch07/02_logs/7_5_plus_kl_metrics.csv (Apache-2.0,
see NOTICE). Nothing here is rerun: every number comes from the committed log.

    uv run --script read_log.py
"""

import csv
import math
from pathlib import Path

PATH = Path(__file__).parent / "data" / "7_5_plus_kl_metrics_steps_1-110.csv"
VOCAB = 151_936  # Qwen3 tokenizer size, the vocabulary behind the entropy column

rows = [{k: float(v) for k, v in r.items() if v != ""} for r in csv.DictReader(PATH.open())]
by_step = {int(r["step"]): r for r in rows}

zero = [int(r["step"]) for r in rows if r["reward_avg"] == 0]
positive = [int(r["step"]) for r in rows if r["reward_avg"] > 0]
capped = [int(r["step"]) for r in rows if r["avg_response_len"] == 1024]
same = [int(r["step"]) for r in rows if r["loss"] == r["kl_loss"]]
flat = [int(r["step"]) for r in rows if r["adv_std"] == 0]

print(f"rows in the slice: {len(rows)} (steps {rows[0]['step']:.0f} to {rows[-1]['step']:.0f})")
print(f"steps with reward_avg 0: {len(zero)}; last step with reward_avg > 0: {max(positive)}")
print(f"first step at avg_response_len 1024: {min(capped)}; steps at 1024: {len(capped)}")
print(f"steps with adv_std 0: {len(flat)}, first {min(flat)}")
print(f"steps with loss == kl_loss: {len(same)}, first {min(same)}")
print(f"ln({VOCAB}) = {math.log(VOCAB):.3f}")
for s in (1, 2, 57, 58, 100, 110):
    r = by_step[s]
    print(
        f"step {s:3d}: reward {r['reward_avg']:.3f}  len {r['avg_response_len']:7.2f}  "
        f"entropy {r['entropy_avg']:.3f}  loss {r['loss']:8.3f}  kl_loss {r['kl_loss']:8.3f}  "
        f"ratio {r['policy_ratio']:.3f}"
    )
late = [r["entropy_avg"] for r in rows if r["step"] >= 100]
print(f"entropy at steps 100-110: {min(late):.3f} to {max(late):.3f}")
print("eval_acc logged at:", {int(r["step"]): r["eval_acc"] for r in rows if "eval_acc" in r})
ratios = [r["policy_ratio"] for r in rows]
far = sum(abs(x - 1) > 0.2 for x in ratios)
print(f"first four policy_ratio values: {[round(x, 3) for x in ratios[:4]]}")
print(f"rows in this slice with policy_ratio more than 0.2 from 1: {far} of {len(ratios)} ({far / len(ratios):.1%})")
