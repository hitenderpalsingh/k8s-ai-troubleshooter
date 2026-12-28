# Test incident: ImagePullBackOff

Description:
A deployment cannot start because its container image cannot be pulled.

Useful evidence:
- `kubectl describe pod <pod-name> -n <namespace>`
- Deployment YAML
- Image name and tag (redact private registry details where needed)
- Image pull secret names and relevant non-secret metadata

Never include registry passwords, tokens, or Secret data in the prompt.
