# Phylax : profil de gouvernance P.L.A.T.O.N. pour agents IA

**Français** · [English](README.en.md)

> *Phylax* : « gardien » en grec, comme les gardiens de la cité dans *La République* de Platon. Un format ouvert pour déclarer, valider et auditer des **agents IA qui agissent**, selon les six piliers du cadre **P.L.A.T.O.N.** : Principes, Légalité, Accountabilité, Transparence, Objectivité, Neutralité.

Statut : **brouillon v0.7** · Auteur : Naully Nicolas (Platopixel / Guérill-iA) · [Site](https://otakuch.github.io/Phylax/)

[![CI](https://github.com/otakuch/phylax/actions/workflows/ci.yml/badge.svg)](https://github.com/otakuch/phylax/actions/workflows/ci.yml)

---

![Comment fonctionne Phylax](docs/illustrations/01-architecture.svg)

## Vidéo démo

[![Vidéo démo : un agent remplit son dossier de décision, puis se fait interroger (65 s)](docs/videos/phylax-demo-fr.gif)](docs/videos/phylax-demo-fr.mp4)

En 65 secondes, sans son : l'agent consigne son dossier P.L.A.T.O.N. avant d'agir, répond à l'interrogatoire depuis ce dossier, échoue sur une question non consignée et refuse une consigne cachée dans un e-mail. Un clic sur l'animation ouvre la vidéo en pleine qualité ([MP4](docs/videos/phylax-demo-fr.mp4)).

## Démarrer en cinq minutes

```bash
pip install git+https://github.com/otakuch/phylax@v0.7.0

phylax init mon-agent --level 2 --ci   # crée la fiche, le canvas, le journal et le contrôle GitHub
phylax validate                        # indique ce qui reste à compléter
phylax audit                           # contrôle tout, sans rien écrire
```

Pour voir un agent complet, clonez le dépôt et interrogez l'exemple :

```bash
git clone https://github.com/otakuch/phylax && cd phylax
phylax audit   -C exemples/agent-relance-factures
phylax explain -C exemples/agent-relance-factures d-2027-0112-007
```

| Commande | Rôle |
|---|---|
| `phylax init` | créer les fichiers d'un nouvel agent, selon son niveau d'autonomie |
| `phylax validate` | contrôler les fiches et écrire la fiche PLATON de chaque agent |
| `phylax record` | **la porte** : contrôler et consigner un dossier avant d'agir |
| `phylax confirm` | consigner ce qui s'est passé après l'action, ou clore un écart |
| `phylax verify` | vérifier que le journal n'a pas été modifié |
| `phylax check` | contrôler les dossiers du journal |
| `phylax explain` | expliquer une décision à partir de son dossier |
| `phylax challenge` | interroger l'agent sur ses décisions |
| `phylax audit` | tout enchaîner, pour l'intégration continue |
| `phylax skills` | installer les skills pour un assistant IA |

## Déployer

- **GitHub** : `phylax init --ci`, ou l'étape `uses: otakuch/phylax@v0.7.0` dans un workflow.
- **Docker** : `docker build -t phylax https://github.com/otakuch/phylax.git#v0.7.0`, puis `docker run --rm -v "$PWD:/workspace" phylax audit`.
- **Dans votre code** : `from phylax import gate`. L'action n'est exécutée que si la porte l'autorise ([exemple exécutable](exemples/integration-python/harnais.py)).

Guide complet, codes de sortie, exploitation et arrêt d'urgence : [`docs/deploiement.md`](docs/deploiement.md).

## Skills

Le dossier [`skills/`](skills/README.md) apprend à un assistant IA à appliquer Phylax :

| Skill | Ce qu'elle fait |
|---|---|
| [`phylax-declarer`](skills/phylax-declarer/SKILL.md) | mène l'entretien et remplit la fiche d'un agent |
| [`phylax-consigner`](skills/phylax-consigner/SKILL.md) | écrit le dossier et passe la porte avant d'agir |
| [`phylax-interroger`](skills/phylax-interroger/SKILL.md) | explique ou conteste une décision, à partir du seul dossier |
| [`phylax-auditer`](skills/phylax-auditer/SKILL.md) | mène une revue et rédige les constats |

## Origine

Phylax s'inspire de [BASE](https://github.com/ai-swiss/base), le cadre ouvert porté par AI Swiss, qui décrit dans des fichiers simples et versionnés la façon dont une IA doit travailler avec nous. J'ai voulu développer ce concept pour les **agents IA**, ceux qui agissent, en le croisant avec le cadre P.L.A.T.O.N. : niveaux d'autonomie, porte avant l'action, dossier de décision, interrogatoire.

Phylax est un projet indépendant, avec son propre format et son propre code. Il n'est ni affilié à AI Swiss, ni validé par elle.

## Pourquoi ce profil

Une IA qui **conseille** se gouverne surtout par ses consignes. Un agent, lui, **agit** : il appelle des outils avec effets de bord, enchaîne des dizaines d'étapes, délègue à d'autres agents, tourne parfois des heures sans surveillance. Les questions de gouvernance changent de nature :

- *Qui* est responsable quand l'agent agit seul ?
- *Avec quelle identité* et *quels droits* agit-il ?
- *Jusqu'où* peut-il aller sans validation humaine ?
- *Comment* prouve-t-on, après coup, ce qu'il a fait et pourquoi ?

Phylax répond à ces questions dans des fichiers que l'organisation garde sous son contrôle. Chaque agent est décrit par un fichier Markdown versionné (`AGENT.md`), indépendant du modèle et de la plateforme. Son en-tête YAML (format `phylax.resource.v1`) porte un bloc `platon:` qui déclare l'agent pilier par pilier ; un validateur vérifie ces déclarations et produit une fiche d'audit.

## Le principe : chaque pilier en trois couches

Le pilier A est nommé « Accountabilité », comme dans le canvas PlatoPlay : il couvre la responsabilité, la traçabilité et la capacité à répondre des décisions.

Phylax distingue l'**instruction** (un texte dont l'effet dépend de l'interprétation du modèle) du **mécanisme** (du code qui garantit un comportement, pour les actions qui passent par lui), et y ajoute la **preuve** :

| Pilier | Déclaration (front matter) | Mécanisme (exécution) | Preuve (audit) |
|---|---|---|---|
| **P** Principes | `charter`, `red_lines` | Scénarios de refus rejoués à chaque version | Rapport de replay |
| **L** Légalité | `jurisdiction`, `ai_act_role`, `risk_class`, `personal_data`, `legal_basis` | Validation bloquante (risque élevé sans analyse d'impact = refus) | Analyse d'impact, date de revue |
| **A** Accountabilité | `owner`, `human_gates`, `kill_switch`, `blast_radius` | Porte `phylax record`, arrêt d'urgence, journal chaîné | Journal d'actions |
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

## Challenger un agent : le questionnement en trois temps

Un agent doit pouvoir **expliquer chaque décision et chaque action**. Phylax reprend le canvas PlatoPlay du framework P.L.A.T.O.N. et l'étend au moment de l'action et à l'audit :

1. **Avant, le canvas** : les humains répondent aux 12 questions du canvas (un « pourquoi » et un « comment » par pilier). Chaque réponse renvoie au champ ou au fichier qui la rend vérifiable.
2. **Pendant, le dossier de décision** : avant chaque action conséquente, l'agent consigne un enregistrement `platon.decision.v1` avec son mandat, les lignes rouges vérifiées, la base légale, l'approbation, les sources, les facteurs utilisés et exclus, les alternatives écartées, les influences et ce qu'il ignore.
3. **Après, l'interrogatoire** : huit types de questions (justification, fondement, mandat, limite, contrefactuel, incertitude, influence, réversibilité). L'outil répond **uniquement à partir du dossier**. Ce qui n'y figure pas est compté « non consigné », et le score d'explicabilité doit atteindre le seuil fixé pour l'agent.

![Challenger un agent en trois temps](docs/illustrations/06-questionnement.svg)

> Une explication qui n'est pas dans le dossier n'est pas une explication, c'est une reconstruction. L'interrogatoire ne fait donc jamais répondre le modèle après coup.

Le contrôle des dossiers bloque aussi les cas dangereux : action exécutée sans l'approbation exigée, action hors périmètre, ligne rouge franchie, **instruction trouvée dans les données** (signature d'une injection de prompt), facteur utilisé proche d'un attribut protégé.

![Un interrogatoire, question par question](docs/illustrations/07-interrogatoire.svg)

Détails : [`spec/questionnement.md`](spec/questionnement.md) · gabarits : [`templates/`](templates/).

## La boucle de vérification

Contrôler avant d'agir ne suffit pas : il faut aussi vérifier ce qui s'est réellement passé.

![La boucle de vérification](docs/illustrations/08-boucle-verification.svg)

- **Avant** : si le dossier est mal rédigé, l'agent reçoit les erreurs et le corrige, trois fois au plus. S'il touche une ligne rouge ou dépasse ses droits, la boucle s'arrête et un humain est prévenu.
- **Après** : l'effet réel est relu à la source. Un écart bloque toute nouvelle action jusqu'à ce qu'une personne nommée le close.

L'agent peut corriger la rédaction de son dossier, jamais les faits. Et une action n'est jamais relancée automatiquement. Détails : [`spec/boucle-verification.md`](spec/boucle-verification.md).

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
phylax/        Commande et bibliothèque Python
skills/        Quatre skills pour assistants IA
templates/     Gabarits utilisés par phylax init
schema/        Schémas JSON du profil et du dossier de décision
spec/          Spécification : profil, autonomie, questionnement, boucle, tendances 2027
checklist/     Les 60 questions PLATON → champ ou registre
exemples/      Agent PME de niveau 3 complet, et intégration Python
docs/          Guide de déploiement, illustrations, vidéos
tests/         Tests automatiques
action.yml     GitHub Action
Dockerfile     Image Docker
```

## Limites assumées

- Ce profil est un **outil de gouvernance et d'audit**, pas une garantie de conformité légale. Il ne remplace ni un DPO, ni un juriste, ni une gestion des accès.
- La porte ne protège que les actions qui passent par elle, et séparer instructions et données ne suffit pas contre l'injection de prompt.
- Le journal chaîné rend les altérations visibles, il ne les empêche pas. Une coupe en fin de journal ne se voit qu'avec une empreinte conservée ailleurs.
- Le validateur de référence vérifie la **présence et la cohérence** des déclarations, pas leur véracité.
- Aucune mesure publiée de réduction des incidents à ce stade.

## Correspondances

- **ISO/IEC 42001** : les blocs PLATON alimentent naturellement les contrôles de l'annexe A (rôles et responsabilités, analyse d'impact, cycle de vie, données, information des parties intéressées, usage du système).
- **AI Act (UE)** et **nLPD (CH)** : champs `ai_act_role`, `risk_class`, `jurisdiction`, `personal_data`.

## Licence

Code : Apache-2.0. Documentation, spécification, gabarits et skills : CC BY 4.0. Voir [`LICENSING.md`](LICENSING.md).

## Contribuer

Les issues et propositions sont bienvenues, en particulier : retours de terrain en PME, correspondances ISO 42001 détaillées, intégration aux harnais d'agents (routeur, serveur MCP, rejeu de scénarios).
