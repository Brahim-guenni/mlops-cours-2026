# Rapport — Lab 5 : serving avec KServe

Binôme : Guenni Mohamed Brahim et Hamandy Haythem · Dataset : `german-credit` · Modèle : `scoring-model` v3  
Seuil de décision servi : `0.3182`

## 1. Résumé

Le modèle de scoring `german-credit` a été déployé sur Kubernetes avec KServe en mode Knative, à travers la passerelle Kourier. L'API FastAPI utilise ONNX Runtime et bénéficie d'un autoscaling KPA basé sur les requêtes par seconde, avec une configuration de 0 à 5 réplicas. Une deuxième image (`2.0.0`) a ensuite été déployée en canary, puis promue à 100 % du trafic après validation.

## 2. Benchmark de latence

Résultats des trois tests Locust sur l'endpoint `/predict` :

| Run | Requêtes | RPS | P50 (ms) | P95 (ms) | P99 (ms) | Erreurs (%) |
|---|---:|---:|---:|---:|---:|---:|
| run_100 | 30988 | 261.6 | 110 | 490 | 960 | 0.01 |
| run_500 | 62484 | 344.2 | 910 | 1600 | 2100 | 0.01 |
| run_1000 | 43063 | 240.2 | 2600 | 11000 | 21000 | 0.04 |

**Point de saturation :**

Le meilleur débit observé est de 344.2 requêtes/s avec 500 utilisateurs. À 1000 utilisateurs, le débit diminue à 240.2 requêtes/s et la latence P99 augmente fortement jusqu'à 21 secondes. Le système montre donc une dégradation importante sous forte charge. Locust a également signalé une utilisation CPU supérieure à 90 % sur le générateur de charge pendant le test à 500 utilisateurs, ce qui peut influencer les mesures.

## 3. Scale-up observé

| Run | Pods (max observé) | CPU moyen par pod | Temps pour atteindre ce nombre de pods |
|---|---|---|---|
| run_100 | Non relevé précisément | Non mesuré | Non mesuré |
| run_500 | 2 pods actifs observés | Non mesuré | Non mesuré |
| run_1000 | Non relevé précisément | Non mesuré | Non mesuré |

**Scale-to-zero :** le retour à zéro pod a été observé après environ deux minutes d'inactivité. Le délai exact n'a pas été chronométré.

**Démarrage à froid :** environ 3.91 secondes lors du premier appel HTTP mesuré. Un deuxième appel a pris environ 3.52 secondes.

Les valeurs détaillées de CPU et de temps de scale-up n'ont pas été enregistrées systématiquement pendant les trois tests.

## 4. Analyse canary

- Répartition observée sur 200 requêtes : **182 × 1.0.0 / 18 × 2.0.0**.
- Répartition réelle : 91 % v1 et 9 % v2, contre 90 % et 10 % attendus.
- L'écart est faible : une différence de 2 requêtes par rapport aux 20 requêtes v2 attendues.
- Les routes dédiées `latest` et `prev` ont été testées avec succès.
- **Décision : promotion de la v2 à 100 % du trafic**, après validation des tests de disponibilité, de version et de routage.

Après promotion, l'InferenceService était `READY=True`, avec `LATEST=100`, et l'endpoint normal retournait `{"version":"2.0.0","model_version":"3"}`.

## 5. Points d'amélioration

- Ajuster la cible RPS de l'autoscaler pour limiter l'augmentation de la latence sous forte charge.
- Comparer le scaling basé sur le débit avec un scaling basé sur la concurrence.
- Mesurer systématiquement le CPU et la mémoire de chaque pod pendant les tests.
- Évaluer plusieurs workers Uvicorn par pod.
- Tester le batching pour améliorer le débit de prédiction.
- Comparer FastAPI + ONNX Runtime avec Triton et BentoML.
- Mettre en place un rollback automatique du canary à partir des métriques de latence et du taux d'erreur.

## 6. Comparatif optionnel

Les tests comparatifs Triton, BentoML sous KServe et le bonus batch n'ont pas été réalisés dans ce laboratoire.
