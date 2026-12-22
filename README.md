# Phylax — profil de gouvernance P.L.A.T.O.N. pour agents IA

> *Phylax* : « gardien » en grec, comme les gardiens de la cité dans *La République* de Platon. Un profil d'extension de [BASE](https://github.com/ai-swiss/base) pour déclarer, valider et auditer des **agents IA qui agissent**, selon les six piliers du cadre **P.L.A.T.O.N.** : Principes, Légalité, Assurabilité, Transparence, Objectivité, Neutralité.

Statut : **brouillon v0.1** · Auteur : Naully Nicolas (Platopixel / Guérill-iA) · Proposition indépendante, non affiliée à AI Swiss.

---

![Comment fonctionne Phylax](docs/illustrations/01-architecture.svg)

## Pourquoi ce profil

BASE décrit la **méthode** qu'un assistant IA doit suivre (procédures, sources, règles, décisions réservées aux humains) dans des fichiers versionnés, indépendants de la plateforme. C'est conçu pour une IA qui **conseille**.

Un agent, lui, **agit** : il appelle des outils avec effets de bord, enchaîne des dizaines d'étapes, délègue à d'autres agents, tourne parfois des heures sans surveillance. Les questions de gouvernance changent de nature :

- *Qui* est responsable quand l'agent agit seul ?
- *Avec quelle identité* et *quels droits* agit-il ?
- *Jusqu'où* peut-il aller sans validation humaine ?
- *Comment* prouve-t-on, après coup, ce qu'il a fait et pourquoi ?

Ce profil ne remplace pas BASE et ne le forke pas. La spécification `base.resource.v1` autorise les clés supplémentaires et permet à une organisation de rendre ses champs de gouvernance obligatoires via la couche de validation. Le profil PLATON utilise exactement ce point d'extension : un bloc `platon:` dans le front matter des ressources de type `agent`.

## Le principe : chaque pilier en trois couches

BASE distingue l'**instruction** (un texte dont l'effet dépend de l'interprétation du modèle) du **mécanisme** (du code qui garantit un comportement, pour les actions qui passent par lui). PLATON reprend cette distinction et y ajoute la **preuve** :

