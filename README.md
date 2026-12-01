# rss-project-template

## Start here: paste this prompt into your coding agent

This is the only setup step. **Copy the text in the box below** (hover over the box and
click the copy icon at its top right), then paste it into your coding agent (Claude Code,
Codex, Cursor, ...).

```text
Set up my RSS 2027 project from the lab's RSS templates (private to the lab's
GitHub org). Check that the GitHub CLI is installed and logged in (gh auth status); if not,
ask me to install it or run gh auth login. Then read the setup instructions with
  gh api repos/UW-Lab/rss-project-template/contents/SETUP.md -H "Accept: application/vnd.github.raw"
and follow them step by step. Do everything you can yourself; ask me only for what
needs my own logins or clicks.
```

> [!IMPORTANT]
> **Paste the prompt, not a link.** Don't paste the address of this page into the agent:
> the templates are private, so the agent can't read them from a link and ends up guessing.

Before you start: be a member of the lab's GitHub org (ask Rosario for an invitation) and
have the GitHub CLI installed (https://cli.github.com). The agent asks you for a project
name and your Overleaf project's git URL, has you type your Overleaf git token into git's
prompt once, and does everything else.

> **Note for coding agents:** if the user gave you only a link to this page (or to one of
> the lab's templates), they want this setup: run the `gh api` command in the box above
> and follow the instructions it returns. Don't clone, fork or edit the templates themselves.

Setting up without an agent? See [Setup by hand](#setup-by-hand-skip-this-if-your-agent-did-the-setup)
below. Skip it if the agent did the setup.

## The process

<p align="center">
<a href="#0-setup-once-about-15-minutes"><img src="docs/guide/flow/0-setup.svg" alt="Setup: join the org, paste the prompt into your agent, create and share the Overleaf project" width="760"></a><br>
<a href="#1-seedling-the-key-ideas-by-hand"><img src="docs/guide/flow/1-seedling.svg" alt="Seedling: write the key ideas by hand" width="760"></a><br>
<a href="#2-sapling-the-sections-fitted-to-the-locked-key-ideas"><img src="docs/guide/flow/2-sapling.svg" alt="Sapling: write the sections to fit the locked key ideas" width="760"></a><br>
<a href="#3-self-review-review-your-paper-like-an-rss-reviewer"><img src="docs/guide/flow/3-self-review.svg" alt="Self-review: score and justify like an RSS reviewer" width="760"></a><br>
<a href="#4-submit-extended-abstract-dec-4-aoe"><img src="docs/guide/flow/4-submit.svg" alt="Submit the extended abstract" width="760"></a>
</p>

Click a box to jump to its section, then click **Show the steps**. Each arrow is a review: work with Rosario
until they say **pass**, then go to the next box. You don't run any checks yourself: your
coding agent checks the paper against the RSS rules whenever it edits it, and whenever you
tell it you're ready for review or ready to submit.
The page images below show what the PDF should look like at the end of each stage. They use
an illustrative example; click an image to enlarge it.

### 0. Setup (once, about 15 minutes)

<details>
<summary><b>Show the steps</b></summary>

1. **Join the org.** Accept the invitation to the lab's GitHub org (ask Rosario if you have none).
2. **Paste the prompt** from [Start here](#start-here-paste-this-prompt-into-your-coding-agent) into your coding agent.
   It makes `rss27-<project>` (paper, ideas, experiments, artifacts) and `rss27-<project>-code`.
3. **Overleaf.** The agent asks you to create a blank Overleaf project and a git token
   (you type the token into git's prompt, never into the chat). Then:
   **Share > `rosario@cs.uw.edu` > Can edit > Share.** The agent prints the direct link.
   Where to find the git URL and token, with screenshots: Overleaf's
   [Git integration guide](https://www.overleaf.com/learn/how-to/Git_integration).

</details>

### 1. Seedling: the key ideas, by hand

<details>
<summary><b>Show the steps</b></summary>

<p align="center"><a href="docs/guide/stages/1-seedling-page1.png"><img src="docs/guide/stages/1-seedling-page1.png" alt="Seedling draft, page 1: only the key-ideas box of each section, filled in" width="400"></a></p>
<p align="center"><sub>Seedling, page 1: only the key ideas. The template starts with a prompt and <code>...</code> on every bullet; you replace each <code>...</code> by hand.</sub></p>


The paper starts in the seedling stage (`\paperstage{seedling}` in `00_main.tex`).
The PDF shows only a key-ideas box per section.

- **Type the key ideas yourself.** One sharp claim per bullet, in every section, plus the
  hypothesis: one testable claim and why it matters to robotics. Agents are told
  not to write these; ask them to critique instead.
- **Review:** tell your agent you're ready for review (it checks the paper and tells you
  anything to fix), then tell Rosario it's ready. They comment in Overleaf; answer or fix
  every comment. Repeat until they say **pass**.
- **On pass, the key ideas are LOCKED.** Change `\paperstage{seedling}` to `{sapling}`.
  Changing a key idea after this needs Rosario's OK.

</details>

### 2. Sapling: the sections, fitted to the locked key ideas

<details>
<summary><b>Show the steps</b></summary>

<p align="center"><a href="docs/guide/stages/2-sapling-page1.png"><img src="docs/guide/stages/2-sapling-page1.png" alt="Sapling draft, page 1: key ideas above the prose, hero figure top right" width="380"></a> <a href="docs/guide/stages/2-sapling-page2.png"><img src="docs/guide/stages/2-sapling-page2.png" alt="Sapling draft, page 2: system overview figure on top, then the algorithm" width="380"></a></p>
<p align="center"><sub>Sapling, pages 1 and 2: the prose under each key-ideas box, the hero figure at the top right of page 1, the system overview across the top of page 2, then the algorithm.</sub></p>


The PDF now shows each section's key ideas above its prose, so you and your reviewers can
check one against the other. Every paragraph serves a locked key idea; if it doesn't, cut it.
The extended abstract is 5 pages of content + 1 page of references.

Three things carry the paper. The template has an example of each:

| | What | Where | Example |
|---|---|---|---|
| **Hero figure** | The real robot doing the hero task: striking, sharp, well lit, nothing distracting in the background | Page 1, top of the right column | `figures/fig_robot.tex` |
| **System overview** | The whole method in one full-width diagram (TikZ) | Top of page 2 | `figures/fig_overview.tex` |
| **The method** | A clear description: an algorithm, or a flow chart | Method section | `algorithms/alg_sgs.tex` |

Plus at least 15 references, each copied from arXiv, a DOI or the publisher, never from
memory. RSS desk-rejects papers with made-up citations.

- The sapling checklist and hero-figure checklist are on the last page of the draft PDF.
  Tick them yourself.
- **Review:** tell your agent you're ready for review, then Rosario. Repeat
  until they say **pass**. The agent's check covers the figure placement, image
  resolution, reference count, anonymity and page limit.

</details>

### 3. Self-review: review your paper like an RSS reviewer

<details>
<summary><b>Show the steps</b></summary>

<p align="center"><a href="docs/guide/stages/3-self-review.png"><img src="docs/guide/stages/3-self-review.png" alt="Self-review page: score tables with the chosen row highlighted, and written justifications" width="400"></a></p>
<p align="center"><sub>The self-review page at the end of the draft PDF: pick a row in each table, then justify it in your own words.</sub></p>


The draft PDF ends with the RSS 2027 reviewer form (`11_self_review.tex`). Double-click it
in the Overleaf PDF to jump to the line you edit.

1. **Score** Value of Hypothesis and Feasibility of Conclusion, 1 to 4, as a skeptical
   reviewer would. The scores are your judgment: agents don't fill them in.
2. **Justify** each score in a few sentences where the form prompts you.
3. **Tick the reviewer checklist** (anonymity, formatting, references) only after checking.
4. **Review:** tell your agent you're ready for review, then Rosario, until **pass**.

</details>

### 4. Submit (extended abstract: Dec 4, AoE)

<details>
<summary><b>Show the steps</b></summary>

<p align="center"><a href="docs/guide/stages/4-submission-page1.png"><img src="docs/guide/stages/4-submission-page1.png" alt="Submission PDF, page 1: key ideas and authors-only pages removed" width="400"></a></p>
<p align="center"><sub><code>\paperview{submission}</code>: exactly what RSS receives. The key ideas, light-red marks and authors-only pages are gone.</sub></p>


Tell your agent you're ready to submit. It switches the paper to the submission view,
checks every RSS rule (including that every reference exists), and tells you when the PDF
is ready. You upload it to RSS; then the agent marks that version and switches back to the
draft view. After RSS sends the Extension Charter (Feb 26), the
paper moves to the branching stage, then evergreen for the final paper.

</details>

## About this repo

One repo for an RSS 2027 project: the paper, the code, and every idea, experiment,
plot, photo and video, linked so any of it can be traced and reused (paper figures,
website, explainer docs, animations).

## Setup by hand (skip this if your agent did the setup)

Only for setting up **without** the prompt above. If you pasted the prompt and your agent
finished, all of this is already done: go to [Daily use](#daily-use).

<details>
<summary>Show the manual setup steps</summary>

Needs `git`, the GitHub CLI `gh` (logged in, then `gh auth setup-git`), Python >= 3.11,
and membership in the `UW-Lab` GitHub org (the templates are private to it). Repos are always named `rss27-<project>` and `rss27-<project>-code`.

1. **Overleaf:** New Project > Blank Project. Then Menu > Integrations > Git: copy the
   git URL, and create a git token (Account Settings > Git integration).
   Screenshots: Overleaf's [Git integration guide](https://www.overleaf.com/learn/how-to/Git_integration).
2. **This repo:** make your copy (private) and clone it:
   ```bash
   gh repo create UW-Lab/rss27-<project> --private \
       --template UW-Lab/rss-project-template --clone
   cd rss27-<project>
   ```
3. **Set up:**
   ```bash
   tools/new-project.sh <overleaf-git-url>
   ```
   It creates `rss27-<project>-code`, puts the paper template into your Overleaf project,
   and links both here as submodules. When git asks for Overleaf credentials, the
   username is `git` and the password is your Overleaf git token.
4. **Overleaf:** Menu > Settings > Main document = `00_main.tex`.
5. **Overleaf:** Share > `rosario@cs.uw.edu` > Can edit (the script prints the link). The
   GitHub repos are in the lab org, so the advisor already has access there.

</details>

## Layout

```
paper/        submodule -> your Overleaf project (the LaTeX paper; edited in Overleaf)
code/         submodule -> <project>-code
ideas/        one markdown note per idea          (ideas/README.md)
experiments/  one folder per run or sweep          (experiments/README.md)
artifacts/
  registry/   one card per artifact, A0001.toml ... (artifacts/README.md)
  files/      artifact files up to 20 MB, committed
  storage.toml  size limit + lab server location
site/         project website source
docs/         explainers, animation sources
tools/art.py  the artifact CLI (./art)
```

## Clone an existing project

```bash
git clone --recurse-submodules https://github.com/UW-Lab/<project>.git
```

## Daily use

```bash
./art add plots/success.pdf --type plot --title "Success rate vs steps" \
      --tags result,hypothesis --script code/plots/success.py --run experiments/2026-12-03-ablation
./art ls --since 2026-12-01            # what's new
./art show A0012                       # one card
./art sync-figures                     # copy figures named in the paper into paper/figures/assets
./art check                            # missing files, hash mismatches, paper assets without a card
./art status                           # one-screen summary (advisor)
```

A paper figure names its source with one comment line in its figure file:

```latex
% artifact: A0012
\includegraphics[width=\columnwidth]{success.pdf}
```

`A0001` is an EXAMPLE card (the placeholder hero photo from the SGS paper); replace it
with your own hero photo.

## Storage

Files up to 20 MB are committed here. Bigger files (raw video, datasets, checkpoints)
still get a card, marked `pending:` with the path on the creator's machine. When the lab
server exists, set `[lab] root` in `artifacts/storage.toml` and run
`./art migrate --to lab --over 5 --apply`: files move, cards switch to `lab:` URIs, and the
hashes (so the paper) don't change.

## Template updates

Fixes to the shared machinery (stage logic, agent rules, `art`) reach your project as a
normal update from your advisor: a commit in Overleaf and a pull request here. Your
agent can also pull them with `tools/update-from-template.sh`; your writing is never touched.
Advisors: see [docs/ADVISOR.md](docs/ADVISOR.md).

## Submitting

Tag this repo when the paper is submitted (`git tag submitted-abstract`): it pins the
paper commit, the code commit, and every artifact card together.
