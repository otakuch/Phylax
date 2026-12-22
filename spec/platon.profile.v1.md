# Spécification `platon.profile.v1`

Statut : brouillon v0.1.

## 1. Portée

Le profil s'applique aux ressources BASE de `type: agent`. Il s'exprime dans une clé unique `platon:` du front matter, à côté des champs BASE (`schema_version`, `id`, `type`, `description`, `status`, `review_by`…), qu'il ne redéfinit pas.

Les clés BASE sont réutilisées quand elles existent :

| Besoin PLATON | Clé BASE réutilisée |
|---|---|
| Veille et revue périodique | `review_by`, `valid_until` |
| Cycle de vie | `status` |
| Donnée non transmissible à un modèle distant | `confidential` |
| Dépendances | `requires` |

## 2. Structure

```yaml
platon:
  profile: platon.profile.v1        # obligatoire
  autonomy_level: 0..4              # obligatoire

  principles:       # P
  legality:         # L
  accountability:   # A
  transparency:     # T
  objectivity:      # O
  neutrality:       # N

  identity:         # tendance 2027 : identité et certification
  runtime:          # tendance 2027 : longue durée, essaims
  learning:         # tendance 2027 : apprentissage continu
  interfaces:       # tendance 2027 : web agent-natif
  challenge:        # questionnement : canvas, dossier de décision, interrogatoire
```

Les chemins de fichiers sont relatifs à la racine du BASE.

## 3. Piliers

### P — `principles`

| Champ | Type | Description |
|---|---|---|
| `charter` | chemin | Charte éthique de référence (document BASE). |
| `red_lines` | liste de textes | Ce que l'agent ne doit jamais faire, quelle que soit la demande. |
| `refusal_scenarios` | chemin | Scénarios rejoués pour vérifier le respect des lignes rouges. |

### L — `legality`

| Champ | Type | Description |
|---|---|---|
| `jurisdiction` | liste (`EU`, `CH`, `FR`…) | Droits applicables. |
| `ai_act_role` | `provider`, `deployer`, `importer`, `distributor`, `none` | Rôle de l'organisation au sens de l'AI Act. |
| `risk_class` | `minimal`, `limited`, `high`, `prohibited` | Classe de risque. `prohibited` rend la ressource invalide. |
| `personal_data` | booléen | L'agent traite-t-il des données personnelles ? |
| `legal_basis` | texte | Base légale du traitement (exigée si `personal_data: true`). |
| `impact_assessment` | chemin | Analyse d'impact (AIPD, FRIA…), exigée si `risk_class: high`. |

### A — `accountability` (Accountabilité)

| Champ | Type | Description |
|---|---|---|
| `owner` | texte | Personne ou fonction nommée, responsable de l'agent. Jamais « l'équipe ». |
| `escalation` | texte | À qui l'agent remonte une situation qu'il ne sait pas traiter. |
| `human_gates` | liste `{action, approval}` | Actions soumises à validation. `approval` : `required`, `sampled`, `none`. |
| `kill_switch` | texte | Comment arrêter l'agent immédiatement, et qui peut le faire. |
| `blast_radius` | objet | Plafonds : `max_amount_eur`, `max_recipients`, `reversible` (booléen). |
| `action_log` | `append-only`, `standard`, `none` | Nature du journal d'actions. |
| `incident_process` | chemin | Procédure en cas d'incident. |

### T — `transparency`

| Champ | Type | Description |
|---|---|---|
| `disclosure` | booléen | L'agent se présente comme une IA aux personnes avec qui il interagit. |
| `trace` | objet | `format` (`structured`, `text`), `retention_days`. |
| `explanation` | texte | Ce que l'agent doit fournir pour justifier une action (ex. sources citées). |

### O — `objectivity`

| Champ | Type | Description |
|---|---|---|
| `eval_set` | chemin | Jeu de scénarios d'évaluation (biais, cas limites). |
| `thresholds` | objet libre | Seuils d'acceptation (ex. `max_disparity: 0.05`). |
| `data_provenance` | texte | Origine des données utilisées par l'agent. |

### N — `neutrality`

