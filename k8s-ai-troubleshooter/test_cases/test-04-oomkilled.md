kubectl get pods

NAME                            READY   STATUS     RESTARTS
inventory-api-6f8d9c7b9-k2p4m   0/1     OOMKilled  5

kubectl describe pod inventory-api-6f8d9c7b9-k2p4m

Containers:
  inventory-api:
    State:       Terminated
      Reason:    OOMKilled
      Exit Code: 137

    Limits:
      cpu:     500m
      memory:  128Mi

    Requests:
      cpu:     100m
      memory:  64Mi

Events:
  Warning  BackOff  kubelet  Back-off restarting failed container

2026-12-27 11:20:01 INFO  Inventory API started
2026-12-27 11:20:05 INFO  Processing inventory batch
2026-12-27 11:20:08 INFO  Loading 250000 inventory records
2026-12-27 11:20:12 WARN  Memory usage approaching container limit
2026-12-27 11:20:15 INFO  Processing large inventory dataset
