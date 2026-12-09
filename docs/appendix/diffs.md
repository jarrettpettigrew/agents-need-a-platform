---
render_macros: false
---

# The diffs

The course cites commits from my homelab repo, which is both sprawling and private. So here are the relevant parts: a few lines that show the thing the course says. Excerpts are trimmed ("[...]" marks a cut), and host names are replaced ("router", "server"). Every sha in the course links to its entry here; entries are grouped by the first module that cites them.

## Module 2: Scope

### `9148c0a`: The plan-first rule, before and after { #9148c0a }

2026-11-08. A subagent had to stop and show a plan before any write, which meant a round trip even for work that lands as a reversible commit. The rule below went from asking for a plan before every write to letting worktree writes under an approved plan skip the round trip; everything else still waits on a plan.

```diff
-- **Subagents plan before acting:** Before any state-changing write, edit, deploy, or SSH command, a subagent presents a short plan (steps + commands + risk) to the supervisor [...]
+- **Subagents plan before acting:** worktree writes under an approved plan become WIP commits; landing review checks them against the brief. Other state-changing writes, edits, deploys and SSH commands wait on a plan (steps, commands, risk) returned as `BLOCKED <sha>`. [...]
```

## Module 3: Budget

### `52d104d`: File sizes, before and after the first cut { #52d104d }

2026-10-09. This one is numbers, not a diff. The always-on file (`CLAUDE.md`) grew until most bullets restated a doc that already existed, and the first cut kept one rule and one pointer per bullet. The sizes are the bytes of the file at each point (`wc -c`):

| Date | Bytes | What happened |
|---|---|---|
| 2026-04-25 | 3601 | An early version of the file |
| 2026-09-30 | 80489 | The commit before the cut |
| 2026-10-09 | 31623 | The first cut |
| 2026-11-06 | 5562 | A month of smaller cuts later |

The commit message says the same thing in its own words:

```text
CLAUDE.md had grown to ~80 KB, with most bullets restating their docs/
section in full, dated instances included. Cut it to one rule plus one
pointer per bullet (~31.6 KB), [...]
```

### `0ef52cf`: My paraphrase beside the real line { #0ef52cf }

2026-09-12 (Modules 3 and 9). My rule said to work inline and ask before spawning whenever the session prompt restricted dispatch. It was built on a paraphrase of the vendor's restriction that dropped the restriction's own exception clause. The fix quotes the real wording, which carries the exception, and this commit message says so.

```diff
-[...] The test: if the session prompt restricts unprompted dispatch, work inline and ask before spawning; otherwise delegate by default.
+[...] whose observed wording (2026-09-12) is *"Do not use the Agent tool, workflows, or deep-research unless the user, a CLAUDE.md file, or a skill asks for it."* [...]
```

And from the message, naming the paraphrase:

```text
The old bullet
paraphrased the injected restriction as "do not call the Agent tool unless the
user requested it", dropping its own exception clause.
```

## Module 4: Compress

### `7add4c5`: The checker's rule table for a writer report { #7add4c5 }

2026-11-07. Literal templates fixed the structure of a hand-back, but word caps drifted. A small hook now denies a report that misses its kind's first line, labels, label order, or word cap (with 20% slack). This is the table it checks against, trimmed to two kinds.

```python
KINDS = {
    "writer": {
        "line1": ("DONE", "PARTIAL", "BLOCKED"),
        "labels": ("Changed:", "Checks run:", "Scope:", "Open:"),
        "optional": (),
        "word_cap": 240,  # 200 + 20%, outside the Checks run block
        "cap_excludes": "Checks run:",
    },
    "investigator": {
        [...]
        "word_cap": 360,  # 300 + 20%, whole message
```

### `a4b2620`: The guard that denies a backgrounded lint { #a4b2620 }

2026-11-08. Writers ran the lint in the background and handed back before it finished, so their reports included results the run had not produced. A guard now denies that one command inside a subagent.

```bash
# Subagents hand back when their Bash call returns; a backgrounded `task lint` is still running
# then. `agent_type` is set only for PreToolUse inside a subagent.
check_lint_bg() {
  [ -n "$agent_type" ] || return 1
  [ "$bg" = "true" ] || return 1
  printf '%s' "$flat" | grep -Eq "${pre}task[[:space:]]+lint${end}" || return 1
  printf '%s' 'Run `task lint` in the foreground; hand back only after it finishes.'
}
```

