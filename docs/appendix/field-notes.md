# Field notes

Short, honest notes of the form Belief, Failure, Rule, Guard; yours are for sharing, and this page holds one of mine and a template.

## Defer controls until a concrete need

- **Belief.** Build the audit trail first. Then you will know what to control.
- **Failure.** In my homelab, an approval audit collected about 650 orphaned approvals with no outcome attached. Nobody could say which mattered, so it was noise.
- **Rule.** Add a control when a concrete failure asks for it, and park the rest with a revival trigger written down.
- **Guard.** The parked control names its trigger in the repo, so the decision to revive it is a diff, not a vibe.

!!! warning "Asterisk"
    This is a judgment call, not a law; if a control is cheap and the failure is irreversible, build it early.

## Template

Copy this into a `field-note.md` file, then share it.

```markdown
## <one-line title>

- **Belief.** What I assumed (the chatbot-era habit).
- **Failure.** What actually happened. Command, output, commit sha if there is one.
- **Rule.** One sentence I now follow.
- **Guard.** What enforces the rule outside the agent: hook, check, CI job, sandbox setting.
```

A good note has a failure you can reproduce and a guard that isn't "remember to <do the thing>."
