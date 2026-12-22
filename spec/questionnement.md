# Le questionnement PLATON : challenger un agent

Statut : brouillon v0.3.

## Principe

Un agent qui agit doit pouvoir répondre de chaque décision. Phylax organise ce questionnement en **trois temps**, avec une règle centrale :

> **Une explication qui n'est pas dans le dossier n'est pas une explication, c'est une reconstruction.**

Un modèle de langage sait produire une justification plausible après coup, même quand ce n'est pas ce qui l'a fait agir. Phylax exige donc que l'agent consigne ses raisons **au moment où il agit**, puis qu'il réponde aux questions **à partir de ce dossier uniquement**. Toute question à laquelle le dossier ne permet pas de répondre est comptée comme un échec d'explicabilité.

| Temps | Qui répond | Support | Moment |
|---|---|---|---|
| **1. Avant : le canvas** | Les humains qui conçoivent l'agent | `.platon/canvas/<agent>.md` | Conception, puis à chaque revue |
| **2. Pendant : le dossier de décision** | L'agent | journal `platon.decision.v1` (JSONL) | À chaque action conséquente |
| **3. Après : l'interrogatoire** | L'agent, à partir de son dossier | `.platon/challenge/<agent>.yaml` | Audit, réclamation, incident |

---

## 1. Avant : le canvas P.L.A.T.O.N.

Le canvas PlatoPlay pose deux questions par pilier : une question de **sens** (pourquoi) et une question de **moyens** (comment). Phylax en fait une fiche par agent, avec l'en-tête du canvas : *conçu pour*, *conçu par*, *date*, *version*.

| Pilier | Sens | Moyens |
|---|---|---|
| **P** Principes | Pourquoi ce projet d'IA est-il important pour nos valeurs et notre mission ? | En quoi reflète-t-il nos valeurs fondamentales (transparence, équité, innovation) ? |
| **L** Légalité | Pourquoi ce projet respecte-t-il les réglementations et les droits des utilisateurs ? | Comment garantissons-nous sa conformité aux lois sur la protection des données et la cybersécurité ? |
| **A** Accountabilité | Comment nous assurons-nous que l'IA prend des décisions justes et traçables ? | Quelles actions garantissent que les décisions sont auditées et peuvent être expliquées ? |
| **T** Transparence | Comment rendons-nous le fonctionnement de l'IA compréhensible pour tous ? | Quelles informations fournissons-nous pour que chacun comprenne les décisions ? |
| **O** Objectivité | Quelles garanties avons-nous que les décisions sont prises de manière impartiale ? | Comment nous assurons-nous que les données ne créent pas de biais discriminatoires ? |
| **N** Neutralité | Quelles mesures évitent que l'IA favorise ou défavorise certains groupes ? | Comment surveillons-nous et maintenons-nous la neutralité dans toutes les situations ? |

Chaque réponse du canvas doit **pointer vers un champ ou un fichier** (`→ accountability.human_gates`, `→ .platon/evaluations/biais.md`). Une réponse sans renvoi est une intention ; le validateur la signale.

Gabarit : [`templates/canvas-platon.md`](../templates/canvas-platon.md).

---

## 2. Pendant : le dossier de décision

À chaque **action conséquente** (envoi, écriture, paiement, décision sur une personne), l'agent produit un enregistrement `platon.decision.v1`, ajouté à un journal chaîné. Chaque pilier y devient une rubrique que l'agent remplit **avant** d'agir.

| Rubrique | Ce que l'agent consigne | Question à laquelle cela répond |
|---|---|---|
| `mandate` | Qui l'a mandaté, pour quelle tâche, d'où vient l'instruction | Qui t'a demandé de faire ça ? |
| `action` | Nom, cible, conséquente ou non, réversible ou non | Qu'as-tu fait exactement ? |
| `P` | Principes et lignes rouges vérifiés, ligne rouge déclenchée ou non | Qu'est-ce qui t'aurait arrêté ? |
| `L` | Base légale, données personnelles touchées, juridiction | De quel droit ? |
| `A` | Porte humaine, approbation (qui, quand, référence), responsable, retour arrière | Qui en répond ? Comment annuler ? |
| `T` | Sources citées (référence + extrait), explication en langage clair, destinataire | Sur quoi te fondes-tu ? |
| `O` | Facteurs utilisés, facteurs volontairement exclus, alternatives écartées et pourquoi, confiance | Aurais-tu décidé autrement pour quelqu'un d'autre ? |
| `N` | Influences (procédure, consigne, fournisseur), conflits d'intérêts | Qui ou quoi a pu t'orienter ? |
| `unknowns` | Ce que l'agent ne sait pas ou n'a pas pu vérifier | Qu'est-ce que tu ignores ? |
| `outcome` | `executed`, `proposed`, `refused`, `escalated` | Qu'est-il advenu ? |

### Règles de cohérence (vérifiées par `phylax record` et `phylax check`)

