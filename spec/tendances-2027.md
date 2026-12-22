# Tendances agents 2027 → champs PLATON

Source d'inspiration : la vidéo prospective d'IBM Technology sur les tendances IA 2027 (Aaron Baughman et Martin Keen). Ce document n'en reprend que les tendances qui changent la gouvernance des agents, et les traduit en exigences déclaratives.

| Tendance | Ce qui change pour la gouvernance | Bloc PLATON | Piliers touchés |
|---|---|---|---|
| **Identité et certification d'agent** | Des milliers d'agents par organisation ; les clés API partagées et les identifiants empruntés aux humains ne permettent plus de savoir qui a fait quoi. La confiance se gagne compétence par compétence. | `identity.credential`, `scopes`, `certifications` | A, T |
| **Agents de longue durée** | Une erreur dans une longue chaîne d'étapes compromet toute la tâche. Plus l'agent tourne longtemps sans regard humain, plus il faut des points de reprise et des plafonds. | `runtime.max_duration`, `max_steps`, `step_reliability_target`, `checkpoints` | A, O |
| **Architectures natives et essaims d'agents** | Un orchestrateur distribue le travail à des agents spécialisés. Le risque : une contrainte posée sur l'orchestrateur qui ne descend pas jusqu'aux exécutants. | `runtime.orchestration.role`, `delegation_depth_max`, `inherit_constraints` | A, N |
| **Apprentissage continu** | Le modèle lui-même pourrait évoluer à partir des traces de l'agent. Risque d'oubli catastrophique et de dérive silencieuse : l'agent validé hier n'est plus celui qui tourne aujourd'hui. | `learning.mode`, `update_gate` | O, T, A |
| **Web agent-natif** | Les services exposent une interface dédiée aux agents (par ex. MCP). Il faut savoir quel agent appelle, pour le compte de qui, avec quelles permissions accordées par l'humain. | `interfaces.consumes`, `exposes`, `mandate_required` | L, T, A |
| **Binôme humain-IA hors du code** | L'agent travaille dans le même outil que l'humain et reprend là où il s'est arrêté. La frontière « qui a fait quoi » devient floue. | `transparency.trace`, `accountability.human_gates` | T, A |

## Questions PLATON nouvelles, issues de ces tendances

À ajouter à la checklist historique (60 questions) :

**Accountabilité**
- L'agent agit-il avec une identité qui lui est propre, distincte de celle d'un humain ?
- Les permissions sont-elles définies action par action, avec une liste explicite de refus ?
- Quelle durée et quel nombre d'étapes l'agent peut-il enchaîner sans regard humain ?

**Transparence**
- Peut-on reconstituer, après coup, quelle étape a été faite par l'humain et laquelle par l'agent ?
- Un agent tiers qui appelle nos services doit-il prouver qui le mandate ?

**Objectivité**
- Si le modèle apprend en continu, qui valide chaque mise à jour, avec quel test de régression, et comment revient-on en arrière ?
- Les compétences certifiées de l'agent ont-elles une date d'expiration ?

**Neutralité**
- Dans un essaim, les contraintes de l'orchestrateur sont-elles héritées par chaque agent exécutant, y compris ceux d'un autre fournisseur ?
