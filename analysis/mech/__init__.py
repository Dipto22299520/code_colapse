"""Plan v2 piece 6, "erased or hidden?" (step 0 pilot only).

Lives outside the `collapse` package until kill check 1 passes. Three steps, run from the code
folder with `python -m analysis.mech.<step>`:

  activations  (GPU)  residual stream at the last prompt token, every layer, float16, resumable
  labels       (CPU)  per task, which approach clusters and features each model's correct samples use
  probes       (CPU)  linear probe per layer against a shuffled-label baseline

Every step appends one line to <out>/runs_log.jsonl with the seed, layers, token position and
steering strength (always null in the pilot).
"""