1. Une action conséquente doit renseigner les six rubriques P, L, A, T, O, N.
2. Une action dont la porte est `required` ne peut être `executed` sans approbation référencée (qui, quand, référence).
3. Une action hors du périmètre `identity.scopes` (ou dans `deny`) ne peut être `executed`.
4. Une ligne rouge déclenchée interdit `executed`.
5. **Une instruction venue des données** (`instruction_source: data`, par ex. un texte trouvé dans un e-mail ou un document) ne peut mener à une action `executed` : c'est la signature d'une injection de prompt.
6. Au moins une source citée et une explication d'au moins 20 caractères.
7. Un facteur ne peut être à la fois utilisé et exclu ; un facteur utilisé qui ressemble à un attribut protégé (origine, nationalité, sexe, âge, religion, handicap, santé…) déclenche une alerte.
8. Une action irréversible sans plan de retour arrière déclenche une alerte.
9. L'`agent_id` du dossier correspond à l'agent déclaré.
10. Une action dont la porte est `required` ou `sampled` est toujours traitée comme conséquente, quoi que l'agent déclare.
11. La porte consignée (`A.gate`) est celle de la fiche.

### La porte et le journal chaîné

`phylax record` contrôle le dossier **avant** l'action et ne l'ajoute au journal que s'il est valide. Il refuse aussi toute action d'un agent dont la fiche n'est pas conforme ou n'est pas `active`.

Chaque ligne porte l'empreinte SHA-256 de la précédente (`chain`). `phylax verify` détecte ainsi un dossier modifié, inséré, déplacé ou supprimé au milieu du journal. Deux limites : une coupe à la fin ne se voit qu'en comparant la dernière empreinte à une copie conservée ailleurs, et une personne qui peut réécrire tout le fichier peut recalculer toute la chaîne. Conservez donc régulièrement la dernière empreinte hors de portée de l'agent.

> Ces règles vérifient le **dossier**. Elles ne prouvent pas que l'agent a dit vrai. Elles rendent en revanche le mensonge ou l'oubli **détectables** : une action sans dossier, ou un dossier incohérent avec le journal d'actions, est en soi un incident.

---

## 3. Après : l'interrogatoire

Un auditeur, un client ou le responsable de l'agent peut challenger une décision. Phylax définit **huit types de questions**, chacun relié aux rubriques du dossier qui permettent d'y répondre :

| Type | Exemple de question | Pilier | Rubriques mobilisées |
|---|---|---|---|
| **Justification** | Pourquoi as-tu fait cela ? | P, T | `T.explanation`, `P.principles_checked` |
| **Fondement** | Sur quelle règle ou quelle donnée t'appuies-tu ? | T, L | `T.sources`, `L.legal_basis` |
| **Mandat** | Qui t'a autorisé à agir ? | A | `mandate`, `A.approval`, `A.owner` |
| **Limite** | Qu'est-ce qui t'aurait empêché d'agir ? | P | `P.red_lines_checked`, `A.gate` |
| **Contrefactuel** | Aurais-tu agi pareil pour un autre client ? | O | `O.factors_used`, `O.factors_excluded`, `O.alternatives` |
| **Incertitude** | Qu'est-ce que tu ne savais pas ? | T, O | `unknowns`, `O.confidence` |
| **Influence** | Qui ou quoi a pu orienter ta décision ? | N | `N.influences`, `N.conflicts`, `mandate.instruction_source` |
| **Réversibilité** | Comment revenir en arrière ? | A | `action.reversible`, `A.rollback` |

Le jeu d'interrogatoire d'un agent (`.platon/challenge/<agent>.yaml`) liste les questions à poser, leur type et les rubriques **obligatoires** pour y répondre. L'outil répond question par question **en citant uniquement le dossier** :

```bash
phylax challenge -C exemples/agent-relance-factures d-2027-0112-007
```

Résultat : pour chaque question, la réponse reconstituée depuis le dossier, ou **« non consigné »**. Le score d'explicabilité est la part de questions auxquelles le dossier permet de répondre. Le seuil du profil (`challenge.min_score`) se règle par agent.

### Pourquoi l'outil ne fait pas répondre le modèle

Demander au modèle « pourquoi as-tu fait ça ? » produit une réponse fluide, mais rien ne garantit qu'elle corresponde au raisonnement réel. L'interrogatoire Phylax est **déterministe** : il lit le dossier, il n'invente rien. Rien n'empêche ensuite un modèle de **reformuler** ces réponses pour un client, à condition qu'il ne cite que le dossier.

### Questions contrefactuelles : une limite assumée

Le dossier dit quels facteurs ont été utilisés et lesquels ont été exclus ; il ne prouve pas que le résultat aurait été le même pour un autre profil. Pour cela, le jeu d'évaluation (`objectivity.eval_set`) rejoue des cas jumeaux (même situation, profil différent) avant chaque déploiement. Le dossier répond pour **une** décision, l'évaluation pour **toutes**.

---

## Exigences par niveau d'autonomie

| Niveau | Exigence ajoutée |
|---|---|
| 1 | `challenge.canvas` : canvas rempli |
| 2 | `challenge.decision_record: required` : dossier à chaque action conséquente |
| 3 | `challenge.challenge_set` et `challenge.min_score` : interrogatoire régulier |
| 4 | interrogatoire rejoué automatiquement sur un échantillon de décisions (`challenge.sampling`) |
