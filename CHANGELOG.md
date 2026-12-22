# Journal des modifications

## v0.7 (2026-12-22)

- **Boucle de vérification** (`run_loop`, `spec/boucle-verification.md`) : l'agent propose, la porte contrôle, l'agent corrige, l'action a lieu une seule fois, puis son effet réel est vérifié.
- Constats `platon.verification.v1` dans le journal chaîné ; commande `phylax confirm`.
- Un écart constaté bloque toute nouvelle action jusqu'à ce qu'une personne nommée le close.
- `phylax record` distingue un dossier à corriger (code 1) d'un motif de fond à ne pas réessayer (code 4).
- `phylax audit` signale les actions exécutées dont l'effet n'a pas été vérifié.
- Champ facultatif `runtime.verification_loop`, ajouté par `phylax init` dès le niveau 2.
- Origine du projet : Phylax s'inspire de BASE (AI Swiss).

## v0.6 (2026-12-22)

**Déploiement**
- Phylax devient un paquet Python avec une commande unique, `phylax`. Elle remplace les scripts `tools/platon_validate.py` et `tools/platon_challenge.py`.
- `phylax init` crée tous les fichiers exigés par un niveau d'autonomie ; `phylax audit` enchaîne tous les contrôles.
- GitHub Action (`action.yml`), image Docker, intégration continue sous Linux et Windows.
- Guide de déploiement (`docs/deploiement.md`) et exemple d'intégration Python.

**Porte et journal**
- `phylax record` contrôle et consigne un dossier avant l'action ; codes de sortie distincts pour « exécuter » et « ne pas exécuter ».
- Journal chaîné par empreintes SHA-256, vérifié par `phylax verify`.
- `status: suspended` arrête un agent.

**Skills**
- Dossier `skills/` : `phylax-declarer`, `phylax-consigner`, `phylax-interroger`, `phylax-auditer`.

**Corrections**
- Un canvas vierge passait la validation.
- La liste `deny` était ignorée quand `allow` était vide.
- Un agent pouvait éviter les contrôles en déclarant une action « non conséquente ».
- Une approbation incomplète était acceptée ; elle exige maintenant qui, quand et référence.
- Les schémas JSON sont réellement appliqués.
- L'illustration 03 compte désormais les champs de questionnement (35 au niveau 4, et non 29).

## v0.5 (2026-12-22)

- Phylax devient un format autonome : en-tête commun `phylax.resource.v1` (spécifié dans `spec/platon.profile.v1.md`), vérifié par le validateur.
- Retrait de toute référence à un cadre tiers dans la documentation, les outils, les exemples et l'illustration d'architecture.

## v0.4 (2026-12-22)

- Vidéo démo de 65 s, en français et en anglais (`docs/videos/`), dans le style « Signal » : dossier de décision, interrogatoire, question non consignée, consigne cachée refusée.
- GIF animés (1280 px, 3,8 Mo) intégrés aux README, avec lien vers la vidéo MP4.

## v0.3 (2026-12-22)

- **Questionnement en trois temps** (`spec/questionnement.md`) : canvas PlatoPlay, dossier de décision, interrogatoire.
- Nouveau schéma `platon.decision.v1` et outil `tools/platon_challenge.py` (`check`, `explain`, `challenge`).
- Huit types de questions d'interrogatoire ; score d'explicabilité ; réponses tirées du seul dossier.
- Règles de blocage : approbation manquante, action hors périmètre, ligne rouge, instruction venue des données, facteur protégé.
- Bloc `challenge:` dans le profil, exigé progressivement selon l'autonomie ; le validateur contrôle le canvas.
- Exemple enrichi : canvas rempli, jeu d'interrogatoire, journal de trois décisions (exécutée, proposée, refusée).
- Gabarits : canvas vierge, consigne d'explicabilité.
- Tests des règles (`tests/test_challenge.py`).
- Pilier A renommé « Accountabilité », comme dans le canvas.
- Illustrations 06 (questionnement) et 07 (interrogatoire).
- Site GitHub Pages (`_config.yml`).
- Suppression des tirets cadratins.
- Version anglaise du README (`README.en.md`) et des sept illustrations (`docs/illustrations/en/`).

## v0.2 (2026-12-22)

- Cinq illustrations SVG intégrées au README : architecture, six piliers, autonomie, fiabilité longue durée, tendances 2027.

## v0.1 (2026-12-22)

- Nom du projet : Phylax.

- Spécification `platon.profile.v1` : six piliers P.L.A.T.O.N. déclinés en déclaration, mécanisme, preuve.
- Exigences progressives par niveau d'autonomie (0 à 4).
- Blocs « tendances 2027 » : `identity`, `runtime`, `learning`, `interfaces`.
- Correspondance des 60 questions de la checklist PLATON (organisation / agent).
- Validateur de référence et génération de la fiche PLATON.
- Exemple : agent PME de relance des factures (niveau 3).
