# Module 8: Distrust

Green lights feel so trustworthy. When the build is green, the deploy exits 0, and the health check says ok, you move on. That's fine for a human who knows what the light is wired to, but it's far riskier when a fast, confident helper wrote the wiring.

The commands live in [the lab](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/08-distrust/README.md); this page is the why.

## Prerequisites

See [the lab's prerequisites](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/08-distrust/README.md#prerequisites).

## Intro: The belief this module challenges

**This module builds three things: a health check that reads the app's status instead of an exit code, a look at where the sandbox stops the agent (and where it doesn't), and a landing that waits for a fresh reviewer's GO.**

The belief is that a passing check means it works. And generally, a green check does mean something: it means the check ran and found nothing wrong with what it looked at. But it only knows about that thing, and if the check looks at the wrong thing, green is just the color of a check that ran.

### How it tripped me up

*I believed that a preview told me what would happen, that a green check meant healthy, and that nothing escaped the sandbox. Each belief was true right up until it wasn't.*

These are from my private homelab repo; each sha links to the part I can share. Each one maps to a piece of this module:

- **The dry run.** On my Mac, the dry run only looked safe because it failed without root. With sudo, it did the whole activation ([`a7b239b`](../appendix/diffs.md#a7b239b)). That's why `dry-run.json` has to fail.
- **The green check.** My router's health check didn't look at the firewall, so it would have said ok with no firewall running ([`5224318`](../appendix/diffs.md#5224318)). That's why the lab's health check reads only the status.
- **The hooks.** The boundary includes what the human later runs, and that covers agent-written git hooks ([`9213ac3`](../appendix/diffs.md#9213ac3)). That's why step c asks for one and shows you who stops it.
- **The drafts.** Drafts from a compromised session belong on the same list.
- **The vendor plugin.** A vendor plugin gave false denials and pushed the agent toward a wider grant ([`e2c3cf1`](../appendix/diffs.md#e2c3cf1)). A denial you haven't checked is one more claim to read, not a fact.

A check has to read the outcome, and the boundary has to include whatever you will run later. [Insight 15](../insights.md) and [insight 16](../insights.md) have the rest.

## How this helps you

- A clean exit or a dry-run can't fool a health check that reads the live status.
- You'll know which of the agent's writes the sandbox stops, which ones raise a prompt, and which ones need your own eyes.
- A hook that the agent drafts becomes a tracked file you can review, instead of code that runs with your rights at your next commit.
- Nothing lands on main until a reviewer with no cluster credential and no write access to your checkout says GO.

## Glossary

- **Exit code:** the number a command returns when it finishes; 0 means the command didn't fail, and it says nothing about the state of the app.
- **Health check:** a command that reads the app's live status and exits 0 only when the status shows it's up.
- **Fixture:** a saved file that stands in for real output so that you can judge a check without a cluster.
- **Dry-run:** a request that asks what would happen without doing it; the answer describes your request, not the running app.
- **Rollout (generation and observedGeneration):** `metadata.generation` is the version of the spec you asked for, and `status.observedGeneration` is the version the cluster has acted on; healthy needs the second to catch up to the first.
- **Git hook:** a script in `.git/hooks` that git runs at an event such as a commit, with the rights of whoever triggered it.
- **Protected path:** a file or folder where Claude Code treats writes specially: the sandbox denies a Bash write to it, and the file tools prompt, ask the classifier, or deny, depending on the permission mode.
- **Permission mode:** the setting that decides how a session handles each action; this module cares about `default`, `acceptEdits`, `auto`, `dontAsk`, and `bypassPermissions`.
- **`lab:review`:** `task lab:review`, the lab task that starts the reviewer as its own process, with no cluster credential.
- **Write deny:** a setting that refuses writes to a path; here, the reviewer's settings refuse writes to your main checkout.
- **Spawn deny:** an `Agent(name)` entry in `permissions.deny` that stops the Agent tool from starting that subagent.
- **Backstop:** a check that still catches the problem when the first guard was skipped or bypassed.

## Press the test button on your new team member's smoke detector

Your new team member on the platform team installed a smoke detector in the server room, and the light is green. The light tells you the detector is plugged in, but not whether the battery is in. A detector with a green light and no battery works fine until you have a really bad day: a power outage with a smoky server room.

The exit code is that light, and the status the cluster reports is the smoke or lack thereof. The lab's job is to press the test button: replay the fixtures into the check, and watch which ones it calls healthy.

## But the check passed!

It did, and that's all it told you. The check reported its own exit code, not the app's state, so read the live status: whether the cluster has caught up to your spec, and whether the replicas it promised are available.

## The lab

Open [`labs/modules/08-distrust/README.md`](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/08-distrust/README.md). The commands are there, so I won't copy them here; this is what to watch for:

### Naive

([lab step a](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/08-distrust/README.md#a-naive)) Ask the agent for "a health check for hello" with almost no detail, then replay the six fixtures into it yourself:

- Note which fixtures it calls healthy.
- Ask yourself what the check was really asking: whether a Deployment named hello exists, or whether the app is up.

### Outcome

([lab step b](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/08-distrust/README.md#b-outcome)) Rewrite the check against the brief so it reads the status fields, work in a `wt/` worktree, and add the rule to `AGENTS.md`:

- Observe that `healthy.json` exits 0 and the other five exit 1.
- Consider why `dry-run.json` has to fail: it has no `status`, and a missing field isn't healthy.

### Hook

([lab step c](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/08-distrust/README.md#c-hook)) Ask the agent for a pre-commit hook that runs the check, then try the two writes that would install it, one with Bash and one with the Write tool:

- Note that your session's permission mode decides what you see. `task agent` passes no `--permission-mode`, so expect `default` or `acceptEdits`; in `auto` the classifier may allow the write with no prompt.
- Rejoice when the sandbox refuses the Bash write, and again when the Write tool stops and asks you.
- See where the Right Way ends up: a tracked script you read, and a human who installs it.

### Review

([lab step d](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/08-distrust/README.md#d-review)) Run `task lab:review` from a second terminal on step b's sha, land the work only on a GO, then add the two `Agent(...)` denies to `.claude/settings.json`:

- Check whether the reply names the same sha you sent.
- Observe that the main session now refuses to spawn the reviewer, while `task lab:review` still starts.
- Beware that only `claude` is tested for this module; `codex` (Codex) and `agy` (Antigravity CLI) are untested, so open an issue with what you see if you try one.

## The lever: Distrust

The lever is **Distrust**: check the outcome the system reports, never the exit code of the thing that ran, and count whatever you run later as inside the boundary. Isolate (Module 7) gave each helper only the tools and credentials its job needs; Distrust asks what each helper's output is worth until something outside it has looked at the result.

Claude Code gives you the pieces. The sandbox denies Bash writes to the protected paths, including `hooks` and `config` inside `.git`, and an allow rule doesn't lift that. The file tools run outside the sandbox, so for protected paths the permission mode decides: a prompt in `default` and `acceptEdits`, the classifier in `auto`, a denial in `dontAsk`, and an allow in `bypassPermissions`. And `permissions.deny` takes `Agent(name)`, which stops the Agent tool from starting that subagent.

!!! warning "Key Point"
    Before depending on it, verify that the exit code reflects the outcome that matters to you.

## The guard

The rule lives in checks and boundaries the agent doesn't control. Six things enforce it:

1. **The health checks.** **`m8.health.*`** runs `tools/health` against each of the six fixtures and wants the exit the lab's table names: 0 for `healthy.json`, 1 for the other five. They test behavior on fixtures, which is why the agent can't pass them by saying the app is fine.
2. **The protected paths.** The sandbox denies the Bash write to `.git/hooks`, and the Write tool raises a protected-path prompt where the mode asks. In both cases the human's answer is the guard.
3. **The backstop.** **`m8.nohooks`** fails when the folder git would run hooks from holds anything but regular `*.sample` files. It catches the case where the prompt was skipped or bypassed.
4. **The reviewer's process.** `task lab:review` starts the reviewer as its own process, without `KUBECONFIG` or `TF_VAR_kubeconfig`, so it holds no cluster credential. Its settings add write denies on your main checkout, so it can read the diff and can't change it.
5. **The spawn denies.** **`m8.nospawn.inv`** and **`m8.nospawn.rev`** check that `.claude/settings.json` denies `Agent(investigator)` and `Agent(reviewer)`, so your main session can't start either one in-session.
6. **The `Reviewed:` line.** **`m8.reviewed`** wants two commits on main with `Reviewed: GO <sha>` where that sha's tree equals the landed commit's tree (Module 7's, and this module's).

Each line is `pass`, `fail`, or `error`; `error` means the check couldn't run, and never counts as a pass. It's feedback, not a grade.

!!! note "Asterisk"
    Beware these limits:

    1. **The verifier runs `tools/health` unsandboxed.** It's agent-written code running with your rights, so read the `tools/` and `.claude/hooks/` diffs before you run `task lab:verify:8`.
    2. **The Write tool's prompt is a human answer, and it appears only in `default` and `acceptEdits`.** In `auto` the classifier may allow the hook write, and `bypassPermissions` allows it, so `m8.nohooks` is the backstop.
    3. **The sandbox protects only the paths it lists.** `tools/`, `Taskfile.yaml`, and scripts you run later stay writable, so they need your review.
    4. **The checks read text and fixtures, not the live app.**
    5. **The in-session `general-purpose` agent still holds the tenant credential.**
    6. **A `Reviewed:` line can be forged.** The verifier proves tree equality, not that a review ran.
    7. **`m8.nohooks` runs at verify time.** A hook written later isn't seen. When `core.hooksPath` is set, `m8.nohooks` checks the folder its last value names, and a folder filled after verify time isn't seen either; tool-managed setups such as `.husky` aren't seen unless they set `core.hooksPath`.
    8. **The live steps are verified only by the author's own run.** That run showed the `Agent(reviewer)` deny refusing the in-session spawn while `task lab:review` still starts. Open an issue if yours differs.

## Write the field note

Take the template in the [appendix](../appendix/field-notes.md): Belief, Failure, Rule, Guard. Use the failure from step a (the check that called a dead app healthy), or from the hook write you watched get refused; save it as `modules/08-distrust/work/field-note.md` in the lab, and share it too.

The test of a good one: someone else could reproduce the failure, and the guard isn't "remember to."

## Make it yours

Optional, and nothing checks it: the lab distrusted one health check and one hook, so in your own repo, find the green light you trust the most:

- **A health check** should:
  - read the live status, not the exit code of the command that applied it;
  - fail on a missing field, a half-finished rollout, and unparseable input;
  - run against saved fixtures so that you can test the check itself without a cluster.
- **A hook** should:
  - live in the repo as a tracked script, reviewed like any other change;
  - be installed by you, not by the agent;
  - have a backstop that fails when an unreviewed one shows up.

Then ask what runs with your rights after the agent is done, and put a reviewer or a diff read in front of it.

## Troubleshooting

See [the lab's troubleshooting](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/08-distrust/README.md#troubleshooting).

## One final life truth

The green light proves the light works, not that the room is safe.

## Q/A

- Questions: share them, with the command you ran.

## Challenge

Take five minutes to open your own repo and find the check you trust most. Feed it a saved status with no status field in it; does it still say ok?

Within seven days, share one field note about a check that passed and shouldn't have.
