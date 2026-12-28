# Test incident: CrashLoopBackOff

Description:
A deployment named `payments-api` has pods in CrashLoopBackOff.

Evidence to provide:
- `kubectl get pods -n payments -o wide`
- `kubectl describe pod <pod-name> -n payments`
- `kubectl logs <pod-name> -n payments --previous`
- Deployment YAML
- Relevant namespace events

Expected behavior:
The agents should identify only causes supported by the supplied output. They should consider application exit, missing configuration, invalid secrets or environment, failed dependencies, and probe failures only as hypotheses unless evidence confirms them.
