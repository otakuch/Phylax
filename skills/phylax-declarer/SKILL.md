---
name: phylax-declarer
description: Déclare un agent IA au format Phylax (cadre P.L.A.T.O.N.). À utiliser pour créer ou compléter une fiche AGENT.md, choisir un niveau d'autonomie, remplir un canvas PLATON ou préparer la mise en service d'un agent.
---

# Déclarer un agent

Objectif : une fiche `AGENT.md` que `phylax validate` accepte, et dont chaque réponse vient d'une personne de l'organisation.

## Avant de commencer

Vérifie que la commande existe : `phylax --version`. Sinon, propose de l'installer : `pip install git+https://github.com/otakuch/phylax@v0.7.0`.

## 1. Fixer le niveau d'autonomie

Demande ce que l'agent fait réellement, puis retiens le niveau le plus élevé qui s'applique :

| Niveau | L'agent… |
|---|---|
| 0 | répond, n'agit pas |
| 1 | suggère, un humain exécute |
| 2 | exécute après validation de chaque action |
| 3 | agit seul dans un périmètre borné |
| 4 | agit seul longtemps, ou délègue à d'autres agents |

En cas de doute entre deux niveaux, prends le plus élevé et dis pourquoi.

## 2. Créer les fichiers

```bash
phylax init <identifiant> --level <0-4> --title "<titre>"
```

La commande ne remplace aucun fichier existant.

## 3. Compléter avec la personne

Parcours les passages `À COMPLÉTER`, pilier par pilier, trois ou quatre questions à la fois. Commence par ceux qui engagent l'organisation :

- **A** : qui est responsable, qui peut arrêter l'agent, quelles actions exigent une validation ;
- **P** : ce que l'agent ne doit jamais faire ;
- **L** : données personnelles, base légale, classe de risque ;
- puis **T**, **O**, **N** et les blocs techniques.

Dans le canvas, chaque réponse se termine par un renvoi `→` vers le champ ou le fichier qui la rend vérifiable.

## 4. Valider

```bash
phylax validate --agent <identifiant>
```

Corrige les erreurs et présente les avertissements tels quels.

## Règles

- N'invente jamais un responsable, une base légale, une classe de risque, une certification ou une preuve. Sans réponse, laisse `À COMPLÉTER`.
- La classe de risque et la base légale sont à confirmer par un juriste ou un DPO : dis-le.
- Ne baisse pas le niveau d'autonomie pour faire disparaître une erreur.
- Laisse `status: draft`. Le passage à `active` autorise l'agent à agir : c'est la décision du responsable nommé.
