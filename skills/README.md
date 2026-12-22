# Skills Phylax

Quatre skills au format ouvert `SKILL.md`, utilisables par Claude et par les assistants qui lisent ce format.

| Skill | Quand l'utiliser |
|---|---|
| [`phylax-declarer`](phylax-declarer/SKILL.md) | Créer ou compléter la fiche d'un agent |
| [`phylax-consigner`](phylax-consigner/SKILL.md) | Écrire un dossier et passer la porte avant d'agir |
| [`phylax-interroger`](phylax-interroger/SKILL.md) | Expliquer ou contester une décision |
| [`phylax-auditer`](phylax-auditer/SKILL.md) | Revue périodique et rapport de constats |

## Installer

Dans le projet où travaille l'assistant :

```bash
phylax skills                    # copie dans .claude/skills
phylax skills autre/dossier      # copie ailleurs
phylax skills --force            # remplace les versions déjà installées
```

Sans la commande `phylax`, copiez les dossiers à la main. Pour l'application Claude, compressez un dossier de skill en ZIP et importez-le dans vos skills.

Une skill est une **consigne** : elle guide l'assistant, elle ne le contraint pas. La garantie vient de la porte `phylax record`, appelée par votre code.
