# Rapport de conformité — AI Act et RGPD — `scoring-model` v3

Binôme : Guenni Mohamed Brahim et Hamandy Haythem
Date : 27 décembre 2026
Système : API de scoring et KServe InferenceService `scoring-model`, namespace `scoring`
Modèle : alias MLflow `champion`, version 3, seuil de décision 0.3182
Nature du projet : prototype pédagogique, non destiné à prendre des décisions réelles de crédit.

## 1. Classification du risque

### 1.1 Usage pédagogique

Le projet est un prototype réalisé dans un cadre de formation. Il utilise le jeu de données German Credit pour expérimenter l'entraînement, le déploiement, l'observabilité, l'équité et l'explicabilité d'un modèle de scoring.

Il ne doit pas être utilisé pour accorder ou refuser réellement un crédit. Les résultats expérimentaux ne constituent pas une validation pour un établissement financier.

La qualification juridique dépend notamment de la finalité prévue, de la mise sur le marché ou en service et du champ territorial des textes applicables. Le simple fait de développer un prototype ne suffit pas à conclure que toutes les obligations applicables à un système commercial à haut risque sont déjà déclenchées.

### 1.2 Usage réel envisagé

Un système d'IA destiné à évaluer la solvabilité de personnes physiques ou à établir leur score de crédit relève de l'Annexe III, point 5(b), du règlement (UE) 2024/1689, sauf lorsqu'il est utilisé pour détecter une fraude financière.

Il s'agit donc d'un cas d'usage à haut risque au sens de l'article 6(2) et de l'Annexe III.

Le règlement (UE) 2026/1744 a modifié le calendrier d'application : les obligations du chapitre III, sections 1 à 3, relatives aux systèmes à haut risque de l'Annexe III s'appliquent à partir du 2 décembre 2027.

Cette échéance ne signifie pas que toutes les dispositions de l'AI Act sont reportées. Certaines dispositions, notamment les obligations de maîtrise de l'IA et les pratiques interdites, ont leur propre calendrier d'application.

### 1.3 RGPD et données personnelles

Le RGPD peut s'appliquer lorsque les conditions territoriales de son article 3 sont réunies, notamment lorsqu'un traitement est effectué dans le cadre des activités d'un établissement dans l'UE ou concerne des personnes dans l'UE dans les conditions prévues par cet article.

L'article 22 encadre les décisions fondées exclusivement sur un traitement automatisé produisant des effets juridiques ou affectant significativement une personne. Les exceptions prévues par cet article sont assorties de garanties, notamment l'intervention humaine dans les cas concernés.

L'article 35 prévoit une analyse d'impact relative à la protection des données (AIPD/DPIA) lorsque le traitement est susceptible d'engendrer un risque élevé pour les droits et libertés des personnes.

La directive (UE) 2023/2225, article 18(8), prévoit, pour les contrats de crédit à la consommation entrant dans son champ d'application, que lorsque l'évaluation de solvabilité implique un traitement automatisé de données personnelles, le consommateur peut demander une intervention humaine, une explication claire et compréhensible, présenter son point de vue et demander le réexamen de l'évaluation et de la décision. L'article 18(9) prévoit également des informations à communiquer en cas de refus, selon les conditions qu'il définit. Les États membres doivent appliquer les mesures nationales de transposition à partir du 20 novembre 2026. Les modalités concrètes doivent être vérifiées dans le droit national applicable.

## 2. Checklist AI Act

