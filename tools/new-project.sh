#!/usr/bin/env bash
# One-time setup of a project repo made from rss-project-template:
#   1. creates <project>-code from rss-code-template (private, same owner as this repo),
#   2. puts rss-paper-template into your (blank) Overleaf project,
#   3. adds both as submodules (paper/, code/) and pushes.
#
# Usage:  tools/new-project.sh <overleaf-git-url> [<existing-code-repo-url>]
#   <overleaf-git-url>: Overleaf > Menu > Integrations > Git, e.g. https://git.overleaf.com/6b0b...
#   Needs: git, gh (logged in), python3 >= 3.11. Overleaf asks for user "git" + a git token.
set -euo pipefail

TEMPLATE_ORG=${TEMPLATE_ORG:-UW-Lab}
PAPER_TEMPLATE=${PAPER_TEMPLATE:-https://github.com/$TEMPLATE_ORG/rss-paper-template.git}
CODE_TEMPLATE=${CODE_TEMPLATE:-$TEMPLATE_ORG/rss-code-template}
# The advisor's Overleaf email: every new paper is shared with it (Overleaf has no API
# for sharing, so the script prints the one-click step). Also named in SETUP.md.
ADVISOR_EMAIL=${ADVISOR_EMAIL:-rosario@cs.uw.edu}
# The advisors' GitHub team: gets Maintain on both new repos (empty: skip this step).
ADVISOR_TEAM=${ADVISOR_TEAM:-}

# The templates are private to the lab org: let git use the gh login for github.com
# (other hosts, e.g. Overleaf, keep their own credentials).
if command -v gh >/dev/null 2>&1; then
  export GIT_CONFIG_COUNT=2 \
    GIT_CONFIG_KEY_0=credential.https://github.com.helper GIT_CONFIG_VALUE_0= \
    GIT_CONFIG_KEY_1=credential.https://github.com.helper GIT_CONFIG_VALUE_1='!gh auth git-credential'
fi

die() { echo "new-project: $*" >&2; exit 1; }
[ $# -ge 1 ] || die "usage: tools/new-project.sh <overleaf-git-url> [<existing-code-repo-url>]"
OVERLEAF=$1
CODE_URL=${2:-}

cd "$(git rev-parse --show-toplevel)"
[ -e paper ] && die "paper/ already exists: this project is already set up"
NAME=$(basename "$PWD")
[[ "$NAME" =~ ^rss27-[a-z0-9]+(-[a-z0-9]+)*$ ]] || \
  echo "new-project: warning: '$NAME' doesn't follow the naming rule rss27-<slug> (lowercase, hyphens)" >&2

# 0. Overleaf access (fail fast: an agent's shell can't answer a password prompt)
if ! GIT_TERMINAL_PROMPT=0 git ls-remote "$OVERLEAF" >/dev/null 2>&1; then
  cat >&2 <<EOT
new-project: can't read $OVERLEAF without a password prompt.
Store your Overleaf git token once (run this yourself, in a terminal):
  git config --global credential.helper >/dev/null || git config --global credential.helper store
  git ls-remote $OVERLEAF
Username: git   Password: your Overleaf git token (Overleaf > Account Settings > Git integration)
Then re-run: tools/new-project.sh $OVERLEAF
EOT
  exit 2
fi

# 1. Code repo
if [ -z "$CODE_URL" ]; then
  command -v gh >/dev/null || die "needs the GitHub CLI (gh), or pass an existing code repo URL"
  OWNER=$(gh repo view --json owner --jq .owner.login)
  echo "== creating $OWNER/$NAME-code from $CODE_TEMPLATE"
  gh repo create "$OWNER/$NAME-code" --private --template "$CODE_TEMPLATE" >/dev/null
  CODE_URL="https://github.com/$OWNER/$NAME-code.git"
  sleep 3   # GitHub fills template repos asynchronously
fi

# 1b. Advisors get Maintain on both repos (you're admin of what you create, so you can grant it)
if [ -n "$ADVISOR_TEAM" ] && command -v gh >/dev/null 2>&1; then
  OWNER=${OWNER:-$(gh repo view --json owner --jq .owner.login)}
  for repo in "$NAME" "$NAME-code"; do
    gh api -X PUT "orgs/$OWNER/teams/$ADVISOR_TEAM/repos/$OWNER/$repo" -f permission=maintain >/dev/null 2>&1 \
      && echo "== $ADVISOR_TEAM team: Maintain on $OWNER/$repo" \
      || echo "new-project: warning: couldn't give the $ADVISOR_TEAM team access to $OWNER/$repo; ask your advisor" >&2
  done
fi

# 2. Paper: template files on top of Overleaf's starter commit (a normal push, never forced)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
echo "== cloning your Overleaf project"
git clone -q "$OVERLEAF" "$tmp/overleaf"
if [ -f "$tmp/overleaf/00_main.tex" ]; then
  echo "   already contains the paper template; leaving it as is"
else
  echo "== copying rss-paper-template into it"
  git clone -q --depth 1 "$PAPER_TEMPLATE" "$tmp/template"
  version=$(git -C "$tmp/template" rev-parse --short HEAD)
  git -C "$tmp/overleaf" rm -rq --ignore-unmatch .
  (cd "$tmp/template" && git ls-files | grep -v -x 'README.md' | tar -cf - -T -) | (cd "$tmp/overleaf" && tar xf -)
  echo "$TEMPLATE_ORG/rss-paper-template@$version" > "$tmp/overleaf/setup/TEMPLATE_VERSION"
  git -C "$tmp/overleaf" add -A
  git -C "$tmp/overleaf" commit -qm "Start from $TEMPLATE_ORG/rss-paper-template@$version"
  git -C "$tmp/overleaf" push -q origin HEAD
fi

# 3. Submodules, project name, push
echo "== adding submodules"
git submodule add -q "$OVERLEAF" paper
git submodule add -q "$CODE_URL" code
sed -i.bak -e "1s/.*/# $NAME/" -e "s/{{PROJECT}}/$NAME/g" README.md && rm -f README.md.bak
git add -A
git commit -qm "Set up $NAME: paper (Overleaf) and code submodules"
git push -q

./art check || true
PROJECT_ID=$(basename "${OVERLEAF%/}"); PROJECT_ID=${PROJECT_ID%.git}
cat <<EOF

Done. Next (in Overleaf, https://www.overleaf.com/project/$PROJECT_ID):
  1. Share it with your advisor: Share > $ADVISOR_EMAIL > Can edit > Share
  2. Menu > Settings > Main document = 00_main.tex
  3. cd paper && python3 tools/rsscheck.py      (the paper starts in seedling)
The GitHub repos are in $TEMPLATE_ORG, where your advisor already has access.
EOF
