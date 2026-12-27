# Model Card — `scoring-model` v3 — Évaluation du risque de crédit

Binôme : équipe du projet MLOps · Dataset : german-credit · Date : 2026-12-27
Statut : prototype pédagogique — non validé pour une utilisation réelle.

> Format adapté de Mitchell et al., *Model Cards for Model Reporting* (FAT* 2019).
> Les résultats chiffrés proviennent des rapports du laboratoire M8.

## 1. Détails du modèle

- **Nom / version** : `scoring-model`, version 3, alias `champion` dans MLflow Model Registry.
- **Run MLflow** : `dbf25ed9604e424e8a497b728a473ecf`.
- **Type** : pipeline de classification avec estimateur `LogisticRegression`.
- **Cible** : `credit_risk`. La classe positive est `bad`, représentant un risque de défaut.
- **Sortie et décision** : probabilité estimée de défaut. Le seuil de décision est `0.3182` ; une probabilité supérieure ou égale au seuil conduit à un refus.
- **Seuil** : paramètre `decision_threshold` du run MLflow.
- **Artefacts** : modèle ONNX, opset 17, métadonnées dans `packaging/model/metadata.json`.
- **SHA-256 ONNX** : `abeed68fd420def11ac6b63af11d2ae77a315612bf4a84a2aed520402baf4ed7`.
- **Traçabilité** : dépôt Git, dataset décrit dans `dataset.yaml`, données préparées versionnées avec DVC et modèle suivi dans MLflow.
- **Licence des données** : CC BY 4.0, selon la fiche UCI.
- **Citation** : Hofmann, H. (1994). *Statlog (German Credit Data)*. UCI Machine Learning Repository. https://doi.org/10.24432/C5NC77.

## 2. Usage prévu

- **Usage primaire** : prototype pédagogique de classification du risque de défaut sur des demandes de crédit à la consommation.
- **Utilisateurs visés** : étudiants, ingénieurs ML et équipes chargées d'étudier les pipelines de scoring, l'équité et la gouvernance des modèles.
- **Usages interdits ou hors périmètre** :
  - prendre automatiquement une décision réelle d'octroi ou de refus de crédit ;
  - fixer un plafond, un taux d'intérêt ou des conditions contractuelles pour une personne ;
  - utiliser ce modèle sur une population, un pays ou une période différents sans nouvelle validation ;
  - réutiliser le modèle pour l'assurance, le logement, l'emploi ou tout autre domaine ;
  - utiliser les attributs sensibles pour cibler ou défavoriser des personnes.

## 3. Facteurs

- **Attributs sensibles analysés** :
  - `age`, regroupé en `<25` et `>=25` ;
  - `personal_status` ;
  - `foreign_worker`.
- **Utilisation directe** : les trois attributs figurent parmi les variables d'entrée du modèle.
- **Proxies détectés** :
  - pour `age` : AUC proxy 0.772 ; principaux proxies : `housing`, `personal_status`, `employment` ;
  - pour `personal_status` : AUC proxy 0.707 ; principaux proxies : `age`, `housing`, `employment` ;
  - pour `foreign_worker` : AUC proxy 0.781 ; principaux proxies : `duration`, `property_magnitude`, `purpose`.
- **Facteurs d'environnement** : les décisions dépendent notamment de la situation financière, de l'historique de crédit, de la durée et du montant du crédit, ainsi que des catégories enregistrées dans le dataset.
- **Limite de mesure** : `personal_status` ne permet pas de reconstruire de façon fiable le sexe des personnes. Ses catégories ne doivent pas être interprétées comme une mesure fiable du genre.

## 4. Métriques

### Performance globale

Jeu de test de 200 demandes, seuil `0.3182`.

| Indicateur | Résultat |
|---|---:|
| ROC AUC | 0.8094 |
| Average Precision | 0.6463 |
| Accuracy | 60.00 % |
| Precision | 42.06 % |
| Recall | 88.33 % |
| F1-score | 0.5699 |
| Coût métier total | 108 |
| Taux de refus | 63 % |

Matrice de confusion :

| | Réalité : bon payeur | Réalité : défaut |
|---|---:|---:|
| Accord | 67 | 7 |
| Refus | 73 | 53 |

