# Artifact cards

One TOML card per artifact in `registry/`, created by `./art add` (don't hand-edit IDs).

```toml
id = "A0012"
title = "Success rate vs. training steps, SGS vs uniform"
type = "plot"                 # plot | photo | video | diagram | render | dataset | checkpoint | other
created = "2026-12-03"
by = "student"
tags = ["result", "hypothesis"]
used_in = ["paper:fig:results", "site:results"]
idea = "ideas/2026-12-01-success-frontier.md"

[from]                        # how to regenerate it
code = "code@4f2a91c"         # code submodule commit when it was registered
script = "code/plots/success_curve.py"
run = "experiments/2026-12-03-ablation"

[[files]]
name = "success_curve.pdf"
uri = "repo:artifacts/files/A0012/success_curve.pdf"   # or pending:<path> / lab:A0012/<name>
sha256 = "9c1e..."
bytes = 48213
```

`used_in` targets: `paper:<label>`, `site:<page>`, `docs:<name>`, `talk:<name>`.
