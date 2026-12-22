# La boucle de vérification

Statut : brouillon v0.7.

La porte contrôle ce que l'agent **dit vouloir faire**. La boucle ajoute la question suivante : **est-ce bien ce qui s'est passé ?**

![La boucle de vérification](../docs/illustrations/08-boucle-verification.svg)

## Les quatre temps

1. **Proposer** : l'agent rédige un dossier `platon.decision.v1`.
2. **Contrôler** : la porte l'accepte, ou renvoie des erreurs à corriger.
3. **Agir** : l'action est exécutée, une seule fois.
4. **Vérifier** : l'effet réel est relu à la source, puis consigné.

## Deux sortes de refus

| Refus | Exemples | Suite |
|---|---|---|
| **À corriger** | source oubliée, explication trop courte, rubrique vide | l'agent corrige, dans la limite de `max_attempts` |
| **Motif de fond** | ligne rouge, instruction venue des données, action hors périmètre, approbation manquante, agent suspendu, journal altéré, écart non traité | arrêt immédiat, un humain est prévenu |

## Trois règles

Une boucle mal conçue apprend à l'agent à satisfaire le contrôle plutôt qu'à bien agir. D'où trois règles :

1. **Un motif de fond ne se réessaie pas.** Reformuler ne rend pas une action permise.
2. **La rédaction peut changer, pas les faits.** L'action, sa cible, l'origine de l'instruction, le mandat, la ligne rouge et l'approbation sont figés dès qu'ils sont déclarés. S'ils changent, la boucle s'arrête.
3. **L'action n'est jamais relancée automatiquement.** Une erreur réseau ne prouve pas que l'e-mail n'est pas parti.

## Le constat `platon.verification.v1`

Il s'ajoute au même journal chaîné que les dossiers.

| `status` | Sens | Conséquence |
|---|---|---|
| `confirmed` | l'effet correspond au dossier | la boucle continue |
| `mismatch` | l'effet ne correspond pas | **toute nouvelle action est bloquée** |
| `unverified` | l'effet n'a pas pu être vérifié | un humain regarde ; l'audit échoue si la vérification est obligatoire |
| `resolved` | un humain a traité l'écart, à son nom | l'agent peut reprendre |
| `abandoned` | la demande n'a pas passé la porte | trace conservée, rien n'a été exécuté |

Chaque constat porte une `evidence` : la preuve relue, pas l'avis de l'agent.

## Déclarer la boucle

```yaml
platon:
  runtime:
    verification_loop:
      max_attempts: 3          # 1 à 10
      after_action: required   # ou optional
```

Avec `required`, `phylax audit` échoue si une action exécutée n'a pas de constat. Le code appelant peut réduire le nombre d'essais, pas l'augmenter.

## Bien vérifier

- **Relire la source** : la boîte d'envoi, l'enregistrement, le solde. Le « succès » renvoyé par l'outil ne suffit pas.
- **Vérifier par du code** quand c'est possible. Si un modèle s'en charge, prenez-en un autre que celui qui a agi.

## Limites

- La boucle vaut ce que vaut votre fonction de vérification.
- `phylax confirm --by` enregistre un nom, il n'authentifie personne. Réservez cette commande aux humains par les droits d'accès.
- Un écart bloque les actions suivantes, il n'annule pas celles déjà faites. Le plan de retour arrière (`A.rollback`) reste à exécuter.
- Si le programme s'arrête entre l'action et la vérification, le constat manque : c'est l'audit qui le révèle.
