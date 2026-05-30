# Scheduling Issues

## FailedScheduling

A pod remains in Pending state because the scheduler cannot find a suitable node.

**Common causes:**
- Insufficient CPU or memory resources on any node
- NodeSelector or node affinity rules that don't match any node
- Taints and tolerations mismatch
- Resource quotas or limit ranges blocking scheduling
- PersistentVolumeClaims that cannot be bound

**Symptoms:**
- Pod stuck in `Pending` state for extended periods
- Events show `FailedScheduling` with specific reasons
- `kubectl describe pod` shows pod conditions with reason `Unschedulable`

**Debugging steps:**
1. `kubectl describe pod <pod-name>` — check events for scheduling reasons
2. `kubectl get nodes` — verify nodes are Ready
3. `kubectl describe node <node-name>` — check allocatable resources
4. Check taints: `kubectl get nodes -o jsonpath='{.items[*].spec.taints}'`
5. Check resource quotas: `kubectl get resourcequota -A`
6. Check PVC status: `kubectl get pvc`

## Node Resource Pressure

Nodes can experience resource pressure that prevents pod scheduling.

**Types:**
- MemoryPressure — node is running low on memory
- DiskPressure — node is running low on disk space
- PIDPressure — too many processes on the node

**Solutions:**
- Add more nodes to the cluster
- Remove unused workloads
- Increase node size or add node auto-scaling
- Configure pod resource requests and limits properly

## Taints and Tolerations

Nodes can be tainted to repel pods that don't tolerate the taint.

**Common taints:**
- `node.kubernetes.io/not-ready`
- `node.kubernetes.io/unreachable`
- `node.kubernetes.io/disk-pressure`
- `node.kubernetes.io/memory-pressure`
- `node.kubernetes.io/pid-pressure`
- Custom taints for workload isolation

**Troubleshooting:**
- Check node taints: `kubectl describe node <node-name> | grep -A5 Taints`
- Check pod tolerations: `kubectl get pod <pod-name> -o yaml | grep -A5 tolerations`
