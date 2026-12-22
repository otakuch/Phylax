# Exigences par niveau d'autonomie

Les exigences sont **cumulatives** : un agent de niveau 3 doit remplir tout ce qui est exigé aux niveaux 0, 1, 2 et 3.

| Niveau | Champs exigés en plus |
|---|---|
| **0 : Répond** | `principles.charter`, `legality.jurisdiction`, `legality.risk_class`, `accountability.owner`, `transparency.disclosure` |
| **1 : Suggère** | `principles.red_lines`, `objectivity.data_provenance`, `neutrality.model_providers`, `challenge.canvas` |
| **2 : Agit après validation** | `accountability.human_gates`, `accountability.escalation`, `transparency.trace`, `identity.credential`, `identity.delegated_by`, `identity.scopes`, `challenge.decision_record`, `challenge.decision_log` |
| **3 : Agit seul, périmètre borné** | `accountability.kill_switch`, `accountability.blast_radius`, `accountability.action_log` (= `append-only`), `accountability.incident_process`, `principles.refusal_scenarios`, `objectivity.eval_set`, `neutrality.portability`, `learning.mode`, `runtime.max_steps`, `runtime.step_reliability_target`, `challenge.challenge_set`, `challenge.min_score` |
| **4 : Agit longtemps, délègue** | `runtime.max_duration`, `runtime.checkpoints`, `runtime.orchestration`, `identity.certifications` (non vide), `interfaces.consumes`, `challenge.sampling` |

## Lecture « friction »

Ajouter un agent réduit la friction d'un processus, sans la supprimer. Ce tableau dit **où la remettre** : à chaque niveau franchi, la friction humaine se déplace de l'exécution vers la conception (déclarer, évaluer, certifier) et vers le contrôle (journal, arrêt d'urgence, revue).

## Adapter l'échelle

L'échelle 0–4 est un défaut. Une organisation peut la remplacer par sa propre matrice d'autonomie : il suffit de modifier la table `REQUIREMENTS` dans `tools/platon_validate.py`.
