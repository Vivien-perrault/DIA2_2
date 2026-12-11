# TD 3 – Rapport

Sous-groupe **DIA2_2**, séance 3 du 11 décembre 2026. Aucun nouvel appel réseau : le TD 3 repose sur les
traces réelles du TD 1 ([`traces-td1.csv`](../../td1/traces-td1.csv)), le vote et la règle du TD 2, les lignes
rejouées du modèle du jour et les prix du jour. Vue d'ensemble et commandes : [`td3/README.md`](../README.md).

## Résumé

| Livrable | Résultat | Où |
|---|---|---|
| Tableau des configurations | 9 lignes (6 exigées + 3-of-5, quorum chiffrable, escalade) ; coût équivalent API et dépense réelle dans deux colonnes ; N/A et couverture quand un prix manque | [`configuration-comparison.csv`](../configuration-comparison.csv), [`config_table.py`](../config_table.py) |
| Décision | Chiffre affiché au client, erreur 200 USD, abstention 2 USD : **escalade L9** (120b + 20b, qwen en cas de désaccord) + contrôle zéro ligne ; 20/0/0 sur 20, 0,00064263 USD/question en appels | [`decision.md`](../decision.md) |
| Analyse | Bascule 20b seul / L9 : E\* = 0,0088 USD ; 120b seul / L9 : taux d'erreur de bascule 1,28 × 10⁻⁶ ; Wilson 0 sur 20 → jusqu'à 16,1 % ; 9 limites | [`analysis.md`](../analysis.md), [`decision_analysis.py`](../decision_analysis.py) |
| Trois slides | modèles comparés, quorum et faux consensus, configuration recommandée | [`slides-td3.pptx`](../slides-td3.pptx) |
| Cas modifié | gpt-oss-120b retiré (HTTP 404) : L9 reste recommandée, 15/0/5, 0,50126052 USD/question ; coût du retrait 0,50061789 USD/question | [`modified-case.md`](../modified-case.md), [`modified-case-table.csv`](../modified-case-table.csv) |
| Preuves de la slide 3 | une ligne par chiffre, fichier, commande et entrées | [`slide3-sources.md`](../slide3-sources.md) |
| Relectures croisées | A → décision de B, B → bascule de C, C → ligne de coût de A | [`review-A.md`](../review-A.md), [`review-B.md`](../review-B.md), [`review-C.md`](../review-C.md) |

## 1. Étape 1: Le tableau des configurations

- Prix : `day-prices.csv` (Groq Developer, 2 décembre 2026). Les prix du kit du 5 octobre sont remplacés pour la séance
  (gpt-oss-120b 0,15 → 0,33 USD/M en entrée, 0,60 → 0,71 en sortie ; gpt-oss-20b 0,075 → 0,17 et 0,30 → 0,36 ;
  qwen3.8-27b inchangé à 0,80 / 4,00).
- Vérification des prix (11 décembre 2026) : les colonnes `kit_*` de `day-prices.csv` reprennent exactement
  `methode-cout-en.md` étape 2 (5 octobre 2026), et les deux routes N/A (north-mini-code, dots) gardent la date et la
  source du kit (14 octobre 2026). **Écart signalé** : les prix du 2 décembre citent `console.groq.com/docs/models`
  mais aucune copie datée de cette page n'est dans le dépôt ; ils n'ont pas été relus en ligne (pas d'appel réseau
  pendant le TD 3). **À compléter** : capture datée de la page dans `td3/evidence/`.
- North-mini-code, Dots et le modèle du jour n'ont pas de route payante documentée du même modèle : leurs appels
  ne sont pas chiffrés (N/A), la configuration est N/A avec sa couverture et un sous-total connu étiqueté.
- Les 2 refus 429 de gpt-oss-20b (C19, C20) sont des tentatives et des échecs d'accès, à 0 token et 0 USD.
- Dépense réelle 0 USD partout : `cost_native = 0` renvoyé par OpenRouter ; pour Groq, plan Free (guide d'environnement,
  § 2, et messages 429 du 21/10 : tier `on_demand`, limite 8 000 TPM). **À compléter** par une capture datée de la page
  de facturation Groq si le correcteur l'exige ; sinon la colonne passerait à N/A pour les lignes Groq.
