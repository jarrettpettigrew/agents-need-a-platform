# Insights

Seventeen findings, each shaped as a chatbot-era belief against what turned out to be true. They come from a private homelab repo where agents run daily under a sandbox. Each sha links to the part I can share, and work incidents are told generically.

Format: **Belief.** The habit. **Finding.** What happened instead. Module tag in brackets.

## 1. More context is better. [Module 3]

- **Belief.** Add every lesson to the always-on file.
- **Finding.** Always-on text must earn its place: the canon file grew from 3.6 KB to 80 KB and was cut back, since most bullets restated a doc that already existed; the first cut ([`52d104d`](appendix/diffs.md#52d104d)) took it to 31.6 KB, and a month of smaller ones to 5.6 KB.

## 2. A rule in the prompt is a rule. [Module 5]

- **Belief.** Write it in the always-on file and it holds.
- **Finding.** Place each rule where it fires: always-on, then a path rule, then a hook. A warning at the point of use replaced a git-add mandate. [`6328225`](appendix/diffs.md#6328225) moved a plan reminder into a hook. The mechanism is tool-specific; the ladder is not.

## 3. If the prompt specifies a format, the agent follows it. [Module 4]

- **Belief.** Ask for a format and you get it.
- **Finding.** Formats drift, so a checker enforces them: word caps drifted ([`7add4c5`](appendix/diffs.md#7add4c5)), and writers reported lint results before the lint had finished ([`a4b2620`](appendix/diffs.md#a4b2620)), so reports now carry receipts.

## 4. An untested gate beats no gate. [Module 6]

- **Belief.** Some checking is better than none.
- **Finding.** A gate that looks armed and isn't is worse than having none: mine stopped listening after 5 minutes but left the prompt on screen, so eight "yes" answers went to nobody, and a gate the harness kills counts as a yes ([`ac52dd1`](appendix/diffs.md#ac52dd1)).

## 5. No alert means nothing happened. [Module 5]

- **Belief.** If the gate stayed quiet, the command was fine.
- **Finding.** A gate sees argv, not what spawns: a backtick in a commit message fired a real deploy to my router, past the gate ([`4d5d05d`](appendix/diffs.md#4d5d05d)).

## 6. Harden against a malicious AI. [Module 5]

- **Belief.** Assume an adversary.
- **Finding.** Design for honest mistakes, and match argv, not substrings; a substring rule gated a harmless search that merely mentioned a destructive command.

## 7. Build the audit trail first. [Appendix]

- **Belief.** Log everything before you decide what matters.
- **Finding.** An audit without outcomes is noise, so defer controls until a concrete need: about 650 orphaned approvals were parked with a revival trigger. See [field notes](appendix/field-notes.md).

## 8. Approvals are a safety net. [Module 6]

- **Belief.** Every approval is a decision.
- **Finding.** Reflex approvals are not decisions. Count the human-decided share, dedupe repeated prompts, and make escalations carry a recommendation plus the right way.

## 9. Saying "read-only" makes an agent read-only. [Module 7]

- **Belief.** Tell the agent not to write.
- **Finding.** Least privilege belongs in the agent definition, because the built-in agents have an unrestricted shell ([`794bba5`](appendix/diffs.md#794bba5)). Fewer roles are better: a deployer agent was deleted after stale docs stalled it.

## 10. The agent's instructions are stable. [Module 3]

- **Belief.** What worked last month still works.
- **Finding.** The vendor harness changes underneath, so quote the real text, not a paraphrase: one paraphrase dropped an exception clause and delegation stopped ([`0ef52cf`](appendix/diffs.md#0ef52cf)), and a feature was removed outright.

## 11. An approved plan authorizes the helpers. [Module 6]

- **Belief.** The plan covers whoever carries it out.
- **Finding.** A relayed approval is laundering ([`a8f91e5`](appendix/diffs.md#a8f91e5)). Separately, agents no longer spawn agents.

## 12. The lead reviews the diff. [Module 7]

- **Belief.** The author is the best reviewer.
- **Finding.** Use a fresh reviewer with the brief verbatim, and never let the supervisor patch rejected work; eight tests were silently lost once ([`9aedcd3`](appendix/diffs.md#9aedcd3)).

## 13. Approve every step. [Module 2]

- **Belief.** More prompts means more safety.
- **Finding.** Approve less where work is reversible and reviewed ([`9148c0a`](appendix/diffs.md#9148c0a)).

## 14. Pin the facts the agent needs. [Module 1]

- **Belief.** Write the registry, the labels, and the limits into the canon.
- **Finding.** Live facts must be fetched, not pinned: in a work repo, a policy query scoped to one level missed a deny inherited from the management group above. In another, facts copied into a skill were wrong. The lab replays the first one.

## 15. Dry-run is safe and green means healthy. [Module 8]

- **Belief.** A preview tells you what will happen.
- **Finding.** Neither holds: on my Mac, the dry run only looked safe because it failed without root, and with sudo it did the whole activation ([`a7b239b`](appendix/diffs.md#a7b239b)); my router's health check didn't look at the firewall, so it would have said ok with no firewall running ([`5224318`](appendix/diffs.md#5224318)).

## 16. The sandbox is the boundary. [Module 8]

- **Belief.** Inside the sandbox, nothing escapes.
- **Finding.** The boundary includes what the human later runs and what vendors ship: agent-written git hooks ([`9213ac3`](appendix/diffs.md#9213ac3)), drafts from a compromised session, and a vendor plugin that gave false denials and pushed the agent toward a wider grant ([`e2c3cf1`](appendix/diffs.md#e2c3cf1)).

## 17. Use the LLM at every step. [Module 1]

- **Belief.** The model can do the whole pipeline.
- **Finding.** Be deterministic where possible: I had a script calling a second model just to draft a commit message, and it was slow and fragile, so I took the model out. The judge is tool-less too, fed by deterministic collectors, and treats its inputs as evidence, not instruction.
