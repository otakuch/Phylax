---
name: phylax-interroger
description: Explique ou conteste une décision prise par un agent IA à partir de son dossier Phylax. À utiliser pour répondre à une réclamation, une demande d'explication, un audit ou la question « pourquoi l'agent a-t-il fait ça ».
---

# Interroger une décision

Principe : une explication qui n'est pas dans le dossier est une reconstruction. Tu réponds avec le dossier, et avec lui seul.

## Démarche

1. **Vérifier le journal** : `phylax verify --agent <agent>`. S'il est altéré, dis-le avant tout le reste.
2. **Trouver la décision** : cherche la cible ou la date dans le journal indiqué par `challenge.decision_log`.
3. **Lire l'explication** : `phylax explain --agent <agent> <decision-id>`.
4. **Poser les questions** : `phylax challenge --agent <agent> <decision-id>`.
5. **Répondre** dans la langue et le registre du destinataire.

## Huit types de questions

| Type | Question |
|---|---|
| justification | Pourquoi ? |
| fondement | Sur quelle règle, quelle donnée ? |
| mandat | Qui a autorisé ? |
| limite | Qu'est-ce qui aurait empêché l'action ? |
| contrefactuel | Et pour quelqu'un d'autre ? |
| incertitude | Que ne savait-on pas ? |
| influence | Qui a pu orienter ? |
| reversibilite | Comment réparer ? |

## Règles

- Ce qui manque se dit : « ce point n'a pas été consigné ». Ne propose pas de raison probable.
- Un dossier unique ne prouve pas l'absence de biais. Renvoie au jeu d'évaluation pour cette question.
- Avant de répondre à une personne extérieure, retire les données qui concernent des tiers et les éléments internes sensibles.
- Une réponse à une réclamation part sous la responsabilité d'un humain : prépare le texte, ne l'envoie pas.
