# Test incident: Node NotReady

Description:
A Kubernetes node is reporting NotReady.

Useful evidence:
- `kubectl get nodes -o wide`
- `kubectl describe node <node-name>`
- Relevant kubelet logs
- Container runtime status
- CNI pod status and logs
- Node conditions and events

The agents must distinguish evidence from possible causes such as kubelet, runtime, disk pressure, network plugin, or node connectivity.
