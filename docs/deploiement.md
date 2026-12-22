# Déployer Phylax

Quatre étapes, chacune utile seule : déclarer un agent, contrôler le dépôt automatiquement, brancher la porte dans votre code, puis exploiter.

## 1. Installer

Python 3.10 ou plus récent :

```bash
pip install git+https://github.com/otakuch/phylax@v0.7.0
phylax --version
```

Cette commande installe une version figée. Pour suivre le développement, retirez `@v0.7.0`.

Sans Python, avec Docker :

```bash
docker build -t phylax https://github.com/otakuch/phylax.git#v0.7.0
docker run --rm -v "$PWD:/workspace" phylax audit
```

Sous Linux, ajoutez `-u "$(id -u):$(id -g)"` pour les commandes qui écrivent (`init`, `validate`, `record`).

## 2. Déclarer un agent

Dans le dépôt de votre organisation :

```bash
phylax init relance-factures --level 3 --title "Agent de relance" --ci
```

La commande crée la fiche, la charte, le registre, le canvas, les évaluations et le journal, selon le niveau. Elle ne remplace jamais un fichier existant.

Complétez les passages `À COMPLÉTER`, puis :

```bash
phylax validate
```

La validation échoue tant qu'une réponse manque. Quand tout est vert, le responsable nommé passe la fiche de `status: draft` à `status: active`.

## 3. Contrôler à chaque modification

L'option `--ci` a créé `.github/workflows/phylax.yml`. À chaque push, et chaque lundi, GitHub lance `phylax audit`. Sur un autre outil d'intégration continue, deux lignes suffisent :

```bash
pip install git+https://github.com/otakuch/phylax@v0.7.0
phylax audit
```

`phylax audit` renvoie 0 si tout est conforme. Avec `--strict`, un avertissement sur une fiche fait aussi échouer le contrôle.

## 4. Brancher la porte

C'est l'étape qui transforme une déclaration en mécanisme. L'agent ne doit jamais tenir l'outil réel : il appelle une fonction qui passe d'abord la porte.

```python
from phylax import gate

def relancer(dossier, destinataire, texte):
    verdict = gate("/chemin/du/depot", "relance-factures", dossier)
    if not verdict.allowed:
        raise PermissionError(verdict.errors or dossier["outcome"])
    return envoyer_email(destinataire, texte)
```

Exemple complet et exécutable : [`exemples/integration-python/harnais.py`](https://github.com/otakuch/phylax/blob/main/exemples/integration-python/harnais.py).

Depuis un autre langage, appelez la commande et lisez son code de sortie :

```bash
phylax record --agent relance-factures dossier.json
```

| Code | Signification | Votre code doit |
|---|---|---|
| 0 | consigné, autorisé | exécuter |
| 3 | consigné : proposé, refusé ou escaladé | ne pas exécuter, prévenir un humain |
| 1 | refusé : dossier à corriger, rien n'est consigné | ne pas exécuter, renvoyer les erreurs à l'agent |
| 4 | refusé pour un motif de fond | ne pas exécuter, ne pas réessayer, prévenir un humain |
| 2 | erreur d'usage ou de configuration | ne pas exécuter |

### Aller jusqu'à la boucle de vérification

`run_loop` enchaîne la correction du dossier, la porte, l'action et la vérification de son effet :

```python
from phylax import run_loop

resultat = run_loop(
    "/chemin/du/depot", "relance-factures",
    propose=demander_dossier_au_modele,   # reçoit la liste des erreurs, vide au premier essai
    execute=envoyer,                      # appelée une seule fois
    verify=relire_boite_envoi,            # rend (True ou False, preuve)
)
if resultat.needs_human:
    prevenir_responsable(resultat)
```

Sans Python, consignez le constat avec `phylax confirm <decision> --status confirmed --evidence "..."`. Règles et statuts : [`spec/boucle-verification.md`](../spec/boucle-verification.md).

### Ce que la porte ne fait pas

- Elle ne vérifie pas que l'action exécutée est celle du dossier : construisez l'appel à partir du dossier, pas du texte du modèle.
- Elle vérifie qu'une approbation est référencée, pas qu'elle est vraie : c'est votre système de validation qui doit la fournir, pas l'agent.
- Elle ne remplace pas les droits du compte de service. Limitez-les au strict nécessaire.

## 5. Installer les skills

Pour qu'un assistant sache déclarer, consigner, interroger et auditer :

```bash
phylax skills
```

Les skills sont copiées dans `.claude/skills`. Détails : [`skills/`](../skills/README.md).

## 6. Exploiter

| Quand | Quoi | Commande |
|---|---|---|
| Urgence | passer la fiche à `status: suspended` : la porte refuse tout | |
| Écart constaté | traiter le cas, puis le clore à son nom | `phylax confirm <decision> --status resolved --by <nom> --evidence <preuve>` |
| Chaque jour | copier la dernière empreinte du journal hors de portée de l'agent | `phylax verify` |
| Réclamation | expliquer la décision | `phylax explain <decision>` |
| Chaque mois | interroger l'agent sur ses décisions | `phylax challenge` |
| À la date de revue | relire fiche, canvas et registre | `phylax validate` |

Le journal peut contenir des données personnelles. Placez-le dans un stockage à accès restreint, fixez sa durée de conservation (`transparency.trace.retention_days`) et ne le publiez pas dans un dépôt public. Phylax ne purge rien : supprimer les premières lignes romprait la chaîne. Ouvrez plutôt un nouveau journal par période, en changeant `challenge.decision_log`, et supprimez l'ancien fichier entier à l'échéance.

## Problèmes fréquents

| Message | Cause |
|---|---|
| `reste à compléter` | un passage `À COMPLÉTER` subsiste |
| `Agent non actif` | la fiche n'est pas en `status: active` |
| `Journal altéré, écriture refusée` | une ligne a été modifiée ou ajoutée à la main ; traitez-le comme un incident |
| `Écart non traité` | une action précédente n'a pas eu l'effet prévu ; un humain doit la clore |
| `Journal verrouillé` | une écriture a été interrompue ; supprimez le fichier `.lock` indiqué si aucun agent n'écrit |
