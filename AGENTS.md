# Agent instructions: project umbrella repo

This repo links everything for one RSS 2027 project: `paper/` (Overleaf, submodule),
`code/` (submodule), ideas, experiments, and artifacts. The advisor uses it to see what
the student is doing at a glance, so keep every piece registered and linked.
The paper has its own rules in `paper/AGENTS.md`; follow them when editing the paper.

If this checkout is `rss-project-template` itself (its `origin` ends in
`rss-project-template` and there is no `paper/` submodule), it is the template, not a
project: don't build anything here. Follow `SETUP.md`, which creates the student's own
project repo from the template.

## Rules

- **The student writes the paper's key ideas by hand.** Never write, fill in or reword
  a `keyideas` block or the hypothesis in `paper/` (details in `paper/AGENTS.md`), and
  never fill in the self-review scores or checklists. Critique and ask questions in chat.
- **Every artifact gets a card.** When you make a plot, photo, video, diagram, render,
  dataset or checkpoint that anyone might look at again, run `./art add` with a real
  title, its type, tags, and `--script`/`--run` so it can be regenerated. Never drop a
  file into `artifacts/files/` by hand.
- **Never put an image in the paper without a card.** Put `% artifact: <ID>` in the
  figure file, run `./art sync-figures`, then commit and push `paper/` (Overleaf) and
  commit the submodule pointer here.
- **Artifacts are immutable.** A changed plot is a new artifact (new ID). Point the
  figure file at the new ID; the old card stays as history.
- **Ideas:** when the student changes a key idea or has a new one, add a note in `ideas/`
  (copy `ideas/_template.md`). Link the experiments and artifacts that test it.
- **Experiments:** one folder per run or sweep in `experiments/` with a `run.toml`
  (copy `experiments/_template/run.toml`): question, config, code commit, outcome.
- **Big files:** over 20 MB is not committed; the card records it as `pending:`. Never
  commit large binaries any other way (no Git LFS).
- **Before finishing:** `./art check` must pass. Mention anything pending upload.

## Tags (use these first; add new ones sparingly)

`hero` `hero-candidate` `overview` `result` `ablation` `failure` `hardware` `sim`
`website` `animation` `talk` `hypothesis`

## Git

- Commit here after each change. Never force-push.
- Submodules: commit inside `paper/` or `code/` first, push it, then commit the new
  submodule pointer here.
