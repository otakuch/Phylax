---
name: phylax-auditer
description: Audite les agents IA d'un dépôt au format Phylax et rédige un rapport de constats. À utiliser pour une revue périodique, une préparation d'audit ISO 42001 ou AI Act, une mise en production ou un retour d'incident.
---

# Auditer les agents

## 1. Contrôle automatique

```bash
phylax audit
```

La commande n'écrit rien. Elle contrôle les fiches, l'intégrité du journal, les dossiers, la vérification après l'action et l'interrogatoire. Note la dernière empreinte de chaque journal et compare-la à celle de l'audit précédent : si l'ancienne empreinte a disparu du journal, des dossiers ont été retirés.

## 2. Ce que l'outil ne voit pas

L'outil vérifie que les déclarations existent et concordent, pas qu'elles sont vraies. Cherche une preuve pour chacun de ces points :

- [ ] Le responsable nommé existe, est en poste et sait qu'il est responsable.
- [ ] L'arrêt d'urgence a été testé, avec une date.
- [ ] Les actions `required` sont bloquées par le code, pas seulement par le prompt.
- [ ] Les permissions réelles du compte de service correspondent à `identity.scopes`.
- [ ] Le journal d'actions du système et les dossiers de décision ont le même nombre d'actions.
- [ ] Les scénarios de refus et les cas jumeaux ont été rejoués sur la version en service.
- [ ] Les approbations citées se retrouvent dans le système d'origine.
- [ ] Les écarts clos l'ont été par une vraie personne, avec une preuve.
- [ ] Les demandes abandonnées avant l'action ne révèlent pas un problème récurrent.
- [ ] Le niveau d'autonomie déclaré correspond à l'usage réel.

## 3. Rapport

Un constat par écart, du plus grave au moins grave :

| Constat | Preuve | Pilier | Gravité | Action, responsable, échéance |
|---|---|---|---|---|

- **Majeur** : action sans dossier, journal altéré, porte humaine contournée, base légale absente.
- **Mineur** : déclaration incomplète ou revue dépassée, sans effet constaté.
- **Observation** : piste d'amélioration.

Termine par ce qui n'a pas pu être vérifié, et pourquoi.

## 4. Boucler

Une fois les corrections faites par leurs responsables, relance `phylax audit` et revérifie chaque constat à la source. Un constat n'est clos que sur preuve, jamais sur déclaration.

## Règles

- N'écris « conforme » que pour ce qui a été vérifié, et précise toujours : conforme au profil PLATON. Ce n'est pas une conformité légale.
- Ne corrige pas les fiches pendant l'audit : constate, puis propose.
