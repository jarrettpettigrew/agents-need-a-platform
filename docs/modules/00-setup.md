# Module 0: Setup

Could you imagine hiring a contractor who was fast, confident, and had never seen your home?

Of course you can. It would be absurd to limit your options only to people who'd already walked into your residence.

This module builds the house, then proves your agent can walk into it.

The commands live in [the lab](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/00-setup/README.md); this page digs into why.

## Prerequisites

See [the lab's prerequisites](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/00-setup/README.md#prerequisites).

## How this helps you

- Every later module reuses this cluster and builds upon earlier modules.
- You verify that your agent can reach everything it needs now, not in Module 4.
- The platform/tenant split is the whole course in miniature.

## Why one cluster

The entire course runs on one local cluster: the same hello app and the same platform team in every module, with no cloud account and nothing to pay for. A rule you hit in Module 1 is still there in Module 6.

## The platform/tenant split

You play the platform team. The agent plays a tenant (a fast new team member with a login and nothing else):

- The platform layer holds rules the tenant can't see (i.e., a deny inherited from the management group above you).
- You'll first observe this behavior in Module 1. Setup makes sure the split exists.

## Nix preferred, plain install tolerated

- **First choice:** `nix develop`. Every utility listed above, using the exact versions I used to develop the course.
- **Fallback:** a plain install. `task lab:floors` checks the versions and `task lab:doctor` names what's missing.

## The container runtime

- macOS: Colima.
- Linux: Docker Engine.
- Windows: WSL2 with Docker Engine inside it.
- Other kind providers: untested; open an issue.

Colima's default VM is small; `INSTALL.md` has the flags to enlarge it.

## Two hard lines

- **The agent's sandbox must reach `127.0.0.1:46443`.** That is the cluster's API port, so if the sandbox can't reach it, the agent steps can't run:
  - Have the agent run `task lab:doctor` from inside its sandbox; that's the only proof.
  - `claude` users: run `task lab:sandbox` and merge its output into your clone's settings (`INSTALL.md` has the steps).
  - Why: `tofu` talks to its provider over a Unix socket, and the sandbox blocks those. The settings allow one socket dir, not all of them, because "all of them" includes the container socket.
- **The agent never gets the container socket.**
  - Whoever holds it is effectively `root` on every container on the machine, including the cluster.
  - The agent gets `.lab/tenant.kubeconfig` and nothing else.

## Who runs what

The human (that's you) runs `task lab:up`, as the platform team, and also runs `task lab:verify:N` in their own terminal, because the verifier's credential stays with the human, out of the agent's reach. It prints one value, the cost-center, for you only; it never goes to the agent. Module 1 shows why: that value is the one thing the agent has to ask for.

!!! warning "Key Point"
    **The agent gets a login, never the socket.**

## The lab

Open [`labs/modules/00-setup/README.md`](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/00-setup/README.md). Three steps; the commands are there, so this is what to watch for:

### Build the cluster

([lab step a](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/00-setup/README.md#a-build-the-cluster)) You run this one, once, as the platform team:

- Note the last line it prints: your team's cost-center, for you only.

### Hand the agent its login

([lab step b](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/00-setup/README.md#b-hand-the-agent-its-login)) You start the agent from the same shell, with a tenant kubeconfig and nothing else:

- Notice that the agent holds a kubeconfig and no cluster-admin rights.

### Prove it can reach the cluster

([lab step c](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/00-setup/README.md#c-prove-it-can-reach-the-cluster)) The agent runs the doctor from inside its sandbox:

- Notice that the doctor check runs inside the agent, and a green one from your own shell proves nothing about it.

## Troubleshooting

See [the lab's troubleshooting](https://github.com/jarrettpettigrew/agents-need-a-platform-labs/blob/main/modules/00-setup/README.md#troubleshooting).

## One final life truth

A green check from your shell proves nothing about the agent's.

## Q/A

- Questions: share them with the command and its output.

## Challenge

Take five minutes. Run `task lab:doctor` from inside your agent, and share the last line.