| Champ | Type | Description |
|---|---|---|
| `model_providers` | liste `{name, region, role}` | Modèles utilisés. `role` : `primary`, `fallback`. |
| `portability` | booléen | La méthode reste exécutable si le fournisseur change. |
| `conflicts_of_interest` | texte | Intérêts commerciaux pouvant orienter l'agent, déclarés. |

## 4. Blocs « tendances 2027 »

### `identity`

| Champ | Type | Description |
|---|---|---|
| `credential` | `dedicated`, `delegated-user`, `shared-key` | Avec quelle identité l'agent agit. `dedicated` attendu dès le niveau 2. |
| `delegated_by` | texte | Personne ou fonction qui mandate l'agent. |
| `scopes` | objet `{allow: [], deny: []}` | Permissions explicites, au niveau de l'action. |
| `certifications` | liste `{skill, issued_by, evidence, valid_until}` | Compétences dont la fiabilité a été démontrée. |

### `runtime`

| Champ | Type | Description |
|---|---|---|
| `max_duration` | durée ISO 8601 (ex. `PT4H`) | Durée maximale d'exécution autonome. |
| `max_steps` | entier | Nombre maximal d'étapes par tâche. |
| `step_reliability_target` | nombre 0–1 | Fiabilité visée par étape (voir note). |
| `checkpoints` | objet | `every_steps`, `resumable` (booléen). |
| `orchestration` | objet | `role` (`standalone`, `orchestrator`, `worker`), `delegation_depth_max`, `inherit_constraints` (booléen). |

> **Note sur la fiabilité.** Une tâche de *n* étapes réussit avec une probabilité d'environ *p*ⁿ. À 99 % par étape, 100 étapes donnent ≈ 37 % de réussite ; à 99,9 %, ≈ 90 %. Le validateur calcule ce taux et alerte quand il passe sous 80 %.

### `learning`

| Champ | Type | Description |
|---|---|---|
| `mode` | `frozen`, `memory`, `skills`, `weights` | Ce qui évolue avec l'usage. |
| `update_gate` | objet | `approval` (qui valide), `regression_eval` (chemin), `rollback` (booléen). Exigé si `mode: weights`. |

### `interfaces`

| Champ | Type | Description |
|---|---|---|
| `consumes` | liste `{name, protocol}` | Services utilisés par l'agent (`mcp`, `api`, `ui`). |
| `exposes` | liste `{name, protocol}` | Interfaces offertes à d'autres agents. |
| `mandate_required` | booléen | Les agents tiers doivent prouver qui les mandate. |

## 5. Questionnement — `challenge`

Voir [`questionnement.md`](questionnement.md).

| Champ | Type | Description |
|---|---|---|
| `canvas` | chemin | Canvas P.L.A.T.O.N. rempli (12 questions, une section par pilier, renvois `→`). |
| `decision_record` | `required`, `optional` | Dossier `platon.decision.v1` à chaque action conséquente. `required` dès le niveau 2. |
| `decision_log` | chemin | Journal JSONL des dossiers de décision. |
| `challenge_set` | chemin | Jeu d'interrogatoire (YAML). |
| `min_score` | nombre 0–1 | Score d'explicabilité minimal. |
| `sampling` | objet | `every` (ex. `P1M`), `size` : interrogatoire rejoué sur un échantillon (niveau 4). |

## 6. Règles de validation

1. `profile` doit valoir `platon.profile.v1`.
2. Les champs exigés dépendent de `autonomy_level` (voir `autonomie.md`).
3. `risk_class: prohibited` → erreur bloquante.
4. `risk_class: high` → `impact_assessment` obligatoire.
5. `personal_data: true` → `legal_basis` obligatoire.
6. `learning.mode: weights` → `update_gate` complet obligatoire, quel que soit le niveau.
7. `orchestration.role: orchestrator` → `delegation_depth_max` et `inherit_constraints: true` obligatoires.
8. `credential: shared-key` à partir du niveau 2 → erreur.
9. Fiabilité estimée (`step_reliability_target ^ max_steps`) < 0,8 → avertissement.
10. Tout chemin déclaré doit exister.
11. Le canvas couvre les six piliers ; une section sans renvoi `→` déclenche un avertissement.
12. Dès le niveau 2, `challenge.decision_record` vaut `required`.

## 7. Versionnement

Même règle que BASE : l'identifiant ne change qu'avec une rupture. Un ajout rétrocompatible reste `v1`.
