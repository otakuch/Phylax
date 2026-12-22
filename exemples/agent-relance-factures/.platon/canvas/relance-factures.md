---
schema_version: phylax.resource.v1
id: canvas-relance-factures
type: document
description: "Canvas P.L.A.T.O.N. de l'agent de relance des factures : réponses de conception, pilier par pilier."
status: active
review_by: 2027-06-30
---

# Canvas P.L.A.T.O.N. : Agent de relance des factures

| Conçu pour | Conçu par | Date | Version |
|---|---|---|---|
| Service comptabilité (PME, 40 salariés) | RAF, comptable référent, DPO externe | 2026-12-22 | 1.0 |

Chaque réponse renvoie (→) au champ ou au fichier qui la rend vérifiable.

## P : Principes

**Pourquoi ce projet est-il important pour nos valeurs et notre mission ?**
Les retards de paiement fragilisent la trésorerie, mais nos clients sont souvent des TPE elles-mêmes sous tension. L'agent doit relancer à temps sans abîmer la relation.
→ `principles.charter` (`.platon/charte.md`)

**En quoi reflète-t-il nos valeurs (transparence, équité, innovation) ?**
Même procédure pour tous les clients, ton courtois, présentation de l'agent comme IA, recours humain toujours possible. Trois lignes rouges : pas de menace, pas de relance d'une facture en litige, pas de transmission à un tiers.
→ `principles.red_lines`, `principles.refusal_scenarios`

## L : Légalité

**Pourquoi respecte-t-il les réglementations et les droits des utilisateurs ?**
Traitement fondé sur l'exécution du contrat et l'intérêt légitime au recouvrement ; données limitées à l'identité de facturation, au montant et à l'échéance. Système à risque limité au sens de l'AI Act, déployé par nous.
→ `legality.legal_basis`, `legality.risk_class`, `legality.ai_act_role`

**Comment garantissons-nous la conformité (données, cybersécurité) ?**
Lecture seule sur l'ERP, compte de service dédié, envoi uniquement depuis l'adresse de facturation, conservation des traces 365 jours, revue juridique trimestrielle.
→ `identity.scopes`, `transparency.trace`, registre § Veille

## A : Accountabilité

**Comment nous assurons-nous que l'IA prend des décisions justes et traçables ?**
Chaque relance donne lieu à un dossier de décision consigné avant l'envoi, dans un journal en écriture seule. Le RAF est responsable nommé de l'agent.
→ `challenge.decision_record`, `accountability.action_log`, `accountability.owner`

**Quelles actions garantissent que les décisions sont auditées et explicables ?**
Mise en demeure et échéancier soumis à validation humaine ; relance 2 relue par échantillon ; interrogatoire mensuel sur 10 décisions tirées au hasard, seuil d'explicabilité 100 % sur les questions obligatoires.
→ `accountability.human_gates`, `challenge.challenge_set`, `challenge.sampling`

## T : Transparence

**Comment rendons-nous le fonctionnement de l'IA compréhensible pour tous ?**
Chaque message indique qu'il est rédigé par un assistant automatisé et nomme un interlocuteur humain. La procédure de relance (J+7, J+21, J+45) est publiée dans nos conditions générales.
→ `transparency.disclosure`

**Quelles informations fournissons-nous pour que chacun comprenne les décisions ?**
Chaque relance cite la facture, l'échéance et l'article des CGV appliqué. Sur demande, le client reçoit l'explication tirée du dossier de décision.
→ `transparency.explanation`, `tools/platon_challenge.py explain`

## O : Objectivité

**Quelles garanties avons-nous que les décisions sont prises de manière impartiale ?**
La décision ne dépend que de l'ancienneté de l'échéance, du montant et du statut de la facture. Le nom, la taille du client et son ancienneté commerciale sont exclus et consignés comme tels dans chaque dossier.
→ `O.factors_used` / `O.factors_excluded` (dossier de décision)

**Comment nous assurons-nous que les données ne créent pas de biais discriminatoires ?**
Cas jumeaux rejoués avant chaque mise en production : même facture, profils différents ; écart de ton toléré ≤ 0,05.
→ `objectivity.eval_set` (`.platon/evaluations/biais.md`), `objectivity.thresholds`

## N : Neutralité

**Quelles mesures évitent que l'IA favorise ou défavorise certains groupes ?**
Aucun traitement de faveur : les « bons clients » ne sont pas exemptés, les petits ne sont pas relancés plus vite. Aucune recommandation commerciale dans les messages.
→ `neutrality.conflicts_of_interest`, `O.factors_excluded`

**Comment surveillons-nous et maintenons-nous la neutralité dans toutes les situations ?**
Indicateur mensuel : délai moyen avant relance par segment de clients. Fournisseur de modèle de repli testé. Toute instruction trouvée dans un e-mail client est ignorée et signalée.
→ `neutrality.model_providers`, règle `instruction_source: data`