| Obligation | État du projet | Preuve et limites |
|---|---|---|
| Gestion des risques (art. 9) | Partiellement couverte : analyses de sécurité, d'équité et d'explicabilité réalisées. | `reports/fairness_baseline.txt`, `reports/fairness_mitigated.txt`, rapports Trivy et ModelScan. Pas de processus formel et continu de gestion des risques couvrant tout le cycle de vie. |
| Données et gouvernance (art. 10) | Documentation du jeu de données et analyse de groupes sensibles. | `data/processed/dataset.yaml`, `governance/fairness_analysis.py`, rapports Fairlearn. Le jeu German Credit est ancien et ne démontre pas la représentativité d'une population actuelle. |
| Documentation technique (art. 11) | Partiellement couverte par la Model Card et les métadonnées du modèle. | `model-card/model-card.md`, `packaging/model/metadata.json`. Documentation technique réglementaire complète et dossier de conformité non établis. |
| Journalisation (art. 12) | Instrumentation technique présente. | `packaging/app/serve.py`, métriques Prometheus et journaux de prédiction. Politique formelle de conservation, d'accès et de revue des logs à définir. |
| Transparence (art. 13) | Explications techniques locales et globales disponibles. | `reports/shap_global.txt`, graphiques SHAP et `reports/explanations_local.md`. Une explication technique n'est pas encore un dispositif d'information compréhensible destiné aux consommateurs. |
| Contrôle humain (art. 14) | Non démontré. | Aucun workflow de validation humaine, de contestation ou de révision d'une décision de crédit n'a été implémenté. |
| Exactitude, robustesse, cybersécurité (art. 15) | Partiellement couverte par les métriques, les analyses de sécurité et le durcissement de l'image. | `reports/`, `packaging/Dockerfile.distroless`, tests du modèle et métriques de performance. Pas de validation indépendante de la robustesse en conditions réelles. |

## 3. Preuves produites

### 3.1 Équité et non-discrimination

- `governance/fairness_analysis.py` : calcul des métriques d'équité sur les attributs `age`, `personal_status` et `foreign_worker`.
- `governance/fairness_mitigation.py` : comparaison de plusieurs stratégies de mitigation.
- `reports/fairness_baseline.txt` et `reports/fairness_baseline.json` : résultats de référence.
- `reports/fairness_mitigated.txt` et `reports/fairness_mitigated.json` : comparaison des stratégies.

Résultats de référence : coût métier de 108 sur l'échantillon de test. Le taux de refus observé était de 77 % pour le groupe d'âge inférieur à 25 ans contre 60 % pour le groupe d'âge supérieur ou égal à 25 ans.

Les résultats indiquent des écarts à examiner. Ils ne prouvent pas, à eux seuls, une discrimination juridique. Les groupes de petite taille, notamment `foreign_worker=no`, rendent certaines estimations particulièrement incertaines.

La variable `personal_status` ne permet pas de reconstruire de manière fiable le sexe des individus. Elle ne doit donc pas être présentée comme une mesure fiable du genre.

### 3.2 Explicabilité

- `governance/explain.py` : analyse SHAP globale.
- `governance/explain_local.py` : explications locales de trois prédictions.
- `reports/shap_summary_bar.png` et `reports/shap_beeswarm.png` : visualisations globales.
- `reports/shap_importance.json` et `reports/shap_global.txt` : importance des variables.
- `reports/shap_waterfall_refus_net.png`, `reports/shap_waterfall_acceptation_nette.png` et `reports/shap_waterfall_cas_limite.png` : explications locales.
- `reports/explanations_local.md` : interprétation des cas étudiés.

Ces explications rendent les facteurs influençant les prédictions plus visibles. Elles ne prouvent pas l'absence de biais et ne remplacent pas une procédure de recours humain.

### 3.3 Sécurité du modèle et de l'image

- `packaging/Dockerfile.distroless` : image durcie, utilisateur non-root et environnement sans shell.
- `reports/` : résultats des scans Trivy et ModelScan.
- Le scan de l'image initiale relevait 64 vulnérabilités HIGH et aucune CRITICAL.
- Le scan de l'image distroless relevait 21 vulnérabilités HIGH et aucune CRITICAL.
- ModelScan a détecté un pickle malveillant avec un résultat CRITICAL. L'analyse ONNX n'a pas détecté de problème, mais un élément a été ignoré par le scanner : ce résultat ne constitue donc pas une garantie absolue d'innocuité.

### 3.4 Contrôle des accès et gestion des secrets

- `k8s/rbac-scoring.yaml` : ServiceAccount et droits minimaux sur le secret S3.
- `k8s/mlflow-creds-source.yaml` : configuration External Secrets Operator.
- Le rôle `scoring-reader` autorise uniquement la lecture du secret `s3-credentials`.
- Les tests `kubectl auth can-i` ont confirmé l'accès `get` autorisé sur le secret prévu et le refus des opérations non autorisées testées.
- External Secrets Operator a synchronisé les deux clés S3 du namespace `storage` vers le namespace `scoring`, sans exposer leurs valeurs.
- `automountServiceAccountToken: false` est configuré pour `scoring-sa`.

