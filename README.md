# Agents Need a Platform: curriculum

A self-paced course for platform engineers moving from chatbots to CLI agents (Claude Code, Codex, Antigravity CLI). The text lives in `docs/` and builds to a static site with [Zensical](https://zensical.org/). Labs are in a separate repo. Its address is `extra.labs_url` in `mkdocs.yml`, and lessons link to it with the `lab()` macro (`tools/site_macros.py`): `{{ lab("modules/03-budget/README.md#a-naive") }}`, or `{{ lab() }}` for the repo root. Never write the address out; `task links` fails on it. A page whose text contains `{{` that is not a macro (as in `appendix/diffs.md`) needs `render_macros: false` in its front matter.

Claude helped me build this course, but these are hard lessons I (Jarrett) learned while building with tools such as Claude Code, Codex, Gemini CLI (now Antigravity CLI), and others.

## Build locally

Needs Python 3.11 or newer and [go-task](https://taskfile.dev/).

```sh
task docs:serve   # live preview
task check        # build + link check + scrub; CI runs the same
```

`task check` makes `.venv/` with `zensical==0.1.3` (pinned in `requirements-docs.txt`; Zensical is still beta) and writes `site/`.

## Checks

- `task links`: lesson sources that write out the labs address, then internal links and anchors in `site/`. Links under `extra.labs_url` are resolved against a `../labs` checkout (or `$LABS_DIR`) and skipped with a notice when absent.
- `task scrub`: generic patterns (GUIDs, Azure resource paths, non-`example.com` emails, Atlassian and SharePoint links) over tracked files. `task check` also scans the built `site/`.

## Enable Pages

Both pipelines run build, links, scrub, then deploy, on the default branch only. `.github/workflows/check.yml` runs the same `task check` on pull requests. A failure in any step blocks deploy.

**GitHub Pages** (`.github/workflows/pages.yml`)
1. Repo, Settings, Pages, Source: **GitHub Actions**.
2. Push to `main`.
3. If the environment `github-pages` has branch rules, allow `main`.

**GitLab Pages** (`.gitlab-ci.yml`)
1. Push to the default branch; the `pages` job publishes `site/`.
2. Settings, Pages: choose visibility and whether to use a unique domain.
3. Runners need network access to PyPI and taskfile.dev.