La matrice de coûts utilisée attribue un coût de 5 à l'octroi d'un crédit à un mauvais payeur et un coût de 1 au refus d'un bon payeur.

### Performance par groupe

Les valeurs suivantes proviennent de `reports/fairness_baseline.json`.
Les intervalles sont des intervalles de confiance à 95 % du taux de refus.

#### Âge

| Groupe | n | Défaut réel | Refus [IC 95 %] | TPR | FPR | Coût/demande |
|---|---:|---:|---:|---:|---:|---:|
| <25 | 39 | 49 % | 77 % [63 % ; 90 %] | 95 % | 60 % | 0.44 |
| >=25 | 161 | 25 % | 60 % [52 % ; 67 %] | 85 % | 51 % | 0.57 |

#### Personal status

| Groupe | n | Défaut réel | Refus [IC 95 %] | TPR | FPR | Coût/demande |
|---|---:|---:|---:|---:|---:|---:|
| female div/dep/mar | 61 | 33 % | 72 % [60 % ; 81 %] | 95 % | 61 % | 0.49 |
| male div/sep | 9 | 33 % | 67 % [33 % ; 100 %] | 100 % | 50 % | 0.33 |
| male mar/wid | 12 | 25 % | 83 % [57 % ; 100 %] | 67 % | 89 % | 1.08 |
| male single | 118 | 29 % | 56 % [46 % ; 65 %] | 85 % | 44 % | 0.53 |

#### Foreign worker

| Groupe | n | Défaut réel | Refus [IC 95 %] | TPR | FPR | Coût/demande |
|---|---:|---:|---:|---:|---:|---:|
| no | 6 | 17 % | 50 % [0 % ; 100 %] | 100 % | 40 % | 0.33 |
| yes | 194 | 30 % | 63 % [56 % ; 70 %] | 88 % | 53 % | 0.55 |

### Indicateurs d'équité

Valeurs du modèle champion dans `reports/fairness_mitigated.json`.

| Attribut | Écart de parité démographique | Ratio d'acceptation | Écart equalized odds |
|---|---:|---:|---:|
| age | 0.173 | 0.572 | 0.094 |
| personal_status | 0.274 | 0.378 | 0.448 |
| foreign_worker | 0.134 | 0.732 | 0.126 |

Le ratio d'acceptation est comparé à la règle indicative des quatre cinquièmes (0.80). Cette règle est un signal de dépistage et non une preuve juridique de discrimination.

## 5. Données d'évaluation

- **Dataset** : Statlog German Credit, 1 000 observations dans le fichier brut.
- **Partition** : 800 observations d'entraînement et 200 observations de test.
- **Méthode** : partition aléatoire, `test_size=0.2`, `random_state=42`.
- **Fichier d'évaluation** : `data/processed/test.csv`.
- **Effectifs** : 39 personnes de moins de 25 ans et 161 personnes de 25 ans ou plus ; 200 observations au total.
- **Limites statistiques** : certains groupes sont très petits. `foreign_worker=no` ne contient que 6 observations et `male div/sep` seulement 9. Les intervalles de confiance sont donc larges et les comparaisons doivent être interprétées avec prudence.
- **Limite temporelle et géographique** : les données ne représentent pas nécessairement les demandeurs de crédit actuels ni les populations d'autres pays.

## 6. Données d'entraînement

- **Source** : UCI Machine Learning Repository, Statlog (German Credit Data), https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data.
- **Période des données** : demandes de crédit allemandes de 1973 à 1975 ; publication UCI en 1994.
- **Licence déclarée** : CC BY 4.0.
- **Taille** : 1 000 observations brutes ; 800 observations dans `data/processed/train.csv`.
- **Variable cible** : `credit_risk`, classe positive `bad`.
- **Variables** : 7 variables numériques et 13 variables catégorielles.
- **Qualité et représentativité** : données historiques, anciennes et géographiquement limitées. Elles ne garantissent pas une représentation des demandeurs de crédit contemporains.
- **Attributs sensibles** : les variables `age`, `personal_status` et `foreign_worker` ont été analysées au titre de l'équité. La qualité de leur mesure et leur interprétation comportent des limites.

