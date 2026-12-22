# Rapport — Lab 7 : monitoring du modèle de scoring

## 1. Architecture déployée

### Architecture et flux

```text
KServe Scoring API (staging)
        |
        +--> /metrics --> PodMonitor --> Prometheus
        |                                  |
        |                                  +--> Alertmanager
        |                                  |       |
        |                                  |       +--> Slack (échec d'envoi)
        |                                  |
        |                                  +--> Grafana (23 panels)
        |
        +--> Logs JSON --> Alloy --> Loki --> Grafana

Loki --> CronJob scoring-drift --> Evidently
                                  |
                                  +--> Rapport HTML dans S3
                                  |
                                  +--> Pushgateway --> Prometheus

Argo CD --> Application scoring-staging
Les tests ont été effectués sur staging. La production n'a pas été modifiée.

## 2. Instrumentation et dashboard

L'endpoint `GET /metrics` expose :

| Métrique | Type | Labels | Utilité |
|---|---|---|---|
| ml_predictions_total | Counter | model, version, outcome | Compter les prédictions |
| ml_inference_latency_seconds | Histogram | Aucun | Mesurer la latence |
| ml_prediction_score | Histogram | Aucun | Suivre les scores |
| ml_predictions_by_group_total | Counter | attribute, group, outcome | Décisions par groupe |
| http_requests_total | Counter | method, handler, code | Trafic et erreurs HTTP |
| ml_model_info | Info | Informations du modèle | Identifier le modèle servi |

Le dashboard `scoring-overview` contient 23 panels couvrant le trafic, les SLO, les latences P95/P99, les prédictions, les scores, le drift, l'infrastructure et les logs Loki.

Captures à ajouter :
- Trafic normal : `reports/m7/dashboard-normal.png`
- Trafic dérivé : `reports/m7/dashboard-drift.png`

## 3. Alertes

| Alerte | Condition | Sévérité | Runbook |
|---|---|---|---|
| ScoringHighLatency | P95 > 200 ms pendant 5 min | warning | scoringhighlatency |
| ScoringErrorBudgetBurn | Burn rate > 14,4 sur 1h/5m ou > 6 sur 6h/30m | critical | scoringerrorbudgetburn |
| ScoringDataDrift | Dérive détectée pendant 5 min | warning | scoringdatadrift |
| ScoringPositiveRateShift | Écart du taux positif > 0,10 pendant 5 min | warning | scoringpositiverateshift |
| ScoringDriftJobStale | Aucune publication depuis 45 min | warning | scoringdriftjobstale |

Le burn rate mesure la vitesse de consommation du budget d'erreur SLO. Il combine plusieurs fenêtres temporelles pour détecter les incidents rapides et les dégradations persistantes, contrairement à un seuil brut qui peut générer des alertes sur des incidents ponctuels.

Prometheus a détecté deux variables en dérive et `ScoringDataDrift` est passée à l'état firing. Alertmanager a reçu les deux alertes.

L'envoi Slack a échoué avec une erreur `clientError`, liée au webhook configuré. La réception par Alertmanager est validée, mais pas la notification Slack.

## 4. Démo drift → alerte → ré-entraînement

### Injection du trafic dérivé

Test réalisé sur staging :
- Durée : 1 200 secondes.
- RPS demandé : 5.
- Requêtes envoyées : 5 979.
- Erreurs : 0.
- Décisions positives : 76,4 %.
- Score moyen : 0,554.
- Paramètres : age = 0,6 et credit_amount = 2,5.

### Résultats Evidently

| Indicateur | Résultat |
|---|---:|
| Données de référence | 800 |
| Prédictions analysées | 5 000 |
| Seuil PSI | 0,25 |
| PSI age | 4,166 |
| PSI credit_amount | 1,460 |
| Variables en dérive | 2 / 20 |
| Part des variables en dérive | 10 % |

Les variables `age` et `credit_amount` dépassent le seuil PSI de 0,25.

Rapport HTML :
`s3://monitoring/drift-reports/drift-20261222T205610Z.html`

Les métriques ont été publiées dans Pushgateway puis vérifiées dans Prometheus.

### Chronologie

| Horodatage | Événement |
|---|---|
| 22/12/2026 | Injection de trafic dérivé sur staging |
| 22/12/2026 | Job Evidently : 5 000 prédictions analysées |
| 22/12/2026 20:46:02 UTC | ScoringDataDrift en état firing |
| 22/12/2026 | Alertmanager reçoit les deux alertes |
| Non exécuté | Webhook de ré-entraînement et pipeline KFP |

Le flux de détection du drift jusqu'à Alertmanager a été validé. Le ré-entraînement automatique reste à tester.

## 5. Analyse du canary

L'analyse comparative du canary n'a pas été exécutée.

Aucun rapport `reports/m7/canary-analysis.md` n'a été généré. Aucune commande de promotion ou de déploiement canary en production n'a été appliquée.

Les tests ont été effectués sur staging. La production n'a pas été modifiée.

Étapes restantes :
- Comparer les révisions stable et candidate.
- Vérifier les garde-fous de latence, d'erreurs et de qualité.
- Générer le rapport d'analyse canary.
- Tester une décision de promotion ou de rollback dans un environnement contrôlé.

## 6. Améliorations à prévoir

1. Remplacer le webhook Slack invalide et vérifier la réception réelle des notifications.
2. Tester le ré-entraînement automatique avec le webhook CT et Kubeflow Pipelines.
3. Compléter l'analyse canary avec des garde-fous SLO et qualité.
4. Ajuster les fenêtres de burn rate selon le trafic et les objectifs SLO.
5. Intégrer les labels réels retardés pour suivre la qualité du modèle.
6. Optimiser les ressources et la durée de rétention des logs Loki.

## Bilan

L'instrumentation Prometheus, le dashboard Grafana, la collecte des logs avec Alloy et Loki, le calcul du drift avec Evidently, Pushgateway et la détection des alertes par Alertmanager ont été réalisés et vérifiés.

La notification Slack, le ré-entraînement automatique et l'analyse canary restent à finaliser.
