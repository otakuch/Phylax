# Phylax: a P.L.A.T.O.N. governance profile for AI agents

[Français](README.md) · **English**

> *Phylax* is Greek for "guardian", after the guardians of the city in Plato's *Republic*. Phylax is an extension profile for [BASE](https://github.com/ai-swiss/base) to declare, validate and audit **AI agents that act**, along the six pillars of the **P.L.A.T.O.N.** framework: Principles, Legality, Accountability, Transparency, Objectivity, Neutrality.

Status: **draft v0.4** · Author: Naully Nicolas (Platopixel / Guérill-iA) · Independent proposal, not affiliated with AI Swiss.

The specification, templates and examples are written in French. This page and its illustrations are in English.

---

![How Phylax works](docs/illustrations/en/01-architecture.svg)

## Demo video

[![Demo video: an agent fills in its decision record, then gets interrogated (65 s)](docs/videos/phylax-demo-en.gif)](docs/videos/phylax-demo-en.mp4)

In 65 seconds, with no sound: the agent writes its P.L.A.T.O.N. record before acting, answers the interrogation from that record, fails on an unrecorded question, and refuses an instruction hidden in an email. Click the animation to open the full-quality video ([MP4](docs/videos/phylax-demo-en.mp4)).

## Why this profile

BASE describes the **method** an AI assistant should follow (procedures, sources, rules, decisions reserved for humans) in versioned files that stay independent of any platform. It is designed for an AI that **advises**.

An agent **acts**. It calls tools with side effects, chains dozens of steps, delegates to other agents and sometimes runs for hours unattended. The governance questions change:

- *Who* is accountable when the agent acts alone?
- *With which identity* and *which permissions* does it act?
- *How far* can it go without human approval?
- *How* do we prove afterwards what it did, and why?

This profile does not replace or fork BASE. The `base.resource.v1` specification allows additional keys and lets an organisation make its own governance fields mandatory through the validation layer. The PLATON profile uses exactly that extension point: a `platon:` block in the front matter of `agent` resources.

## The principle: three layers per pillar

BASE distinguishes an **instruction** (text whose effect depends on how the model interprets it) from a **mechanism** (code that enforces a behaviour, for actions that go through it). PLATON keeps that distinction and adds **evidence**:

| Pillar | Declaration (front matter) | Mechanism (runtime) | Evidence (audit) |
|---|---|---|---|
| **P** Principles | `charter`, `red_lines` | Refusal scenarios replayed for each version | Replay report |
| **L** Legality | `jurisdiction`, `ai_act_role`, `risk_class`, `personal_data`, `legal_basis` | Blocking validation (high risk without impact assessment is rejected) | Impact assessment, review date |
| **A** Accountability | `owner`, `human_gates`, `kill_switch`, `blast_radius` | Human gates, emergency stop, append-only log | Action log |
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

The higher the level, the more fields the validator makes mandatory. Requirements are cumulative: 5 fields at level 0, 29 at level 4 (plus the questioning fields). Details in [`spec/autonomie.md`](spec/autonomie.md).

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
spec/
  platon.profile.v1.md      Field specification
  autonomie.md              Requirements per autonomy level
  tendances-2027.md         Trends → fields mapping
  questionnement.md         Canvas, decision record, interrogation
schema/
  platon.profile.v1.schema.json   JSON Schema for the platon: block
  platon.decision.v1.schema.json  JSON Schema for decision records
templates/
  canvas-platon.md          Blank P.L.A.T.O.N. canvas (12 questions)
  consigne-explicabilite.md Shared instruction for producing records
checklist/
  platon-60-questions.md    The 60 PLATON questions → field or register
docs/illustrations/         README diagrams (SVG; English versions in en/)
docs/videos/                Demo video, French and English (MP4 and animated GIF)
tools/
  platon_validate.py        Validator + PLATON sheet generation
  platon_challenge.py       Record checks, explanation, interrogation
tests/
  test_challenge.py         Consistency rule tests
exemples/
  agent-relance-factures/   Complete level-3 SME agent (invoice reminders)
```

## Quick start

```bash
pip install pyyaml
python3 tools/platon_validate.py exemples/agent-relance-factures
```

Then, to question the agent about its decisions:

```bash
python3 tools/platon_challenge.py check     exemples/agent-relance-factures relance-factures
python3 tools/platon_challenge.py explain   exemples/agent-relance-factures relance-factures d-2027-0112-007
python3 tools/platon_challenge.py challenge exemples/agent-relance-factures relance-factures --all
python3 tests/test_challenge.py
```

The validator reads every `AGENT.md` under `.ai/agents/`, checks the fields required by the autonomy level and the conditional rules, then writes a **PLATON sheet** (`FICHE-PLATON.md`) per agent: what is declared, what is missing, and what remains a mere instruction. Tool output is in French.

## Known limits

- This profile is a **governance and audit tool**, not a guarantee of legal compliance. It replaces neither a DPO, nor a lawyer, nor access management.
- It inherits BASE's limits: mechanisms only protect actions that go through them, and separating instructions from data is not enough to stop prompt injection.
- The reference validator checks that declarations are **present and consistent**, not that they are true.
- No measured reduction in incidents has been published yet.

## Mappings

- **BASE** (`base.resource.v1`): the profile lives inside existing `agent` resources.
- **ISO/IEC 42001**: PLATON blocks naturally feed Annex A controls (roles and responsibilities, impact assessment, life cycle, data, information for interested parties, system use).
- **EU AI Act** and **Swiss nFADP**: fields `ai_act_role`, `risk_class`, `jurisdiction`, `personal_data`.

## Licence

Code (`tools/`, `schema/`): Apache-2.0. Documentation, specification and examples: CC BY 4.0. See [`LICENSING.md`](LICENSING.md).

## Contributing

Issues and proposals are welcome, especially: field feedback from SMEs, detailed ISO 42001 mappings, and integration with BASE mechanisms (router, MCP server, scenario replay).