| Pilier | Déclaration (front matter) | Mécanisme (exécution) | Preuve (audit) |
|---|---|---|---|
| **P** Principes | `charter`, `red_lines` | Scénarios de refus rejoués à chaque version | Rapport de replay |
| **L** Légalité | `jurisdiction`, `ai_act_role`, `risk_class`, `personal_data`, `legal_basis` | Validation bloquante (risque élevé sans analyse d'impact = refus) | Analyse d'impact, date de revue |
| **A** Assurabilité | `owner`, `human_gates`, `kill_switch`, `blast_radius` | Portes humaines, arrêt d'urgence, journal non modifiable | Journal d'actions |
| **T** Transparence | `disclosure`, `trace`, `explanation` | Trace structurée, citation des sources | Traces conservées |
| **O** Objectivité | `eval_set`, `thresholds`, `data_provenance` | Test de régression avant déploiement | Résultats d'évaluation |
| **N** Neutralité | `model_providers`, `portability`, `conflicts_of_interest` | Bascule fournisseur testée | Registre des dépendances |

![Six piliers, trois couches](docs/illustrations/02-six-piliers.svg)

Un champ déclaré **n'est pas une garantie**. Le validateur signale explicitement les champs qui restent au stade d'instruction faute de mécanisme associé.

## L'axe qui organise tout : le niveau d'autonomie

Les exigences PLATON montent avec l'autonomie de l'agent (principe de proportionnalité, dans l'esprit de l'AI Act). Échelle par défaut, à remplacer par la matrice d'autonomie de votre organisation :

| Niveau | L'agent… | Exemple |
|---|---|---|
| **0** | n'agit pas, répond seulement | FAQ interne |
| **1** | suggère, l'humain exécute | Brouillon de relance |
| **2** | prépare et exécute après validation de chaque action | Envoi de relance après clic |
| **3** | agit seul dans un périmètre borné, portes humaines sur les actions critiques | Relances simples automatiques, mise en demeure validée |
| **4** | agit seul sur de longues durées, délègue à d'autres agents | Recouvrement de bout en bout |

![L'autonomie fixe le niveau d'exigence](docs/illustrations/03-autonomie.svg)

Plus le niveau est élevé, plus le validateur rend de champs obligatoires. Détail dans [`spec/autonomie.md`](spec/autonomie.md).

## Tendances 2027 intégrées

Le profil anticipe cinq évolutions des agents annoncées pour 2027 (voir [`spec/tendances-2027.md`](spec/tendances-2027.md)) :

1. **Identité et certification d'agent** → bloc `identity` : identité dédiée, périmètre délégué, compétences certifiées avec preuves.
2. **Agents de longue durée** → bloc `runtime` : durée maximale, nombre d'étapes, points de reprise, fiabilité cible par étape.
3. **Essaims orchestrés** → bloc `runtime.orchestration` : rôle, profondeur de délégation, héritage des contraintes.
4. **Apprentissage continu** → bloc `learning` : mode d'apprentissage, porte de mise à jour, retour arrière.
5. **Web agent-natif** → bloc `interfaces` : interfaces consommées et exposées (MCP, API), permissions accordées par l'humain mandant.

![Les tendances 2027 deviennent des champs](docs/illustrations/05-tendances-2027.svg)

![Pourquoi les agents longue durée ont besoin de garde-fous](docs/illustrations/04-fiabilite-longue-duree.svg)

## Structure du dépôt

```
spec/
  platon.profile.v1.md      Spécification des champs
  autonomie.md              Exigences par niveau d'autonomie
  tendances-2027.md         Correspondance tendances → champs
schema/
  platon.profile.v1.schema.json   Schéma JSON du bloc platon:
checklist/
  platon-60-questions.md    Les 60 questions PLATON → champ ou registre
docs/illustrations/       Schémas SVG du README
tools/
  platon_validate.py        Validateur + génération de la fiche PLATON
exemples/
  agent-relance-factures/   Agent PME de niveau 3, complet
```

## Démarrage rapide

```bash
pip install pyyaml
python3 tools/platon_validate.py exemples/agent-relance-factures
```

Le validateur lit chaque `AGENT.md` sous `.ai/agents/`, vérifie les champs exigés par le niveau d'autonomie et les règles conditionnelles, puis écrit une **fiche PLATON** (`FICHE-PLATON.md`) par agent : ce qui est déclaré, ce qui manque, ce qui reste une simple instruction.

## Limites assumées

- Ce profil est un **outil de gouvernance et d'audit**, pas une garantie de conformité légale. Il ne remplace ni un DPO, ni un juriste, ni une gestion des accès.
- Il hérite des limites de BASE : les mécanismes ne protègent que les actions qui passent par eux, et séparer instructions et données ne suffit pas contre l'injection de prompt.
- Le validateur de référence vérifie la **présence et la cohérence** des déclarations, pas leur véracité.
- Aucune mesure publiée de réduction des incidents à ce stade.

## Correspondances

- **BASE** (`base.resource.v1`) : le profil vit dans les ressources `agent` existantes.
- **ISO/IEC 42001** : les blocs PLATON alimentent naturellement les contrôles de l'annexe A (rôles et responsabilités, analyse d'impact, cycle de vie, données, information des parties intéressées, usage du système).
- **AI Act (UE)** et **nLPD (CH)** : champs `ai_act_role`, `risk_class`, `jurisdiction`, `personal_data`.

## Licence

Code (`tools/`, `schema/`) : Apache-2.0. Documentation, spécification et exemples : CC BY 4.0. Voir [`LICENSING.md`](LICENSING.md).

## Contribuer

Les issues et propositions sont bienvenues, en particulier : retours de terrain en PME, correspondances ISO 42001 détaillées, intégration aux mécanismes de BASE (routeur, serveur MCP, rejeu de scénarios).
