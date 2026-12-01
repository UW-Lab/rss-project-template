# Experiments

One folder per run or sweep: `YYYY-MM-DD-short-slug/run.toml` (copy `_template/run.toml`).
Metrics and logs stay in the tracker (e.g. W&B); this card links them and records the outcome.
Plots made from a run are artifacts: `./art add ... --run experiments/<folder>`.