- Appel calculé à la main dans le README : `groq:openai/gpt-oss-120b:C11`, 632 × 0,33 + 340 × 0,71 → 0,00044996 USD.

## 2. Étape 2: La décision

La partie erreur domine : pour gpt-oss-20b seul, l'unique erreur (C02, 0 au lieu de 590 320) pèse 10 USD par question
contre 0,0002 USD d'appels. Le quorum du jour (L5) est à 20 sur 20 mais son troisième membre n'a aucun endpoint au
2 décembre : il n'est pas déployable. gpt-oss-120b seul (L2) est la ligne complète la moins chère, mais c'est un modèle
seul sans contrôle, interdit pour un chiffre client ; l'escalade L9 donne les mêmes 20 décisions que le quorum complet L8
avec 43 tentatives au lieu de 62 (−61 % de coût).

## 3. Étape 3: Bascule, incertitude, limites

Les deux lignes à 0 sur 20 ne se départagent pas par E : la grandeur mobile est alors le taux d'erreur de 120b seul.
L'intervalle de Wilson (0 à 16,1 % pour 0 sur 20) recouvre toutes les lignes sans erreur : nos 20 questions ne prouvent
pas que L9 est meilleure que L2 ; le choix repose sur le mécanisme (accord de deux modèles, sinon analyste) et sur le
résultat de la promotion (120b seul : 13 erreurs sur 640, CM 3 § 2).

## 4. Étape 5: Cas modifié

gpt-oss-120b est retiré : chaque appel devient un refus 404 (tentative, échec d'accès, 0 token, 0 USD). Le quorum du TD 2
tombe à 12/1/7, le quorum du jour à 17/0/3, la règle de routage reste à 20/0/0 grâce à son repli gpt-oss-20b (27 tentatives,
dont 6 refus 404 et 1 refus 429). La recommandation ne change pas (L9, désormais 20b + qwen doivent s'accorder), mais
5 questions sur 20 partent à l'analyste : coût du retrait 0,50061789 USD par question.

## 5. Exemples rejoués ou synthétiques

- **Modèle du jour `inclusionai/ling-3.0-flash-sante:free` : 20 lignes rejouées** (run pilote du 25 septembre 2026,
  identiques pour tous les sous-groupes, `nature = replay`) ; ce n'est pas une consommation du jour.
- **Cas modifié** : les refus 404 de gpt-oss-120b sont construits à partir de l'énoncé du jour, pas observés.
- **L9 (escalade)** est rejouée à partir des réponses stockées des trois modèles, pas exécutée en direct.

## 6. Limites

Voir [`analysis.md`](../analysis.md) § 4 : 20 questions non indépendantes, pas de trafic réel, références seulement sur le banc
d'essai, lignes rejouées, une exécution par cellule, prix sans cache ni remise, E et A supposés, règle de routage chiffrée
dans sa seule variante tableau de bord, deux premiers membres de L9 sur le même fournisseur.

## 7. Contributions (par binôme)

| Binôme | Rôle | Membres |
|---|---|---|
| A | coûts, jetons, couverture, deux colonnes ; tableau modifié | Nazim Bougadoum  /  Baptiste Marseille / Akihito Raffin |
| B | résultats, modèle du jour, décision ; décision du cas modifié | Ismael Wane  / Chandra Sukumar / Adrien Bernard / Nesrine Aissa|
| C | formules, bascule, intervalle, limites ; preuves de la slide 3 | Baudouin Parent / Vivien Perrault / Antonin Charron |

Un assistant de code a été utilisé pour écrire les scripts et une première version des documents ; chaque chiffre est
regénéré par les scripts et doit être revérifié par le sous-groupe (relectures A, B, C).

## 8. Suite

- Mesurer un troisième membre d'une autre famille et d'un autre fournisseur (mode « shadow », politique P9) pour ne plus
  dépendre de deux gpt-oss sur Groq.
- Monitoring en production sans référence : taux d'abstention et de désaccord par famille, déclenchements du contrôle
  zéro ligne, échantillon hebdomadaire de réponses rejouées contre une requête de référence écrite par un analyste.
