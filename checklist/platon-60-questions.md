# Les 60 questions PLATON → où elles vivent

Chaque question de la checklist historique est rangée à l'un de deux niveaux :

- **Org** : réponse unique pour l'organisation, dans `.platon/registre.md`.
- **Agent** : réponse propre à chaque agent, dans le bloc `platon:` de son `AGENT.md`.

Le pilier A s'appelle « Accountabilité » comme dans le canvas PlatoPlay (la checklist d'origine parlait d'« Assurabilité »).

Les 12 questions du canvas, plus synthétiques, sont traitées dans [`../spec/questionnement.md`](../spec/questionnement.md).

Le validateur produit une fiche par agent ; les questions « Org » sont vérifiées par la présence et la date de revue du registre.

## P : Principes

| # | Question | Niveau | Destination |
|---|---|---|---|
| P1 | Quels principes éthiques sont au cœur du projet ? | Agent | `principles.charter` |
| P2 | Comment sont-ils communiqués et compris par l'équipe ? | Org | registre § Formation |
| P3 | Sont-ils en accord avec les attentes des utilisateurs ? | Org | registre § Parties prenantes |
| P4 | Comment évalue-t-on l'alignement de l'IA avec ces principes ? | Agent | `principles.refusal_scenarios` |
| P5 | Existe-t-il des procédures pour gérer les écarts ? | Agent | `accountability.incident_process` |
| P6 | Comment influencent-ils la conception ? | Agent | `principles.red_lines` |
| P7 | Sont-ils régulièrement réévalués ? | Org | registre § Revue + `review_by` |
| P8 | Comment les retours des parties prenantes les influencent-ils ? | Org | registre § Parties prenantes |
| P9 | Sont-ils intégrés à la formation des utilisateurs ? | Org | registre § Formation |
| P10 | Quelles mesures en cas de non-respect ? | Agent | `accountability.incident_process` |

## L : Légalité

| # | Question | Niveau | Destination |
|---|---|---|---|
| L1 | Quelles lois et réglementations s'appliquent ? | Agent | `legality.jurisdiction`, `risk_class`, `ai_act_role` |
| L2 | Comment assure-t-on une veille juridique ? | Org | registre § Veille |
| L3 | Procédures d'adaptation rapide aux changements légaux ? | Org | registre § Veille + `review_by` |
| L4 | Comment évalue-t-on les risques légaux ? | Agent | `legality.impact_assessment` |
| L5 | Les équipes sont-elles formées ? | Org | registre § Formation |
| L6 | Comment la conformité est-elle documentée et suivie ? | Agent | fiche PLATON générée |
| L7 | Plan d'action en cas de non-conformité ? | Org | registre § Incidents |
| L8 | Comment la légalité influence-t-elle les choix techniques ? | Agent | `legality.personal_data`, `confidential` (en-tête) |
| L9 | Comment intègre-t-on les conseils juridiques ? | Org | registre § Expertise |
| L10 | Partenariats avec des experts juridiques ? | Org | registre § Expertise |

## A : Accountabilité

| # | Question | Niveau | Destination |
|---|---|---|---|
| A1 | Qui est responsable des décisions de l'IA ? | Agent | `accountability.owner` |
| A2 | Comment les décisions sont-elles traçables ? | Agent | `accountability.action_log`, `transparency.trace` |
| A3 | Mécanismes de feedback sur les décisions ? | Agent | `accountability.escalation` |
| A4 | Comment les erreurs sont-elles gérées ? | Agent | `accountability.incident_process`, `kill_switch` |
| A5 | Plan de gestion des risques ? | Agent | `accountability.blast_radius` |
| A6 | Comment l'assurabilité est-elle communiquée aux utilisateurs ? | Agent | `transparency.disclosure` |
| A7 | Mécanismes d'amélioration continue ? | Agent | `learning.update_gate` |
| A8 | Transparence dans la responsabilité ? | Agent | `identity.delegated_by` |
| A9 | Formations régulières des équipes ? | Org | registre § Formation |
| A10 | Les retours d'expérience font-ils évoluer les mesures ? | Org | registre § Incidents |

## T : Transparence

| # | Question | Niveau | Destination |
|---|---|---|---|
| T1 | Comment explique-t-on le fonctionnement aux utilisateurs ? | Agent | `transparency.disclosure`, `description` (en-tête) |
| T2 | Les utilisateurs comprennent-ils les décisions ? | Agent | `transparency.explanation` |
| T3 | Mécanismes d'audit et de révision ? | Agent | `transparency.trace` |
| T4 | Transparence du traitement des données ? | Agent | `objectivity.data_provenance` |
| T5 | Documentation accessible et compréhensible ? | Agent | corps Markdown de `AGENT.md` |
| T6 | Gestion des demandes d'explication ? | Org | registre § Parties prenantes |
| T7 | Critères de décision clairement définis ? | Agent | corps de `AGENT.md` (étapes) |
| T8 | Limites à la transparence pour raisons de sécurité ? | Agent | `confidential` (en-tête) |
| T9 | Effet sur la confiance des utilisateurs ? | Org | registre § Parties prenantes |
| T10 | Réaction en cas de lacunes ? | Org | registre § Incidents |

## O : Objectivité

| # | Question | Niveau | Destination |
|---|---|---|---|
| O1 | Comment teste-t-on les biais ? | Agent | `objectivity.eval_set` |
| O2 | Critères d'évaluation de l'objectivité ? | Agent | `objectivity.thresholds` |
| O3 | Comment corrige-t-on les biais identifiés ? | Agent | `learning.update_gate` |
| O4 | Données d'entraînement diversifiées et représentatives ? | Agent | `objectivity.data_provenance` |
| O5 | Comment les biais sont-ils communiqués aux utilisateurs ? | Agent | corps de `AGENT.md` § Limites connues |
| O6 | Audit régulier de l'objectivité ? | Agent | `review_by` (en-tête) + `eval_set` |
| O7 | Influence des retours utilisateurs ? | Org | registre § Parties prenantes |
| O8 | Critères réévalués régulièrement ? | Agent | `review_by` (en-tête) |
| O9 | Intégration dans le cycle de vie ? | Agent | `learning`, `status` (en-tête) |
| O10 | Mesures en cas de non-respect ? | Agent | `accountability.incident_process` |

## N : Neutralité

| # | Question | Niveau | Destination |
|---|---|---|---|
| N1 | Comment évite-t-on les influences politiques, commerciales, personnelles ? | Agent | `neutrality.conflicts_of_interest` |
| N2 | Comment évalue-t-on l'impact des influences externes ? | Agent | `objectivity.eval_set` |
| N3 | Mécanismes garantissant la neutralité ? | Agent | `runtime.orchestration.inherit_constraints` |
| N4 | Gestion des conflits d'intérêts ? | Agent | `neutrality.conflicts_of_interest` |
| N5 | Neutralité dans le choix des fournisseurs ? | Agent | `neutrality.model_providers`, `portability` |
| N6 | Neutralité de la collecte et de l'usage des données ? | Agent | `objectivity.data_provenance` |
| N7 | Critères de neutralité définis et communiqués ? | Org | registre § Neutralité |
| N8 | Influence sur les décisions stratégiques ? | Org | registre § Neutralité |
| N9 | Processus de revue de la neutralité ? | Org | registre § Revue |
| N10 | Réaction en cas de violation ? | Org | registre § Incidents |

Les questions ajoutées pour les tendances 2027 figurent dans [`../spec/tendances-2027.md`](../spec/tendances-2027.md).
