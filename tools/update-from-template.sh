#!/usr/bin/env bash
# Pull the shared machinery (checker, stage logic, agent rules, authors-only pages, art CLI)
# from the templates into this project. Never touches the paper's writing, figures or
# references, and never commits: review the changes, then commit and push yourself.
#
# Usage:  tools/update-from-template.sh
set -euo pipefail

TEMPLATE_ORG=${TEMPLATE_ORG:-UW-Lab}
PAPER_TEMPLATE=${PAPER_TEMPLATE:-https://github.com/$TEMPLATE_ORG/rss-paper-template.git}
PROJECT_TEMPLATE=${PROJECT_TEMPLATE:-https://github.com/$TEMPLATE_ORG/rss-project-template.git}

# The templates are private to the lab org: let git use the gh login for github.com
# (other hosts, e.g. Overleaf, keep their own credentials).
if command -v gh >/dev/null 2>&1; then
  export GIT_CONFIG_COUNT=2 \
    GIT_CONFIG_KEY_0=credential.https://github.com.helper GIT_CONFIG_VALUE_0= \
    GIT_CONFIG_KEY_1=credential.https://github.com.helper GIT_CONFIG_VALUE_1='!gh auth git-credential'
fi

# Replaced wholesale (machinery nobody edits per paper).
PAPER_MANAGED=(tools/rsscheck.py setup/stages.tex AGENTS.md CLAUDE.md
               figures/fig_rss_timeline.tex figures/fig_example.tex
               IEEEtran.cls setup/OLD_paper_template.tex setup/OLD_paper_template.pdf)
# Shown as a diff only (may hold the student's own additions).
# Keep both paper lists in sync with TEMPLATE_FILES in tools/rsscheck.py.
PAPER_REVIEW=(setup/preamble.tex 00_main.tex 11_self_review.tex 13_checklists.tex)
PROJECT_MANAGED=(docs/ADVISOR.md tools/art.py art tools/new-project.sh tools/update-from-template.sh tools/rollout.py SETUP.md AGENTS.md CLAUDE.md
                 artifacts/README.md ideas/_template.md experiments/_template/run.toml)

cd "$(git rev-parse --show-toplevel)"
[ -d paper/.git ] || [ -f paper/.git ] || { echo "paper/ is not checked out (git submodule update --init paper)"; exit 1; }
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
git clone -q --depth 1 "$PAPER_TEMPLATE" "$tmp/paper"
git clone -q --depth 1 "$PROJECT_TEMPLATE" "$tmp/project"

changed=0
for f in "${PAPER_MANAGED[@]}"; do
  if [ -f "$tmp/paper/$f" ] && ! cmp -s "$tmp/paper/$f" "paper/$f"; then
    mkdir -p "paper/$(dirname "$f")"; cp "$tmp/paper/$f" "paper/$f"; echo "updated  paper/$f"; changed=1
  fi
done
echo "$TEMPLATE_ORG/rss-paper-template@$(git -C "$tmp/paper" rev-parse --short HEAD)" > paper/setup/TEMPLATE_VERSION
for f in "${PROJECT_MANAGED[@]}"; do
  if [ -f "$tmp/project/$f" ] && ! cmp -s "$tmp/project/$f" "$f"; then
    mkdir -p "$(dirname "$f")"; cp "$tmp/project/$f" "$f"; echo "updated  $f"; changed=1
  fi
done
for f in "${PAPER_REVIEW[@]}"; do
  if [ -f "$tmp/paper/$f" ] && ! cmp -s "$tmp/paper/$f" "paper/$f"; then
    echo; echo "== review by hand: paper/$f differs from the template (not changed):"
    diff -u "paper/$f" "$tmp/paper/$f" | head -40 || true
  fi
done

if [ $changed = 0 ]; then echo "Machinery already up to date."; exit 0; fi
cat <<EOF

Next:
  cd paper && python3 tools/rsscheck.py     # must still pass
  git add -A && git commit -m "Update machinery from rss-paper-template" && git push   (Overleaf)
  cd .. && git add -A && git commit -m "Update from templates" && git push
EOF
