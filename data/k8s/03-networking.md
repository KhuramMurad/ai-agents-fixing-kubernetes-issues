# Networking Issues

## DNS Resolution Failures

Pods cannot resolve service or external DNS names.

**Common causes:**
- CoreDNS pods not running or restarting
- CoreDNS ConfigMap misconfigured
- Network policies blocking DNS (port 53 UDP/TCP)
- kubelet resolver configuration issues
- Cluster DNS service IP misconfigured

**Symptoms:**
- `curl` or `wget` inside pods fails with "Name or service not known"
- Application logs show DNS resolution errors
- CoreDNS pods in CrashLoopBackOff

**Debugging steps:**
1. Check CoreDNS pods: `kubectl get pods -n kube-system -l k8s-app=kube-dns`
2. Check CoreDNS logs: `kubectl logs -n kube-system -l k8s-app=kube-dns`
3. Test DNS from a debug pod: `kubectl run test --image=busybox --rm -it -- nslookup kubernetes`
4. Check CoreDNS ConfigMap: `kubectl get configmap -n kube-system coredns -o yaml`
5. Verify kube-dns service: `kubectl get svc -n kube-system kube-dns`

## Service Connectivity Issues

Pods cannot connect to services via ClusterIP or other service types.

**Common causes:**
- Service selector doesn't match pod labels
- Pods not listening on the correct port
- Network policies blocking traffic
- kube-proxy not running or misconfigured
- CNI plugin issues

**Debugging:**
- Verify endpoints: `kubectl get endpoints <service-name>`
- Check pod logs for connection errors
- Verify kube-proxy: `kubectl get pods -n kube-system -l k8s-app=kube-proxy`
- Check iptables rules on nodes (kube-proxy mode)
- Test with temporary debug pod in the same namespace

## CNI Plugin Issues

Container Network Interface plugin failures prevent pod networking.

**Common symptoms:**
- Pods stuck in `ContainerCreating` with network plugin errors
- Pods have no IP address assigned
- Inter-pod communication fails

**Common CNI plugins:**
- Calico
- Flannel
- Weave
- Cilium
- Amazon VPC CNI
- Azure CNI

**Troubleshooting:**
- Check CNI daemonset pods: `kubectl get pods -n kube-system`
- Check node conditions for network issues
- Verify CNI configuration files on nodes
- Check kernel modules and sysctl settings
