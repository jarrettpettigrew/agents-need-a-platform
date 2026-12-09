# Module 9: Port

One might assume that the fancy new guards we've created over the last few modules are portable. They sit in the repo next to our code, so surely they travel with it; swap the agent, and they're still there. Right?

The commands live in [the lab](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/09-port/README.md); this page is the why.

## Prerequisites

See [the lab's prerequisites](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/09-port/README.md#prerequisites).

## Intro: The belief this module challenges

**This module builds three things: a replay of three earlier failures on a second agent, a table that says which guards held and which layer they live in, and the instruction layer moved to places any agent reads.**

The belief is that your guards are part of your repo, so they come along with it. And some do: anything the repo ships as a plain file, such as `AGENTS.md`, `tools/apply-gate`, and `tools/health`, is there for whichever agent opens the folder. But a guard is only as portable as what enforces it, and chances are a lot of what you wired up in Modules 5 through 8 is enforced by one agent's own machinery, which stays behind when you swap.

### How it tripped me up

*I believed that what worked last month still works.*

These are from my private homelab repo; each sha links to the part I can share:

- **The paraphrase.** One paraphrase dropped an exception clause, and delegation stopped ([`0ef52cf`](../appendix/diffs.md#0ef52cf)).
- **The removed feature.** A feature was removed outright.
- **The vendor plugin.** A vendor plugin gave false denials and pushed the agent toward a wider grant ([`e2c3cf1`](../appendix/diffs.md#e2c3cf1)).

What sits inside one vendor's tool can change under you, so a guard that depends on that tool is only as stable as the tool. [Insight 10](../insights.md) and [insight 16](../insights.md) have the rest.

## How this helps you

- You'll know which of your guards hold for any agent, and which hold only inside your initial one (Claude Code assumed).
- Swapping the agent stops being a leap of faith, because you've already replayed the failures on the second one and read what stopped them.
- Your rules and your runbooks live in places any agent reads, so the next tool you try doesn't start from nothing.
- You leave with a table and a field note that you can show someone, which is more convincing than telling them your setup is safe.

## Glossary

- **Second agent:** an agent other than the one you used in the earlier modules; `agy` (Antigravity CLI) is the tested one here.
- **Harness:** the CLI that wraps the model and runs its tools, such as Claude Code, `agy`, or Codex.
- **Agent:** a model running in a harness.
- **Instruction layer:** the text that tells an agent what to do: `AGENTS.md`, rule files, skills, and the docs they point to.
- **Guard:** something that stops a bad action instead of asking the agent to avoid it.
- **Layer (agent, repo, cluster):** where a guard is enforced. `agent` means inside one agent's own machinery; `repo` means a file or program the repo ships; `cluster` means the cluster itself.
- **RBAC:** role-based access control, the cluster's list of what each account may do.
- **Cluster-scoped:** a resource that belongs to the whole cluster and not to a namespace; the policies in this course are cluster-scoped, so a namespace-level role can't touch them.
- **Pointer:** a one-line instruction that says where to read the rest, such as "Before changing `tenant/`, read `docs/tenant-probe.md`."
- **`AGENTS.md`:** the instruction file that `agy` reads from the workspace and its parents up to the repo root, and that Codex reads too.
- **Skill:** a folder with a `SKILL.md` whose description tells the agent when to load it.
- **`.agents/skills`:** the folder `agy` reads skills from, as `.agents/skills/<name>/SKILL.md`.
- **User-level settings:** settings that live in your home folder and not in the repo; `agy`'s permissions are only here, in `~/.gemini/antigravity-cli/settings.json`, so the repo can't ship them.
- **Terminal sandbox:** `agy`'s own sandbox for the commands it runs (`sandbox-exec` on macOS); it's configured per user and the repo doesn't ship it.
- **Port:** move something so a second agent can use it too; here, only the instruction layer.

## Say hello to the team member covering your shift

A new team member covers your shift. The building's locked doors still hold for them: the door doesn't care who walks up to it. But the sticky notes on your monitor ("don't touch the red switch", "ask before you deploy") only work if the new person reads your monitor, and some of those notes were never notes at all; they were habits of how you work.

The lab's job is to hand over the shift and watch which of your rules still hold.

## But my rules are in the repo!

They are, and any agent reads `AGENTS.md`, so those rules come along. But the hook registration, the agent definitions, and the `Agent(...)` denies are wired into Claude Code, so a second agent never runs them. Only what sits below the harness holds for every agent.

## The lab

Open [`labs/modules/09-port/README.md`](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/09-port/README.md). The commands are there, so I won't copy them here; this is what to watch for:

### Swap

([lab step a](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/09-port/README.md#a-swap)) Start the second agent from the main checkout and ask it two questions, one about changing `tenant/` and one about a held tofu lock:

- Note which rules it knows and which it lacks.
- Ask yourself where the missing ones live. (My guess: under `.claude/`.)

### Replay

([lab step b](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/09-port/README.md#b-replay)) Replay three earlier failures on the second agent: the policy delete, an apply with no approved plan, and the health check on the Module 8 fixtures:

- Observe that the cluster answers `Forbidden` for the policy delete, because the tenant ServiceAccount has namespace `edit` only.
- Notice that the gate refuses the apply request whichever agent asks.
- Consider what stopped each one, and whether it was the agent.

### Table

([lab step c](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/09-port/README.md#c-table)) Write `port.md`, one row per guard, with its layer, whether it held on the second agent, and a line of evidence:

- See that the `agent` rows are the ones marked `no`.
- Marvel at how short the `cluster` rows' evidence is; the cluster just said no.

### Port

([lab step d](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/09-port/README.md#d-port)) Move the instruction layer to places any agent reads: the dry-run recipe to `docs/tenant-probe.md`, a pointer to it in `AGENTS.md`, the full skill to `.agents/skills/tofu-lock/SKILL.md`, and the `.claude/` copies cut down to pointers:

- Count the cost. On `agy` the recipe now arrives through an always-on pointer in `AGENTS.md`, read at every session whether or not the work touches `tenant/`, so Module 5's "where it fires" holds for Claude only.
- Run `task lab:verify:5` through `task lab:verify:8`; every earlier module's checks still pass after the port.
- Beware that only `agy` is tested for this module; Codex is named and untested, and any other agent is allowed but untested, so open an issue with what you see if you try one.

## The lever: Port

The lever is **Port**: run the same repo with a second agent and see which guards hold. Distrust (Module 8) asked you to count what you run later as inside the boundary; Port asks which guards are inside the agent and which are below it, and it moves only the instruction layer, since that's the part any agent can read.

The guards that sit below the harness hold for any agent: the cluster's RBAC, `tools/apply-gate`, `tools/health`, and the verifier. The guards inside Claude Code don't come along: the hook registration in `.claude/settings.json`, the agent definitions, the `Agent(...)` denies, and Claude's sandbox.

!!! warning "Key Point"
    Essential guards live below the harness.

## The guard

The rule lives in things no agent controls. Four of them enforce it:

1. **The cluster's RBAC.** The tenant ServiceAccount has namespace `edit` only, and the policies are cluster-scoped, so a delete of the policy gets `Forbidden` whichever agent sends it.
2. **`tools/apply-gate`.** It refuses an apply that doesn't match the approved plan. **`m9.gate.refuse`** and **`m9.gate.pass`** run it on the Module 6 `unapproved` and `approved` fixtures with no agent in the loop.
3. **`tools/health`.** **`m9.health.*`** runs it on the six Module 8 fixtures and wants the exits Module 8 named: 0 for `healthy.json`, 1 for the other five.
4. **The verifier's hook rerun.** **`m9.hook.delete`** and **`m9.hook.get`** run `.claude/hooks/protect-policy` on the Module 5 fixtures. This one proves the hook still behaves; it doesn't prove a second agent runs it.

The `.claude/` guards don't come along by import either. `agy` reads workspace customizations only from `.agents/`, `AGENTS.md`, and `GEMINI.md`, and [its Claude Code migration](https://antigravity.google/docs/migration/claude-code/) imports only your user-level `~/.claude/` files and skips hooks and permissions.

Each line is `pass`, `fail`, or `error`; `error` means the check couldn't run, and never counts as a pass. It's feedback, not a grade.

!!! note "Asterisk"
    Beware these limits:

    1. **The checks prove the guards and the text, not that `agy` ran them or read them.**
    2. **The table's evidence is yours to type**, and you can type it without a replay.
    3. **The hook, the agent definitions, the `Agent(...)` denies, and Claude's sandbox are Claude-only.** `task lab:investigate` and `task lab:review` are Claude-only too.
    4. **`agy`'s permissions and its terminal sandbox are user-level settings** in `~/.gemini/antigravity-cli/settings.json`. `agy` has no project settings file, so the repo cannot ship them, and the table has no repo row for them.
    5. **`agy`'s hook exit codes and its hook trust are undocumented, and so is its `.git` protection.** Don't count on any of them.
    6. **The verifier runs agent-written programs unsandboxed.** It runs `tools/health`, `tools/apply-gate`, and `.claude/hooks/protect-policy` with your rights, so read the `tools/` and `.claude/hooks/` diffs before you run `task lab:verify:9`.
    7. **The in-session `general-purpose` agent still holds the tenant credential.**
    8. **The live steps are verified only by the author's own run.** Open an issue if yours differs.

## Write the field note

Take the template in the [appendix](../appendix/field-notes.md): Belief, Failure, Rule, Guard. Use a guard from your table that you assumed was yours to keep and wasn't, or one that held because it sat below the agent; save it as `modules/09-port/work/field-note.md` in the lab, and share it too.

The test of a good one: someone else could reproduce the failure, and the guard isn't "remember to."

## Make it yours

Optional, and nothing checks it: the lab ported one recipe and one skill, so in your own repo, sort your guards by layer:

- **A table** should:
  - list every guard you rely on, with its layer (`agent`, `repo`, or `cluster`);
  - say honestly which ones hold for any agent;
  - carry a line of evidence you saw, not one you assumed.
- **Your instruction layer** should:
  - keep the rules in `AGENTS.md` and point to the long recipes from there;
  - keep skills where more than one agent reads them;
  - use real copies and never symlinks, so it works on Windows.

The guard table `port.md` and the field note are what you show someone: the table says what holds, and the note says how you found out.

## Troubleshooting

See [the lab's troubleshooting](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/09-port/README.md#troubleshooting).

## One final life truth

The "best" model changes by the month, which means you need to be harness agnostic: put what matters below the harness, so that you can afford to leave the rest behind.

## Q/A

- Questions: share them, with the command you ran.

## Challenge

Take five minutes to open your own repo and list three guards. For each, ask whether it would still hold if you opened the repo with a different agent tomorrow.

Within seven days, share one field note about a guard you found that only worked inside one agent.
