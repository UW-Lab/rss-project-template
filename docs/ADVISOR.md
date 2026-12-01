# Advisor notes

## Roll a template update out to every project

```bash
git clone https://github.com/UW-Lab/rss-project-template.git && cd rss-project-template
tools/rollout.py            # dry run: what would change in each rss27-* project
tools/rollout.py --apply    # commit to each Overleaf paper + open a PR on each project repo
tools/rollout.py --only rss27-foo --apply
```

It updates a project only if the paper's `rsscheck` has no new FAIL afterwards, never
force-pushes, and prints one line per project (updated / already current / skipped, and
why). Needs: `gh` (org admin), your Overleaf git token stored, and each student's
Overleaf project shared with you; docker or latexmk for the check (`--no-check` skips it).

Students and their agents can also pull an update themselves with
`tools/update-from-template.sh`; the paper's checker warns them when one is available.
