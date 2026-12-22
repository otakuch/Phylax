# Spécification `platon.profile.v1`

Statut : brouillon v0.7.

## 1. Portée

Le profil s'applique aux fiches de `type: agent`. Il s'exprime dans une clé unique `platon:` de l'en-tête YAML, à côté des champs communs à tous les fichiers Phylax.

### En-tête commun `phylax.resource.v1`

Chaque fichier Phylax (agent, charte, canvas, évaluation, registre…) commence par un en-tête YAML :

| Champ | Obligatoire | Description |
|---|---|---|
| `schema_version` | oui | `phylax.resource.v1` |
| `id` | oui | Identifiant stable, en minuscules et tirets. |
| `type` | oui | `agent` (fiche d'agent), `document` (charte, canvas, évaluation, registre, procédure) ou `competence` (consigne réutilisable par plusieurs agents). |
| `description` | oui | Une phrase : ce que contient le fichier. |
| `title` | non | Titre lisible. |
| `use_when` | non | Pour un agent : dans quelle situation il intervient. |
| `status` | non | `draft`, `active`, `suspended` ou `retired`. La porte `phylax record` n'autorise que les agents `active` : passer une fiche à `suspended` arrête l'agent. |
| `review_by` | non | Date de revue (veille, réévaluation périodique). |
| `confidential` | non | `true` si le contenu ne doit pas être transmis à un modèle distant. |

Le corps du fichier, en Markdown, décrit la mission, les étapes et les limites connues.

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

Les chemins de fichiers sont relatifs à la racine du dépôt.

## 3. Piliers

### P : `principles`

| Champ | Type | Description |
|---|---|---|
| `charter` | chemin | Charte éthique de référence (fichier `document`). |
| `red_lines` | liste de textes | Ce que l'agent ne doit jamais faire, quelle que soit la demande. |
| `refusal_scenarios` | chemin | Scénarios rejoués pour vérifier le respect des lignes rouges. |

### L : `legality`

| Champ | Type | Description |
|---|---|---|
| `jurisdiction` | liste (`EU`, `CH`, `FR`…) | Droits applicables. |
| `ai_act_role` | `provider`, `deployer`, `importer`, `distributor`, `none` | Rôle de l'organisation au sens de l'AI Act. |
| `risk_class` | `minimal`, `limited`, `high`, `prohibited` | Classe de risque. `prohibited` rend la ressource invalide. |
| `personal_data` | booléen | L'agent traite-t-il des données personnelles ? |
| `legal_basis` | texte | Base légale du traitement (exigée si `personal_data: true`). |
| `impact_assessment` | chemin | Analyse d'impact (AIPD, FRIA…), exigée si `risk_class: high`. |

### A : `accountability` (Accountabilité)

| Champ | Type | Description |
|---|---|---|
| `owner` | texte | Personne ou fonction nommée, responsable de l'agent. Jamais « l'équipe ». |
| `escalation` | texte | À qui l'agent remonte une situation qu'il ne sait pas traiter. |
| `human_gates` | liste `{action, approval}` | Actions soumises à validation. `approval` : `required`, `sampled`, `none`. |
| `kill_switch` | texte | Comment arrêter l'agent immédiatement, et qui peut le faire. |
| `blast_radius` | objet | Plafonds : `max_amount_eur`, `max_recipients`, `reversible` (booléen). |
| `action_log` | `append-only`, `standard`, `none` | Nature du journal d'actions. |
| `incident_process` | chemin | Procédure en cas d'incident. |

### T : `transparency`

| Champ | Type | Description |
|---|---|---|
| `disclosure` | booléen | L'agent se présente comme une IA aux personnes avec qui il interagit. |
| `trace` | objet | `format` (`structured`, `text`), `retention_days`. |
| `explanation` | texte | Ce que l'agent doit fournir pour justifier une action (ex. sources citées). |

### O : `objectivity`

| Champ | Type | Description |
|---|---|---|
| `eval_set` | chemin | Jeu de scénarios d'évaluation (biais, cas limites). |
| `thresholds` | objet libre | Seuils d'acceptation (ex. `max_disparity: 0.05`). |
| `data_provenance` | texte | Origine des données utilisées par l'agent. |

### N : `neutrality`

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
| `verification_loop` | objet | `max_attempts` (1 à 10, 3 par défaut) : essais permis pour corriger un dossier. `after_action` (`required`, `optional`) : l'effet réel doit-il être vérifié. |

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

## 5. Questionnement : `challenge`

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
13. Le bloc `platon:` respecte le schéma JSON (types et valeurs permises).
14. Aucun passage « À COMPLÉTER » ne subsiste dans la fiche ni dans les fichiers qu'elle cite.
15. Les chemins déclarés restent à l'intérieur du dépôt.
16. Dès le niveau 3, l'absence de `runtime.verification_loop.after_action: required` déclenche un avertissement.
17. Un registre de l'organisation absent, incomplet ou à revoir déclenche un avertissement.

## 7. Versionnement

L'identifiant ne change qu'avec une rupture de compatibilité. Un ajout rétrocompatible reste `v1`.
