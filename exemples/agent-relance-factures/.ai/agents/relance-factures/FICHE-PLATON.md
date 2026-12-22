# Fiche PLATON : Agent de relance des factures impayées

Générée le 2026-12-22 par `phylax validate`. Ne pas modifier à la main.

- **Agent** : `relance-factures`
- **Niveau d'autonomie** : 3
- **Responsable** : Responsable administratif et financier (nommé dans le registre)
- **Classe de risque** : limited
- **Revue avant le** : 2027-06-30
- **Fiabilité estimée d'une tâche complète** : 90%
- **Verdict** : ✅ conforme au profil

## Couverture par pilier

| | Pilier | Champs déclarés | Manquants exigés |
|---|---|---|---|
| P | Principes | charter, red_lines, refusal_scenarios | - |
| L | Légalité | jurisdiction, ai_act_role, risk_class, personal_data, legal_basis | - |
| A | Accountabilité | owner, escalation, human_gates, kill_switch, blast_radius, action_log, incident_process | - |
| T | Transparence | disclosure, trace, explanation | - |
| O | Objectivité | eval_set, thresholds, data_provenance | - |
| N | Neutralité | model_providers, portability, conflicts_of_interest | - |
| + | Identité | credential, delegated_by, scopes | - |
| + | Exécution | max_steps, step_reliability_target, orchestration, verification_loop | - |
| + | Apprentissage | mode | - |
| + | Interfaces | consumes | - |
| ? | Questionnement | canvas, decision_record, decision_log, challenge_set, min_score | - |

## Avertissements

- Portes humaines déclarées : vérifier qu'elles sont appliquées par le harnais (confirmation en deux temps), pas seulement par le prompt

> Cette fiche atteste la présence et la cohérence des déclarations, pas leur véracité ni leur application effective.