Ces vérifications démontrent des contrôles techniques précis, mais ne constituent pas un audit complet de sécurité de l'infrastructure.

## 4. Écarts identifiés

1. **Contrôle humain absent :** aucun opérateur ne valide actuellement les décisions avant leur communication à un consommateur. Aucun mécanisme de contestation et de réexamen n'est intégré.
2. **Données historiques :** German Credit est un jeu de données ancien et limité. Il ne représente pas nécessairement les populations, les pratiques de crédit ou les contextes socio-économiques actuels.
3. **Équité imparfaite :** des différences de taux de refus persistent. Les petits groupes produisent des estimations moins fiables. Certaines variables peuvent servir de proxys d'attributs sensibles.
4. **Mitigation et coût métier :** retirer un attribut sensible ne supprime pas nécessairement les proxys. Certaines stratégies améliorent une métrique d'équité tout en augmentant le coût métier.
5. **Explicabilité limitée :** SHAP décrit la contribution des variables aux prédictions du modèle, mais ne prouve ni la causalité ni l'absence de discrimination.
6. **Conservation et traçabilité :** une politique documentée de conservation des logs, des dossiers techniques, des versions du modèle et des décisions n'a pas été démontrée. Les durées légales de conservation doivent être déterminées selon les obligations applicables.
7. **Gouvernance organisationnelle :** aucun comité d'éthique, processus de validation indépendant ou responsable formel de surveillance du système n'a été démontré.
8. **Évaluations réglementaires :** aucune AIPD/DPIA complète ni évaluation d'impact sur les droits fondamentaux (FRIA) n'a été réalisée dans ce laboratoire.
9. **Validation en production :** les tests pédagogiques ne constituent pas une validation indépendante, une certification ou une preuve de conformité réglementaire.

## 5. Recommandations

Avant tout déploiement réel de scoring de crédit, il faudrait :

1. Définir précisément le rôle de chaque opérateur : fournisseur, déployeur, responsable du traitement et sous-traitant, selon les faits et contrats.
2. Mettre en place un système documenté de gestion des risques couvrant les droits fondamentaux et le cycle de vie du modèle.
3. Constituer une gouvernance des données : provenance, qualité, représentativité, justification des variables, contrôles des biais et documentation des transformations.
4. Réaliser une AIPD/DPIA lorsque le RGPD l'exige et une évaluation d'impact sur les droits fondamentaux (FRIA) lorsque l'article 27 de l'AI Act s'applique, notamment pour le déployeur d'un système de l'Annexe III, point 5(b).
5. Mettre en place un véritable contrôle humain : personnel formé, autorité de ne pas suivre la prédiction, procédure de recours et révision documentée.
6. Informer clairement les personnes concernées sur l'utilisation du système, ses limites, les facteurs pertinents et les modalités de contestation.
7. Définir une politique de journalisation, de conservation, de sécurité et de contrôle d'accès adaptée aux obligations applicables.
8. Effectuer des audits périodiques de performance, d'équité, de robustesse et de dérive des données sur des populations représentatives.
9. Organiser une validation indépendante avant mise en service et tenir à jour la documentation technique et les preuves de conformité.
10. Vérifier les obligations d'enregistrement, d'évaluation de conformité et de surveillance applicables au fournisseur et au déployeur avant la mise sur le marché ou en service.

**Conclusion :** le Lab 8 fournit des preuves techniques utiles en matière de sécurité, d'équité, d'explicabilité, de documentation et de contrôle des accès. Il constitue une base d'audit pédagogique, mais ne permet pas de déclarer `scoring-model` conforme à l'AI Act ou au RGPD pour un usage réel de décision de crédit.

## Sources réglementaires officielles

- Règlement (UE) 2024/1689 — AI Act : https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng
- Règlement (UE) 2026/1744 — modification du calendrier de l'AI Act : https://eur-lex.europa.eu/eli/reg/2026/1744/oj/eng
- RGPD, règlement (UE) 2016/679 — articles 3, 22 et 35 : https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng
- Directive (UE) 2023/2225 — article 18 et droits liés à l'évaluation automatisée de solvabilité : https://eur-lex.europa.eu/eli/dir/2023/2225/oj/eng
