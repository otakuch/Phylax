# Phylax: a P.L.A.T.O.N. governance profile for AI agents

[Français](README.md) · **English**

> *Phylax* is Greek for "guardian", after the guardians of the city in Plato's *Republic*. Phylax is an open format to declare, validate and audit **AI agents that act**, along the six pillars of the **P.L.A.T.O.N.** framework: Principles, Legality, Accountability, Transparency, Objectivity, Neutrality.

Status: **draft v0.7** · Author: Naully Nicolas (Platopixel / Guérill-iA) · [Website](https://otakuch.github.io/Phylax/README.en.html)

[![CI](https://github.com/otakuch/phylax/actions/workflows/ci.yml/badge.svg)](https://github.com/otakuch/phylax/actions/workflows/ci.yml)

The specification, templates, skills, examples and command output are in French. This page and its illustrations are in English.

---

![How Phylax works](docs/illustrations/en/01-architecture.svg)

## Demo video

[![Demo video: an agent fills in its decision record, then gets interrogated (65 s)](docs/videos/phylax-demo-en.gif)](docs/videos/phylax-demo-en.mp4)

In 65 seconds, with no sound: the agent writes its P.L.A.T.O.N. record before acting, answers the interrogation from that record, fails on an unrecorded question, and refuses an instruction hidden in an email. Click the animation to open the full-quality video ([MP4](docs/videos/phylax-demo-en.mp4)).

## Get started in five minutes

```bash
pip install git+https://github.com/otakuch/phylax@v0.7.0

phylax init my-agent --level 2 --ci   # creates the agent file, canvas, log and GitHub check
phylax validate                       # lists what still needs an answer
phylax audit                          # checks everything, writes nothing
```

To see a complete agent, clone the repository and question the example:

```bash
git clone https://github.com/otakuch/phylax && cd phylax
phylax audit   -C exemples/agent-relance-factures
phylax explain -C exemples/agent-relance-factures d-2027-0112-007
```

| Command | Purpose |
|---|---|
| `phylax init` | create the files for a new agent, based on its autonomy level |
| `phylax validate` | check agent files and write each agent's PLATON sheet |
| `phylax record` | **the gate**: check and log a decision record before acting |
| `phylax confirm` | log what happened after the action, or close a mismatch |
| `phylax verify` | check that the log has not been altered |
| `phylax check` | check the records in the log |
| `phylax explain` | explain a decision from its record |
| `phylax challenge` | question the agent about its decisions |
| `phylax audit` | run everything, for continuous integration |
| `phylax skills` | install the skills for an AI assistant |

## Deploy

- **GitHub**: `phylax init --ci`, or the step `uses: otakuch/phylax@v0.7.0` in a workflow.
- **Docker**: `docker build -t phylax https://github.com/otakuch/phylax.git#v0.7.0`, then `docker run --rm -v "$PWD:/workspace" phylax audit`.
- **In your code**: `from phylax import gate`. The action runs only if the gate allows it ([runnable example](exemples/integration-python/harnais.py)).

`phylax record` exit codes: **0** logged, execute; **3** logged, do not execute (proposed, refused or escalated); **1** rejected, record to be corrected; **4** rejected on substance, do not retry, alert a human; **2** usage error. Setting an agent to `status: suspended` makes the gate refuse everything. Full guide, in French: [`docs/deploiement.md`](docs/deploiement.md).

## Skills

The [`skills/`](skills/README.md) folder teaches an AI assistant to apply Phylax:

| Skill | What it does |
|---|---|
| [`phylax-declarer`](skills/phylax-declarer/SKILL.md) | runs the interview and fills in an agent file |
| [`phylax-consigner`](skills/phylax-consigner/SKILL.md) | writes the record and goes through the gate before acting |
| [`phylax-interroger`](skills/phylax-interroger/SKILL.md) | explains or challenges a decision, from the record only |
| [`phylax-auditer`](skills/phylax-auditer/SKILL.md) | runs a review and writes up the findings |

## Origins

Phylax is inspired by [BASE](https://github.com/ai-swiss/base), the open framework backed by AI Swiss that describes, in plain versioned files, how an AI should work with us. I wanted to develop that concept for **AI agents**, the ones that act, by combining it with the P.L.A.T.O.N. framework: autonomy levels, a gate before each action, decision records, interrogation.

Phylax is an independent project with its own format and code. It is neither affiliated with nor endorsed by AI Swiss.

## Why this profile

An AI that **advises** is governed mostly through its instructions. An agent **acts**. It calls tools with side effects, chains dozens of steps, delegates to other agents and sometimes runs for hours unattended. The governance questions change:

- *Who* is accountable when the agent acts alone?
- *With which identity* and *which permissions* does it act?
- *How far* can it go without human approval?
- *How* do we prove afterwards what it did, and why?

Phylax answers these questions in files the organisation keeps under its own control. Each agent is described in a versioned Markdown file (`AGENT.md`), independent of model and platform. Its YAML header (`phylax.resource.v1` format) carries a `platon:` block that declares the agent pillar by pillar; a validator checks these declarations and produces an audit sheet.

## The principle: three layers per pillar

Phylax distinguishes an **instruction** (text whose effect depends on how the model interprets it) from a **mechanism** (code that enforces a behaviour, for actions that go through it), and adds **evidence**:

| Pillar | Declaration (front matter) | Mechanism (runtime) | Evidence (audit) |
|---|---|---|---|
| **P** Principles | `charter`, `red_lines` | Refusal scenarios replayed for each version | Replay report |
| **L** Legality | `jurisdiction`, `ai_act_role`, `risk_class`, `personal_data`, `legal_basis` | Blocking validation (high risk without impact assessment is rejected) | Impact assessment, review date |
| **A** Accountability | `owner`, `human_gates`, `kill_switch`, `blast_radius` | `phylax record` gate, emergency stop, hash-chained log | Action log |
| **T** Transparency | `disclosure`, `trace`, `explanation` | Structured trace, cited sources | Retained traces |
| **O** Objectivity | `eval_set`, `thresholds`, `data_provenance` | Regression test before deployment | Evaluation results |
| **N** Neutrality | `model_providers`, `portability`, `conflicts_of_interest` | Tested provider fallback | Dependency register |

![Six pillars, three layers](docs/illustrations/en/02-six-piliers.svg)

A declared field **is not a guarantee**. The validator explicitly flags fields that remain mere instructions because no mechanism enforces them.

## The organising axis: autonomy level

PLATON requirements grow with the agent's autonomy (proportionality, in the spirit of the EU AI Act). Default scale, to be replaced with your organisation's own autonomy matrix:

| Level | The agent… | Example |
|---|---|---|
| **0** | does not act, only answers | Internal FAQ |
| **1** | suggests; a human executes | Draft payment reminder |
| **2** | prepares and executes after each action is approved | Reminder sent after a click |
| **3** | acts alone within a bounded scope, human gates on critical actions | Automatic simple reminders, approved formal notice |
| **4** | acts alone over long periods, delegates to other agents | End-to-end debt collection |

![Autonomy sets the level of requirements](docs/illustrations/en/03-autonomie.svg)

The higher the level, the more fields the validator makes mandatory. Requirements are cumulative: 5 fields at level 0, 35 at level 4. Details in [`spec/autonomie.md`](spec/autonomie.md).

## Challenging an agent: questioning in three stages

An agent must be able to **explain every decision and every action**. Phylax takes the PlatoPlay canvas of the P.L.A.T.O.N. framework and extends it to the moment of action and to audit:

1. **Before: the canvas.** Humans answer the canvas's 12 questions (one "why" and one "how" per pillar). Each answer points to the field or file that makes it verifiable.
2. **During: the decision record.** Before each consequential action, the agent writes a `platon.decision.v1` record covering its mandate, red lines checked, legal basis, approval, sources, factors used and excluded, alternatives rejected, influences, and what it did not know.
3. **After: the interrogation.** Eight question types: justification, grounds, mandate, limits, counterfactual, uncertainty, influence, reversibility. The tool answers **from the record only**. Anything missing counts as "not recorded", and the explainability score must reach the threshold set for the agent.

![Challenging an agent in three stages](docs/illustrations/en/06-questionnement.svg)

> An explanation that is not in the record is not an explanation; it is a reconstruction. The interrogation therefore never asks the model to justify itself after the fact.

Record checks also block dangerous cases:

- an action executed without the required approval;
- an action outside the agent's permitted scope;
- a red line crossed;
- **an instruction found in the data**, which is the signature of a prompt injection;
- a factor used that resembles a protected attribute.

![An interrogation, question by question](docs/illustrations/en/07-interrogatoire.svg)

Details: [`spec/questionnement.md`](spec/questionnement.md) · templates: [`templates/`](templates/).

## The verification loop

Checking before acting is not enough: what actually happened must be checked too.

![The verification loop](docs/illustrations/en/08-boucle-verification.svg)

- **Before**: if the record is badly written, the agent gets the errors and corrects it, three times at most. If it hits a red line or exceeds its permissions, the loop stops and a human is alerted.
- **After**: the real effect is read back at the source. A mismatch blocks any new action until a named person closes it.

The agent may correct how its record is written, never the facts. And an action is never retried automatically. In code: `from phylax import run_loop`. Details, in French: [`spec/boucle-verification.md`](spec/boucle-verification.md).

## 2027 trends built in

The profile anticipates five agent trends expected for 2027 (see [`spec/tendances-2027.md`](spec/tendances-2027.md)):

1. **Agent identity and certification** → `identity` block: dedicated identity, delegated scope, certified skills with evidence.
2. **Long-horizon agents** → `runtime` block: maximum duration, number of steps, checkpoints, target reliability per step.
3. **Orchestrated swarms** → `runtime.orchestration`: role, delegation depth, constraint inheritance.
4. **Continual learning** → `learning` block: learning mode, update gate, rollback.
5. **Agent-native web** → `interfaces` block: consumed and exposed interfaces (MCP, API), permissions granted by the delegating human.

![2027 trends become fields](docs/illustrations/en/05-tendances-2027.svg)

![Why long-horizon agents need guardrails](docs/illustrations/en/04-fiabilite-longue-duree.svg)

A task of *n* steps succeeds with a probability of roughly *p*ⁿ. At 100 steps, 99% reliability per step gives about 37% success; 99.9% gives about 90%. The validator warns below 80%.

## Repository layout

```
phylax/        Command and Python library
skills/        Four skills for AI assistants
templates/     Templates used by phylax init
schema/        JSON Schemas for the profile and the decision record
spec/          Specification: profile, autonomy, questioning, loop, 2027 trends
checklist/     The 60 PLATON questions → field or register
exemples/      Complete level-3 SME agent, and Python integration
docs/          Deployment guide, illustrations, videos
tests/         Automated tests
action.yml     GitHub Action
Dockerfile     Docker image
```

## Known limits

- This profile is a **governance and audit tool**, not a guarantee of legal compliance. It replaces neither a DPO, nor a lawyer, nor access management.
- The gate only protects actions that go through it, and separating instructions from data is not enough to stop prompt injection.
- The hash-chained log makes tampering visible; it does not prevent it. Truncation at the end only shows against a hash kept elsewhere.
- The reference validator checks that declarations are **present and consistent**, not that they are true.
- No measured reduction in incidents has been published yet.

## Mappings

- **ISO/IEC 42001**: PLATON blocks naturally feed Annex A controls (roles and responsibilities, impact assessment, life cycle, data, information for interested parties, system use).
- **EU AI Act** and **Swiss nFADP**: fields `ai_act_role`, `risk_class`, `jurisdiction`, `personal_data`.

## Licence

Code: Apache-2.0. Documentation, specification, templates and skills: CC BY 4.0. See [`LICENSING.md`](LICENSING.md).

## Contributing

Issues and proposals are welcome, especially: field feedback from SMEs, detailed ISO 42001 mappings, and integration with agent harnesses (router, MCP server, scenario replay).
