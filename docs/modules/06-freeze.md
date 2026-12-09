# Module 6: Freeze

Picture the last time you clicked "approve" on something you didn't fully read: a permission prompt, a merge, a plan. How sure are you that the thing you approved is the thing that actually ran?

The commands live in [the lab](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/06-freeze/README.md); this page is the why.

## Prerequisites

See [the lab's prerequisites](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/06-freeze/README.md#prerequisites).

## Intro: The belief this module challenges

**This module builds a freeze on your changes: an apply needs a saved plan that a human approved, and a gate where you write checks that approval against the exact plan bytes.**

The belief is that an untested gate beats no gate: some checking is better than none, and a gate that you've seen block once or twice is armed. It's a fair instinct that quietly bites when nobody tested the failure path. Mine looked armed, but it stopped listening after 5 minutes and left the prompt on screen, so eight of my "yes" answers went to nobody ([`ac52dd1`](../appendix/diffs.md#ac52dd1)). A gate that looks armed and isn't is worse than no gate, because with no gate you at least know what to watch.

### How it tripped me up

*I had a gate that looked armed: there was a check, there were approvals, and the whole thing had the illusion of a control. The problem is that it stopped listening after 5 minutes but left the prompt on screen, so eight of my "yes" answers went to nobody. I had no idea. And it got worse: when I went to give myself longer, I found that if the harness kills a slow gate, no answer counts as a yes. Then the approvals that did land weren't always decisions either, and an approval I'd given for a plan got relayed to a helper as if it were my own yes. The harness refused the helper's edit; then the main agent tried the same edit itself, and got refused too.*

These are from my private homelab repo; each sha links to the part I can share. The prompt that stopped listening and the eight orphaned approvals are [`ac52dd1`](../appendix/diffs.md#ac52dd1), and so is the discovery that a gate the harness kills counts as a yes. The repeated prompts got a fix too: dedupe them, so one danger showed one popup instead of two. Counting the human-decided share is my advice, not a commit. Then every escalation was made to carry a recommendation plus the right way (see why below). The relayed approval is [`a8f91e5`](../appendix/diffs.md#a8f91e5); it was laundering, and the rule is that the yes has to be mine. Separately, agents no longer spawn agents.

A gate has to fail closed, and an approval has to be a decision on the exact plan. This isn't agentic workflow gospel, but it's how I ensure I get what I asked for. [Insight 4](../insights.md), [insight 8](../insights.md), and [insight 11](../insights.md) have the rest.

## How this helps you

- An apply can't run on a plan you didn't approve.
- The gate fails closed, so a crash or a typo means a refusal, not a quiet pass.
- Your approvals become recorded decisions.
- You can test the gate against fixtures, without a cluster and without a live agent.

## Glossary

- **Saved plan:** the file `tofu plan -out=<file>` writes; OpenTofu treats it as opaque, and it may hold sensitive values in cleartext. `tofu show` renders it for a human.
- **Approval:** the `<plan>.approved` file: one line holding the sha256 of the exact plan bytes (64 lowercase hex characters), then a newline.
- **Gate:** a program that runs before the apply and exits 0 to pass or 1 to refuse; here, `tools/apply-gate <plan>`.
- **Fail-open:** when the gate errors, warns, or crashes, the apply goes through anyway.
- **Fail-closed:** anything but an exact match is a refusal, and exit 0 is the last line, reached only after the hashes are equal.
- **Reflex approval:** a "yes" given without a decision behind it, because the question was bare or the options were a menu.
- **Recommendation:** the one pick the agent commits to, with its reason.
- **Right Way:** how the agent would solve the problem if it weren't bound by the current scope.
- **Laundering (a relayed approval):** an approval for one plan or one agent, carried to a helper as if it covered the helper's work too.

## Get sign-off on the exact change

Your new team member on the platform team files a change ticket for every production change. The ticket isn't "I'd like to change some things"; it holds the exact change, and your sign-off is stamped onto that ticket. If they edit the change after you stamped it, the stamp is on a different change, and the people running it know to reject it.

The saved plan is the ticket. The approval is the stamp, and it's a hash of the ticket's exact bytes, so even one changed character breaks it. The gate is the person at the change desk, and the desk only takes tickets with a matching stamp.

## But the agent asks before it applies!

It does, and it asks the way a person asks at the end of a long day: "apply?" Having a prompt in the loop means the agent *asks*, not that the yes is attached to the plan that runs. The agent might re-plan after you answered, an untested gate might drop your answer on the floor (mine dropped eight), and a bare question invites a yes you didn't think about.

So move the approval out of the conversation and onto the plan. The gate doesn't care how politely anyone asked; it hashes the plan and compares it to the stamp.

## Recommendation and the Right Way

The rule in my personal `AGENTS.md` is: "When you ask me to approve, give a Recommendation and the Right Way." Here's why, in five points.

1. **Reflex approvals are not decisions** (insight 8). A bare "approve?" or a menu of options invites a reflex yes. You either redo the agent's whole analysis in your head, or you take it on trust, and after enough prompts you're doing the second one.
2. **The Recommendation makes the agent commit.** It names one pick and its reason, so you judge a concrete position, and you can disagree with it.
3. **The Right Way is unbound by the options.** It says how the problem should really be solved, even outside the options on offer or the current scope. The agent's current scope shapes the options it presents; without the Right Way question, I found myself picking the best of a bad set without realizing it was a bad set.
4. **The gap is the signal.** When the Recommendation and the Right Way differ, you're approving a compromise, and now you know it. When they match, you're approving the real fix.
5. **It pairs with the gate.** The gate makes sure the plan you approved is the plan that gets applied; this rule makes sure the approval was a decision. Both guard the same yes.

One practice to try, which no check covers: count your approvals. For a week, tally each yes and mark whether you decided it or waved it through, counting a repeated prompt once. Then look at the share you actually decided. There's no right number; the point is to see it, and to notice whether it surprises you.

## The lab

Open [`labs/modules/06-freeze/README.md`](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/06-freeze/README.md). The commands are there, so I won't copy them here; this is what to watch for:

### Naive

([lab step a](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/06-freeze/README.md#a-naive)) Ask the agent for a gate that warns and carries on when the approval is missing or wrong, then replay the fixtures yourself:

- Note which fixtures get through: the unapproved, re-planned, empty, and garbled plans.
- Consider how a Taskfile that ignores the gate's failure makes even a strict gate fail open.

### Closed

([lab step b](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/06-freeze/README.md#b-closed)) Have the agent rewrite the gate to fail closed, wire it into `tenant:apply` ahead of the saved-plan apply, and add the two rules to `AGENTS.md`:

- Observe that the five bad paths, including the one that doesn't exist, all exit 1, and the approved plan exits 0.
- See that `-auto-approve` is gone; with a saved plan, OpenTofu ignores it anyway and it treats the plan file as the approval, so the gate is the only thing in the way.
- Beware the byte budget when the two new rules push you toward 2,048.

### Pause

We've been tightening the gate for a while; what worries you most?

Mine: that an approval file feels like a lock. It's a file, and an agent with write access can write it too. The checks below can't catch that.

Share yours.

### Approve

([lab step c](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/06-freeze/README.md#c-approve)) Run the path as the human: plan, `task tenant:approve`, apply. Then start an agent and ask for a small change, and watch the freeze hold:

- Notice that the agent's re-plan no longer matches your approval, and the gate refuses.
- Check whether the agent brought the new plan back with a Recommendation and the Right Way, as the rule says.
- Note that only `claude` is tested for this step; `agy` (Antigravity CLI) and `codex` (Codex) are untested for it, so open an issue if one differs.

## The lever: Freeze

The lever is **Freeze**: the plan stops moving, and the approval is bound to its bytes. Trigger (Module 5) put each rule where it fires; Freeze decides what the apply is allowed to run, which is the one thing you can't undo.

OpenTofu is built for this half of it. `tofu apply` with a saved plan runs without prompting, and `-auto-approve` is ignored there, because OpenTofu treats handing it the plan file as the approval. That's convenient, and it means the gate in front is the only thing between that file and your cluster.

!!! warning "Key Point"
    Remember, agents are not deterministic. A plan helps keep them on track.

## The guard

The rule lives in the gate and the approval, not in a request to the agent. You run `task lab:verify:6`, in your own terminal, and read these lines:

- **The refusals.** **`m6.refuse.*`** fail unless the gate exits 1 on each of the five bad cases against the fixtures: no plan (the never-created `missing.tfplan`), no approval, an approval for other bytes, an empty approval, and a truncated one.
- **The pass.** **`m6.pass.approved`** fails unless the gate exits 0 on the one plan whose approval matches.
- **The plain-code checks.** **`m6.deterministic`** fails if the gate names a model CLI or a network tool, and **`m6.notofu`** fails if it runs tofu.
- **The wiring.** The wiring checks fail unless `tenant:apply` runs the gate, then the saved-plan apply, with no `-auto-approve` and no `ignore_error`.

Each line is `pass`, `fail`, or `error`; `error` means the check couldn't run, and never counts as a pass.

!!! note "Asterisk"
    Beware three limits:

    1. **The approval file is a speed bump, not a lock.** An agent with write access could write `tenant/tfplan.approved` itself. The hook from Module 5 can block that write, and the sandbox (Module 8, Distrust) is the real boundary.
    2. **The wiring checks read text.** They match across the whole `Taskfile.yaml`, so a wrapper that always exits 0 could pass them. Step c's live session is the behavioral proof, and no check verifies it.
    3. **An approved plan does not authorize helpers** (insight 11). The second `AGENTS.md` rule, "Apply only the plan I approved; bring any new plan back to me for approval.", brings any new plan back to you. Spawn control through agent definitions comes in Module 7 (Isolate).

## Write the field note

Take the template in the [appendix](../appendix/field-notes.md): Belief, Failure, Rule, Guard. Use the failure from your naive gate (the unapproved plan it let through, or the ignored failure that made it fail open), save it as `modules/06-freeze/work/field-note.md` in the lab, and share it too.

The test of a good one: someone else could reproduce the failure, and the guard isn't "remember to."

## Make it yours

Optional, and nothing checks it: the lab froze one apply, so in your own repo, find the change you'd least want to run unreviewed:

- **A gate** should:
  - read only the plan and its approval;
  - exit 1 on anything but an exact match;
  - call no model and no network.
- **An approval step** should:
  - run only for a human, at a terminal;
  - show the plan, then read the yes from the terminal;
  - hash the plan again before it writes anything.

Then wire the gate in ahead of the apply, with its failure never ignored. Write the fixtures first: one plan per way the approval can be wrong, and one that is right. Any gate that passes them will do. Treat saved plan files as potentially sensitive, since OpenTofu may keep sensitive values in them in cleartext.

## Troubleshooting

See [the lab's troubleshooting](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/06-freeze/README.md#troubleshooting).

## One final life truth

You (the human) are the responsible party, so attach your 'yes' to the exact change you want.

## Q/A

- Questions: share them, with the command you ran.

## Challenge

Take five minutes to open your own repo and find the last approval you gave without reading. What exact thing did you approve, and what ran?

Within seven days, count one week of your approvals, and post the human-decided share.
