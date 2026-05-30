# Cluster-Level Issues

## Node NotReady

A Kubernetes node transitions to NotReady state.

**Common causes:**
- Kubelet not running or unresponsive
- Network connectivity issues between node and control plane
- Disk pressure (disk usage > 85% or inodes exhausted)
- Memory pressure
- Kubelet certificate expired
- Container runtime (containerd/Docker) not responding

**Symptoms:**
- `kubectl get nodes` shows `NotReady`
- Pods on the node become `Terminating` or `Unknown`
- New pods not scheduled to the node
- Node conditions show specific pressure type

**Debugging steps (on the node):**
1. Check kubelet status: `systemctl status kubelet`
2. Check kubelet logs: `journalctl -u kubelet -f`
3. Check disk space: `df -h` and `df -i` (inodes)
4. Check container runtime: `systemctl status containerd`
5. Check network connectivity to control plane
6. Check kubelet certificate: `openssl x509 -in /var/lib/kubelet/pki/kubelet-client-current.pem -text -noout`

## Control Plane Issues

The Kubernetes API server, scheduler, or controller manager is unhealthy.

**Common symptoms:**
- `kubectl` commands time out or return connection refused
- Pods not being scheduled
- Controllers not reconciling
- etcd leader election issues
- API server OOM or slow responses

**Control plane components:**
- kube-apiserver — validates and processes API requests
- etcd — distributed key-value store for cluster state
- kube-scheduler — assigns pods to nodes
- kube-controller-manager — runs controllers
- cloud-controller-manager — cloud provider integration

**Debugging:**
- Check control plane pods: `kubectl get pods -n kube-system`
- Check API server health: `kubectl get --raw=/healthz`
- Check etcd health: `kubectl get --raw=/healthz/etcd`
- Check etcd logs: `kubectl logs -n kube-system etcd-<node>`
- Check API server metrics: `kubectl get --raw=/metrics`

## Cluster Autoscaler Issues

The cluster autoscaler fails to scale nodes up or down.

**Common causes:**
- Pods with Pending status but autoscaler can't add nodes
- Node group configuration issues
- Cloud provider API rate limits
- PodDisruptionBudget blocking scale-down
- Node with local storage preventing scale-down

**Symptoms:**
- Unschedulable pods but no new nodes
- Nodes with low utilization not being removed
- Autoscaler logs showing expansion or scale-down failures

**Troubleshooting:**
- Check autoscaler logs: `kubectl logs -n kube-system -l app=cluster-autoscaler`
- Verify node group min/max sizes
- Check cloud provider quotas
- Review PDBs: `kubectl get pdb -A`
- Check for annotation: `cluster-autoscaler.kubernetes.io/safe-to-evict`

## Network Policy Blocking Traffic

Network policies are inadvertently blocking legitimate traffic.

**Common issues:**
- Default deny-all policy blocking namespace traffic
- Missing egress rules for DNS (port 53)
- Ingress rules too restrictive
- Policy ordering issues with CNI implementations
- Policies applying to wrong pod selectors

**Debugging:**
- List network policies: `kubectl get networkpolicies -A`
- Describe policy: `kubectl describe networkpolicy <name> -n <ns>`
- Use `kubectl run` with test container to verify connectivity
- Check CNI-specific network policy logging
- Test with temporary permissive policy