## 7. Analyse quantitative

### Disparités observées

Le taux de refus est de 77 % pour les moins de 25 ans contre 60 % pour les personnes de 25 ans ou plus. Pour `personal_status`, les taux vont de 56 % à 83 %, avec des groupes de faible effectif. Pour `foreign_worker`, le groupe `no` ne compte que 6 observations.

Les ratios d'acceptation du champion sont inférieurs à 0.80 pour les trois attributs analysés : 0.572 pour l'âge, 0.378 pour `personal_status` et 0.732 pour `foreign_worker`. Ces résultats signalent des disparités à examiner ; ils ne suffisent pas à établir une conclusion juridique.

### Comparaison des stratégies d'atténuation

Les résultats ci-dessous sont issus de `reports/fairness_mitigated.json`. DP désigne l'écart de parité démographique ; EO désigne l'écart equalized odds.

| Attribut | Stratégie | Coût | Variation du coût | DP | Ratio acceptation | EO | Attribut utilisé à l'inférence |
|---|---|---:|---:|---:|---:|---:|---|
| age | Champion | 108 | — | 0.173 | 0.572 | 0.094 | oui |
| age | Sans attribut | 111 | +2.8 % | 0.154 | 0.599 | 0.094 | non |
| age | ThresholdOptimizer coût | 114 | +5.6 % | 0.083 | 0.801 | 0.012 | oui |
| age | ExponentiatedGradient | 116 | +7.4 % | 0.065 | 0.826 | 0.118 | non |
| personal_status | Champion | 108 | — | 0.274 | 0.378 | 0.448 | oui |
| personal_status | Sans attribut | 119 | +10.2 % | 0.172 | 0.492 | 0.389 | non |
| personal_status | ThresholdOptimizer coût | 109 | +0.9 % | 0.278 | 0.444 | 0.333 | oui |
| personal_status | ExponentiatedGradient | 118 | +9.3 % | 0.140 | 0.641 | 0.333 | non |
| foreign_worker | Champion | 108 | — | 0.134 | 0.732 | 0.126 | oui |
| foreign_worker | Sans attribut | 107 | -0.9 % | 0.129 | 0.742 | 0.119 | non |
| foreign_worker | ThresholdOptimizer coût | 106 | -1.9 % | 0.124 | 0.753 | 0.119 | oui |
| foreign_worker | ExponentiatedGradient | 110 | +1.9 % | 0.144 | 0.711 | 0.141 | non |

La stratégie ThresholdOptimizer avec objectif accuracy a été écartée comme solution opérationnelle : son coût atteint 239 pour l'âge (+121.3 %), 153 pour `personal_status` (+41.7 %) et 162 pour `foreign_worker` (+50.0 %).

### Explications SHAP

Le modèle champion v3 est une régression logistique expliquée avec `LinearExplainer`, dans l'espace des log-odds.

Variables ayant les plus fortes importances SHAP moyennes :
1. `checking_status` : 0.534
2. `savings_status` : 0.278
3. `duration` : 0.256
4. `installment_commitment` : 0.253
5. `credit_history` : 0.247

Rang des attributs sensibles : `personal_status` 7e (0.229), `age` 15e (0.055), `foreign_worker` 17e (0.042).

Dans l'explication locale de la demande 278, le changement de tranche d'âge vers `<25` fait basculer la décision. Ce résultat est un signal de sensibilité à un attribut ; il ne démontre pas à lui seul une discrimination juridique.

### Décision de l'équipe

Aucune stratégie d'atténuation n'est déclarée déployée. Le modèle reste un prototype pédagogique. Un réentraînement, des tests sur des données plus représentatives et une validation indépendante de l'équité sont nécessaires avant tout usage réel.

## 8. Considérations éthiques

- Les données sont anciennes et peuvent reproduire des pratiques historiques et des disparités présentes dans les décisions de crédit de l'époque.
- Les attributs sensibles peuvent contribuer directement aux prédictions. Leur suppression ne supprime pas nécessairement les proxies corrélés.
- Les erreurs ont des conséquences différentes : accorder un crédit à une personne qui ne pourra pas rembourser et refuser un crédit à une personne solvable.
- Le taux de faux positifs observé implique le refus de nombreux bons payeurs.
- Les faibles effectifs de certains groupes rendent les conclusions d'équité fragiles.
- Une analyse statistique ne remplace ni une analyse juridique ni une consultation des personnes concernées.

