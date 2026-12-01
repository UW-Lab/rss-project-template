# Setup instructions for the student's coding agent

If the student gave you only a link to a GitHub page (the org page or a template) instead
of a prompt, this file is what they meant: carry on here.

You are setting up a new RSS 2027 project for a student, from the templates in
https://github.com/UW-Lab. Do as much as you can yourself. Stop only for
the few steps that need the student's own logins or clicks, ask for them clearly,
and continue when they're done.

**Advisor's Overleaf email: `rosario@cs.uw.edu`** (the paper is shared with it in step 7;
`ADVISOR_EMAIL` in `tools/new-project.sh` holds the same address).

At the end the student has, in the `UW-Lab` GitHub org:

- `UW-Lab/rss27-<slug>`: the project repo (from `rss-project-template`), with
- `paper/`: their Overleaf project, filled with the RSS paper template (submodule),
- `code/`: `UW-Lab/rss27-<slug>-code` (from `rss-code-template`, submodule),
- a paper that compiles and passes `rsscheck` in the seedling stage.

## Rules

- Never ask for, print, or write down a password or token (not in chat, files, commits,
  or command lines). The student types the Overleaf token only into git's own prompt.
- Never force-push. Never delete a repo or an Overleaf project.
- Never fill in the paper's key ideas (the seedling form), the hypothesis, the
  self-review scores or the checklists, even to "get the student started": the student
  types those by hand.
- New repos are private and always created in `UW-Lab` (don't ask where).
- Repo names are always `rss27-<slug>` (project) and `rss27-<slug>-code` (code).
- If a step fails, show the student the exact error and what to do; don't guess around it.

## 1. Check the tools

Run these and report what's missing in one message:

```bash
git --version
gh --version && gh auth status
python3 --version          # needs >= 3.11
latexmk -v || docker --version   # either one, so rsscheck can compile the paper
```

- `gh` not installed: https://cli.github.com. Not logged in: the student runs
  `gh auth login` themselves (in Claude Code: type `! gh auth login`).
- Then run `gh auth setup-git`: the templates and project repos are private to the lab
  org, and this lets git use the gh login for github.com.
- Python < 3.11: ask them to install a newer Python (e.g. via `uv` or their package manager).
- Neither `latexmk` nor `docker`: setup still works; say that `rsscheck` can't compile
  until one is installed (TeX Live, or Docker Desktop).

Then check the student belongs to the lab org (needed to create repos there):

```bash
gh api user/memberships/orgs/UW-Lab --jq .state   # must print: active
```

- `pending`: they have an invitation; accept it at https://github.com/orgs/UW-Lab/invitation
  (or `gh api -X PATCH user/memberships/orgs/UW-Lab -f state=active`).
- An error (404): they're not a member. Ask them to request an invitation from their
  advisor, and stop until they're in.

## 2. Ask the student, in one message

1. **Project name**: a few words about the project (e.g. "tactile insertion").
2. **Overleaf git URL**. Tell them how to get it:
   - overleaf.com > New Project > Blank Project (any name).
   - In the project: Menu > Integrations (or the Git button) > Git: copy the URL,
     e.g. `https://git.overleaf.com/6b0b56aeb93f3c6d7fd1c619`.
   - Account Settings > Git integration: create a git token (keep it private; they'll
     paste it into git's prompt in step 3, not into this chat).
   - If they can't find either, point them to Overleaf's guide, which has screenshots:
     https://www.overleaf.com/learn/how-to/Git_integration
3. Which folder to put the project in (default: the current directory).

**Make the slug** from the project name: lowercase; anything other than letters and
digits becomes a single hyphen; trim hyphens at the ends; drop a leading `rss27`/`rss-27`/`rss`
the student may have typed; keep it under ~40 characters. The repo is
`rss27-<slug>`, e.g. "Tactile Insertion!" -> `rss27-tactile-insertion`. Show the student
the two repo names (`rss27-<slug>`, `rss27-<slug>-code`) before creating them, and check
neither exists yet:

```bash
gh repo view UW-Lab/rss27-<slug> >/dev/null 2>&1 && echo "taken"
```

If it's taken, propose a variant (e.g. add a word) and confirm with the student.

## 3. Overleaf access (the student does this once)

Your shell can't answer git's password prompt, so the student stores the token:

```bash
git config --global credential.helper        # if this prints nothing, run the next line
git config --global credential.helper store  # macOS: osxkeychain is usually set already
git ls-remote <overleaf-git-url>
```

They run these themselves (in Claude Code: prefix each with `!`). At the prompt:
username `git`, password = the Overleaf git token. Then check it worked:

```bash
GIT_TERMINAL_PROMPT=0 git ls-remote <overleaf-git-url> >/dev/null && echo ok
```

## 4. Create the project repo

```bash
gh repo create UW-Lab/rss27-<slug> --private \
    --template UW-Lab/rss-project-template --clone
cd rss27-<slug>
```

GitHub fills a new template repo asynchronously: if the clone is empty, wait a few
seconds and run `git pull origin main`.

## 5. Run the setup script

```bash
tools/new-project.sh <overleaf-git-url>
```

It creates `UW-Lab/rss27-<slug>-code` (named after this repo), copies the paper template into the Overleaf project
(a normal commit on top of Overleaf's starter file), adds both as submodules, and pushes.
Exit code 2 means Overleaf access isn't stored yet: go back to step 3.

## 6. Verify

```bash
git submodule status                      # paper and code both checked out
./art check                               # artifact registry OK
cd paper && python3 tools/rsscheck.py     # expect "0 FAIL ... OK for seedling"
```

Warnings in seedling are expected (unfilled key ideas, placeholders).

## 7. Tell the student what's left (they must click these)

Overleaf has no API for sharing, so print these with the real link
(`https://www.overleaf.com/project/<id>`, where `<id>` is the last part of the Overleaf git URL):

1. **Share the Overleaf project with the advisor** (required: the advisor reviews and
   rolls out template updates through it): open the link, then
   Share > `rosario@cs.uw.edu` > Can edit > Share. Ask the student to confirm they did it.
2. **Main document**: Menu > Settings > Main document = `00_main.tex`.
   The PDF should show "BACKRONYM: Title that draws in reader" with a seedling icon.
3. **GitHub access**: nothing to do. Every member of the org can already open both repos.

## 8. Orient the student (short)

Read `AGENTS.md` and `paper/AGENTS.md`, then tell the student in a few lines:

- The paper is in the **seedling** stage: they write each section's key ideas (one sharp
  claim per bullet) by hand in Overleaf; double-click the PDF to jump to the source line.
  Their agent won't write them, but will critique them on request.
- They never run checks themselves: you (their agent) check the paper against the RSS
  rules after every change you make, and whenever they say "ready for review" or
  "ready to submit". Don't tell them about `rsscheck`; just report what needs fixing.
- Every plot, photo or video goes through `./art add` (see `README.md`).
- The authors-only pages at the end of the PDF show the RSS timeline, the self-review
  form, and the checklists.

From now on, follow `AGENTS.md` (project) and `paper/AGENTS.md` (paper) in this repo.