## Module 5: Trigger

### `6328225`: The always-on line removed, and the hook that replaced it { #6328225 }

2026-11-06. A reminder to run a skill after a plan is approved lived in the always-on file. This commit deletes the line and fires the same reminder from a hook on the approval itself.

```diff
-- **After plan approval:** invoke the `seed-and-compact` skill before the first state-changing step, except when the plan only does discovery or presents a report/question.
[...]
+# PostToolUse hook (matcher ExitPlanMode): after the user approves a plan, remind the session
+# to run seed-and-compact. [...]
[...]
+jq -nc '{hookSpecificOutput:{hookEventName:"PostToolUse",additionalContext:"Plan approved: invoke the `seed-and-compact` skill before the first state-changing step."}}'
```

### `4d5d05d`: The inline message replaced by a file path { #4d5d05d }

2026-06-07. A backtick in a commit message fired a real deploy to my router. The merge task substituted the message into a shell command, so the backtick ran as a command; it ran as a subprocess of a call the gate had approved, which is why the gate never saw it. The fix passes a file path instead of the text. The inline `MSG=` form came from an earlier fix, cbea43a (2026-05-24), whose message says it replaced a nested model call with `MSG=` so the merge step would be deterministic.

```diff
-      MSG:
-        sh: echo "${MSG:-}"
+      # Pass the commit message as a FILE PATH, never as inline text. go-task
+      # templates task-arg VALUES at ingestion and substitutes them into shell
+      # command strings, so a `MSG="...`backtick`..."` would execute (it once
+      # fired a real router deploy) and a `MSG="...{{...}}..."` crashes ingestion.
+      # A path is inert (no backticks, no `{{`); git -F reads the file literally.
+      MSGFILE: '{{.MSGFILE | default ""}}'
```

## Module 6: Freeze

### `ac52dd1`: The timeout chain { #ac52dd1 }

2026-08-23. The approval popup had no timeout of its own while the hook gave up after 300 seconds, so a "yes" typed after that went into a file nobody was reading. Eight such answers were left behind, each one a "yes". The commit also found the worse half: a hook the harness kills produces no decision, and no decision lets the command run. So every deadline has to fire before the one above it.

```text
The popup ran `read -r -p` with no timeout while the hook gave up at 300s, so a
human who returned to a lapsed gate typed an approval into a file no process was
reading [...]. Eight orphaned `/tmp/claude-gate-*` answer files were still on [...]
when this was written, EVERY ONE containing `yes`: eight approvals silently discarded, [...]
```

```python
# means the tool call PROCEEDS (fail-open). So a lapsed ROUTER-deploy gate would
# become a silent APPROVAL — strictly worse than having no gate, because it still
# looks armed. Every deadline must therefore fire strictly before the one above it:
#
#   PANE_READ_SECONDS  <  GATE_POLL_SECONDS  <  settings.json "timeout"  <=  harness cap
#        1700          <        1740         <          1800             <=      1800
```

### `a8f91e5`: The yes has to be the user's own { #a8f91e5 }

2026-06-19 (Modules 6 and 7). Under auto mode, the permission classifier refused an agent-config edit that a teammate tried to make on a relayed approval. It refused the orchestrator too when it picked up the just-blocked edit. The commit records the rule that came out of it: an approved plan passed along to a helper does not count as the user's own confirmation.

```diff
+- **Editing an agent definition (`.claude/agents/*.md`) needs the user's *own* in-session confirmation — don't delegate it.** A teammate can't carry the write: under auto mode the permission classifier refuses it as *self-modification of agent config, authorized only by a teammate message, not the user's own request* — and an approved plan relayed to the teammate does **not** count as that confirmation. The orchestrator then picking up the just-blocked edit is refused too, as *tunneling around the block / permission laundering*. [...] either way the authorizing act must be the user's own, not a relayed message or plan-approval-by-proxy.)
```

## Module 7: Isolate

### `794bba5`: Read-only by construction, not by intention { #794bba5 }

2026-08-14. The commit says why the roster of agent definitions matters. Two built-in agents carry unrestricted shell access and no allowlist, so a built-in is read-only only if it intends to be, while a roster agent's definition draws the line. It adds one sentence of rule and a note on when a built-in is still the right pick.

```diff
+[...] **A built-in is not a substitute for a roster agent** — `Explore` and `general-purpose` carry unrestricted `Bash` and no allowlist, so `diagnostician` and `app-prober` are read-only *by construction* where a built-in doing the same job is read-only only by intention, [...] Built-ins are for work no roster agent owns (e.g. repo-local search).
```

### `9aedcd3`: The one-line command that lists deleted tests { #9aedcd3 }

2026-11-16. A deleted test cannot fail, so the check stayed green when a writer's edit dropped tests. The commit message says it happened once, and adds the command that lists them.

```text
A deleted test cannot fail, so task check stays green when a writer's
edit drops tests; effort 3's truncation of
checks/test_single_sources.py lost eight that way.
```

```diff
+**Deleted test.** A `def test_*` in `<into>` that the candidate no longer has under that name. List the candidates with `git -C <checkout> diff -M <into>...HEAD -U0 -- '*test_*.py' | grep -E '^-\s*def test_'`, then drop each name that also appears on a `+` line (a changed signature). A landing deletes a test only when its brief names the deletion. [...]
```

## Module 8: Distrust

### `a7b239b`: A check replaced by a build { #a7b239b }

2026-10-26. On my Mac, `darwin-rebuild check` failed without root, which made it look safe. Adding sudo made it do a full activation (Dock restart, brew bundle, Home Manager), because the activate script's shebang wipes the variable that tells it to stop at checking. The fix builds the system and never activates it.

```diff
-          RUN_CMD: '{{if eq OS "darwin"}}darwin-rebuild check --flake ".#{{ .HOSTNAME_SHORT }}"{{else}}[...]'
+          # darwin is build-only, not `darwin-rebuild check`: the activate script's
+          # `#!/usr/bin/env -i` shebang drops `checkActivation`, so `check` fully activates.
+          RUN_CMD: '{{if eq OS "darwin"}}nix build --no-link --print-out-paths ".#darwinConfigurations.{{ .HOSTNAME_SHORT }}.system"{{else}}[...]'
```

### `5224318`: nftables added to the health list { #5224318 }

2026-08-22. The router's health check ANDs a list of services, and the firewall was not on the list, so a firewall that failed to load would still read healthy. This commit adds it and notes why two other services stay off the list.

```diff
+    # Membership test: `is-active` must genuinely mean the thing works. nftables qualifies —
+    # it is oneshot + RemainAfterExit, so active means the ruleset loaded and stayed loaded,
+    # and a failed load would otherwise leave router with no firewall and no NAT while
+    # `task health` read green. [...]
     units = [
       [...]
       "dnsmasq"
+      "nftables"
       "prometheus-dnsmasq-exporter"
```

### `9213ac3`: Repo git hooks disabled in my shell { #9213ac3 }

2026-10-30. A sandboxed session can write hooks into any repo it works in, and my own unsandboxed git would run them. A repo's config beats the global one, so the commit sets the hooks path through environment variables, which beat both, and points it at an empty directory.

```nix
    # Repo hooks are sandbox-writable and `.git/config` beats global config; command-line env beats both.
    sessionVariables = {
      GIT_CONFIG_COUNT = "1";
      GIT_CONFIG_KEY_0 = "core.hooksPath";
      GIT_CONFIG_VALUE_0 = "${pkgs.emptyDirectory}";
    };
```

### `e2c3cf1`: A vendor plugin's word match, with no exit-code check { #e2c3cf1 }

2026-11-03 (Modules 8 and 9). A hook from a vendor plugin searches the output of every successful shell call for a handful of denial-sounding words. With no check on the exit code, merely reading docs that contain those words fires it, and the block it injects tells the agent to offer a wider grant. The commit writes down the rule I follow instead.

```text
[...] It greps stdout+stderr, case-insensitively, for `operation not permitted|permission denied|EPERM|EACCES|sandbox.*denied|landlock` with no exit-code check, so any output merely containing those words fires it (this repo's docs do). [...]

Rule: a Bash call that succeeded with its expected output means carry on. A failing command is the real signal; [...]
```