## 9. Mises en garde et recommandations

- Ne pas utiliser ce modèle pour prendre une décision réelle concernant un demandeur de crédit.
- Ne pas interpréter une probabilité comme une certitude sur la capacité de remboursement d'une personne.
- Ne pas supposer que supprimer une variable sensible supprime les biais associés.
- Ne pas généraliser les résultats à d'autres pays, périodes ou produits financiers.
- Avant tout usage réel, collecter des données récentes et représentatives, vérifier leur qualité, documenter les bases légales, réaliser des évaluations d'impact et tester les disparités par groupe.
- Prévoir une supervision humaine effective, une procédure de contestation, des explications adaptées et un suivi continu des performances et de l'équité.
- Faire examiner le système par les responsables conformité, juridique, sécurité et risque.

## 10. Sécurité de la chaîne

- **Image initiale** : l'analyse Trivy a relevé 64 vulnérabilités HIGH et 0 CRITICAL.
- **Image durcie** : l'image distroless a réduit le nombre de vulnérabilités HIGH à 21, avec 0 CRITICAL dans le rapport produit. Elle fonctionne avec un utilisateur non privilégié et sans shell.
- **ModelScan** : le pickle de démonstration malveillant a été signalé avec un problème CRITICAL lié à `posix.system`. Le rapport ONNX ne signale aucun problème détecté, mais indique un élément non analysé. Le fichier skops contient un type non fiable `numpy.dtype` qui nécessite une revue.
- **Rapports** : `reports/trivy_full.txt`, `reports/trivy_distroless.txt`, `reports/modelscan_pickle.txt`, `reports/modelscan_onnx.txt` et `reports/modelscan_skops.txt`.
- **RBAC Kubernetes** : `scoring-sa` utilise `automountServiceAccountToken: false`. Le rôle `scoring-reader` autorise uniquement `get` sur le Secret `s3-credentials` dans le namespace `storage`. Les tests `kubectl auth can-i` ont confirmé l'autorisation de cette lecture et le refus de `list`, de la lecture d'un autre Secret, de la création de pods et de la suppression de Secrets.
- **Gestion des secrets** : External Secrets Operator (ESO) v2.11.0 est installé. Le `SecretStore` `course-secrets` est `Valid` et `Ready=True`. L'`ExternalSecret` `s3-credentials` est `SecretSynced` et `Ready=True`. Les clés `AWS_ACCESS_KEY_ID` et `AWS_SECRET_ACCESS_KEY` du Secret source `storage` correspondent aux clés du Secret cible `scoring`, vérifiées sans afficher leurs valeurs.
- **Configuration** : `k8s/rbac-scoring.yaml` définit les permissions minimales ; `k8s/mlflow-creds-source.yaml` configure le ServiceAccount de lecture, le RoleBinding, le SecretStore et l'ExternalSecret.
- **Limite** : ces tests valident les permissions et la synchronisation dans le cluster de laboratoire. Ils ne constituent pas un audit complet de sécurité, ni une preuve de rotation automatique des identifiants ou de conformité de toute l'infrastructure.

## 11. Cadre réglementaire

Le modèle concerne l'évaluation du risque de crédit de personnes physiques. Dans un contexte d'utilisation réelle pour évaluer la solvabilité de personnes physiques, ce système relève de la catégorie des systèmes d'IA à haut risque au titre de l'Annexe III, point 5(b), de l'AI Act, sous réserve des exceptions applicables. Son analyse au regard du règlement européen sur l'intelligence artificielle (AI Act) et du RGPD est documentée dans `reports/compliance-ai-act.md`.

La classification réglementaire, les obligations applicables, les échéances et l'analyse de l'article 22 du RGPD sont présentées dans le rapport `reports/compliance-ai-act.md`. Cette analyse est établie dans le contexte d'un prototype pédagogique et doit être réévaluée avant tout usage réel, selon la juridiction et le contexte de déploiement. Cette Model Card ne constitue pas un avis juridique.
