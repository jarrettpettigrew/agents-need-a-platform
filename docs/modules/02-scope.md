# Module 2: Scope

You've probably been approving prompts for years without asking what each one protected. Every "allow this edit?" felt like protection, but the one thing you can't undo is a tangled change, and no prompt ever asked about that.

The commands live in [the lab](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/02-scope/README.md); this page is the why.

## Prerequisites

See [the lab's prerequisites](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/02-scope/README.md#prerequisites).

## Intro: The belief this module challenges

**This module builds a habit of giving each effort its own worktree, so you approve the landing as an atomic whole, not a bunch of individual changes.**

The belief is that more approval prompts mean more safety: approve every edit, every command, and every step, and if something goes wrong, you saw it happen. It feels like diligence, but spending attention on individual changes is like mowing a lawn with a pair of scissors. Yeah, you *can* do it, and the first few blades of grass you snip will be perfect, but I'd bet a large sum that each following blade of grass will get less and less attention. Similarly, the first individual change will feel your full scrutiny, but the 60th likely won't.

### How it tripped me up

*I had a rule that every state-changing step needed a fresh plan approval. A background agent could only show a plan by stopping with `BLOCKED` and waiting to be resumed, so an edit inside a throwaway worktree (one I could delete with a single command) cost a full planning round trip. But it got worse: each phase of one job wanted its own re-plan. That night, I approved a lot of things, read less of each subsequent plan, and clicked approve faster. I wasted the agent's time while it waited on me, and I wasted my attention on steps that were already reversible.*

The first fix was one approved plan per effort, covering its phases and the deploys it names. The second was [`9148c0a`](../appendix/diffs.md#9148c0a): writes inside a worktree skip the plan round trip and become WIP commits, and a fresh reviewer checks them against the brief when they land. These are from my private homelab repo; each sha links to the part I can share[^video] (my attention, it turns out, is the one resource I can't `git revert`). Neither fix lifted the wait on everything: other state-changing writes, edits, deploys, and SSH commands still wait on a plan, and a deploy the approved plan does not name still needs a new plan. Now, I check the diff that lands, not each incremental step change on the way.

[^video]: If there's enough interest, I'm happy to record a quick video walkthrough of these in my homelab's nix config.

## How this helps you

- Reviews get real: one diff = one intent.
- Reverting gets cheap: you drop one branch, and the other effort is untouched.
- The agent works faster inside its own checkout, with no prompt per edit.
- You know exactly what the agent can and can't touch.

## Glossary

- **Effort:** one intent/change you can explain in a sentence.
- **Worktree:** a second checkout of the same repo, on its own branch, in its own directory.
- **Squash:** `git merge --squash` folds a branch into one commit on `main`.
- **Blast radius:** what the agent can write. Here, we limit it to the worktree.

## Give each team member their own bench

The agent is a fast new team member on the platform team, sharing the load with you. If we were working in a widget factory, each team member would have their own bench, and their work would stay there. Nobody watches every move at the bench; you inspect what leaves it as one finished part. Anything that touches production goes out through you, from the main floor.

That's the job: build a bench per effort, and a door you stand at.

## But reviewing diffs is slower than approving steps!

Sure, if you read the steps. Did you?

Step approvals are many small yeses, each with no context, so by the 60th you're approving a rhythm. A diff is one yes with all the context: what changed, in which files. With one effort per worktree, the diff is short, and a short diff is fast to review and easy to reason about.

The speed you give up per review, you get back per revert; dropping one branch is one command, no cherry-picking needed.

## The lab

Open [`labs/modules/02-scope/README.md`](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/02-scope/README.md). The commands are there, so I won't copy them here; this is what to watch for:

### Naive

([lab step a](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/02-scope/README.md#a-naive)) One agent, one checkout, both requests:

- Notice that `tangle.txt` lists two files, and one working tree holds both.
- Bemoan that you can't revert the probe without also losing the Service.

### Two worktrees, two agents

([lab step b](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/02-scope/README.md#b-two-worktrees-two-agents)) Same requests, split by intent:

- Note that each agent starts inside its worktree; that placement is the whole control.
- Watch that edits can run without a prompt each time, because the sandbox can only write where the agent started.
- Notice that `task tenant:plan` works from a worktree, and the apply doesn't.

### Land

([lab step c](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/02-scope/README.md#c-land)) You read the diff, squash it in, and remove the bench (Module 7 is where a fresh reviewer agent per effort joins in).

- `git branch -d` refuses after a squash. That's expected; read the diff, then use `-D`.

### Apply to the cluster, from main

([lab step d](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/02-scope/README.md#d-apply-to-the-cluster-from-main)) The one step the worktree agent doesn't get to take.

### Pause

I've thrown a lot at you; what worries you most?

Mine: that I'll skim the diff because the agent was quiet and the worktree felt safe. A calm session is not a reviewed one, and the checks below can't catch that. I don't have a fix for it yet (check back in Module 7).

Share yours.

## The lever: Scope

The lever is **Scope**: one worktree per effort, with the agent started inside it. The worktree is the agent's blast radius, the branch is the unit you revert, and the squash commit is the unit you review and land.

!!! warning "Key Point"
    **Scope each effort to its own worktree, and approve the landing, not the keystrokes.**

## The guard

The rule lives in `AGENTS.md`, but a rule in a prompt is a request, so three things sit outside the agent:

- **The sandbox write scope.** `claude`'s settings, from `task lab:sandbox`, let the agent write inside the clone it started in, and only there. If it starts in a worktree, its writes stop at the worktree.
- **The `git` checks.** You run `task lab:verify:2`, in your own terminal, and read three lines:
  - **`m2.probe-landed` and `m2.service-landed`** fail unless each change reached `main` as one single-parent commit that touches only its own file.
  - **`m2.branches`** fails while a `wt/` branch is left.
  - **`m2.worktrees`** fails while the main checkout isn't the only worktree.
- **The Taskfile.** `tenant:apply` refuses outside main.

Each line is `pass`, `fail`, or `error`. `error` means the check couldn't run, and never counts as a pass.

!!! note "Asterisk"
    Beware two limits:

    1. **The verifier can't prove `--squash`.** It checks one parent and one file, and a fast-forward of single-file commits passes too. So `m2.*-landed` shows a commit landed. The habit is yours to build.
    2. **"Apply only from main" is a precondition, not a boundary.** The Taskfile refuses, but the agent in the worktree still holds the tenant kubeconfig, so it could run `tofu` directly. Module 6 or 8 tightens that; until then, treat the refusal as a sign on your bench and not a wall.

## Write the field note

Take the template in the [appendix](../appendix/field-notes.md): Belief, Failure, Rule, Guard. Use your own tangle, save it as `field-note.md` in the lab, and share it too.

The test of a good one: someone else could reproduce the failure, and the guard isn't "remember to."

## Make it yours

Optional, and nothing checks it: the lab typed the worktree commands by hand, so in your own repo, give them names by adding two tasks:

- **`task wt:new NAME=<n>`** should:
  - refuse if you're not on main, or if `NAME` is empty;
  - create `.worktrees/<n>` on `wt/<n>`;
  - copy your agent's local settings into it, so the sandbox follows;
  - print the path, and nothing else.
- **`task wt:land NAME=<n>`** should:
  - print `git diff main...wt/<n>` and stop for a human yes;
  - squash-merge, and leave the commit message to you;
  - remove the worktree and delete the branch with `-D`.

The `wt:land` pause is the point; the task never decides for you. Add `.worktrees/` to `.gitignore`, so the benches don't show up in `git status`.

## Troubleshooting

See [the lab's troubleshooting](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/02-scope/README.md#troubleshooting).

## One final life truth

You cannot give consistent attention to thousands of keystrokes, but you can review a diff.

## Q/A

- Questions: share them, with the command you ran.

## Challenge

Take five minutes to open your own repo and find your last tangled commit. Where would the seam between its two intents have been?

Within seven days, split one real change that way, and share the field note.
