# Config and Secrets Issues

## ConfigMap Not Found

Pods fail to start because a ConfigMap reference doesn't exist.

**Common causes:**
- ConfigMap name mismatch in pod spec
- ConfigMap in a different namespace
- ConfigMap deleted but pod references it
- Typo in ConfigMap key references

**Symptoms:**
- Pod stuck in `ContainerCreating` or `PodInitializing`
- Events show `Error` with "configmap not found"
- Container may start but missing environment variables

**Solutions:**
- Verify ConfigMap exists: `kubectl get configmap <name>`
- Check namespace: `kubectl get configmap -n <namespace>`
- Verify pod spec configMapRef or secretRef names
- Use `kubectl create configmap` to create if missing
- Consider using Helm or Kustomize for config management

## Secret Issues

Secrets not accessible or mounted incorrectly.

**Common causes:**
- Secret doesn't exist
- Secret data base64-encoded but decoded format used incorrectly
- Mount path conflicts
- Secret updated but pod not restarted (no live reload)
- Permissions on mounted secret files (default 0644 or 0444)

**Security best practices:**
- Use external secrets operator for production
- Enable encryption at rest for Secrets in etcd
- Use bound service account tokens instead of long-lived secrets
- Restrict access with RBAC
- Use SealedSecrets or SOPS for GitOps workflows

**Troubleshooting:**
- Verify secret exists: `kubectl get secret <name>`
- Check secret data: `kubectl get secret <name> -o yaml`
- Verify environmentFrom volumes and mounts
- Force pod restart after secret update: `kubectl rollout restart`

## Environment Variable Issues

Environment variables missing or incorrect in containers.

**Common issues:**
- ConfigMap or Secret refs that don't exist
- Field reference (fieldRef) syntax errors
- Downward API field paths incorrect
- Container spec omits envFrom or env section

**Examples of field references:**
```yaml
env:
  - name: MY_NODE_NAME
    valueFrom:
      fieldRef:
        fieldPath: spec.nodeName
  - name: MY_POD_NAME
    valueFrom:
      fieldRef:
        fieldPath: metadata.name
  - name: MY_POD_NAMESPACE
    valueFrom:
      fieldRef:
        fieldPath: metadata.namespace
```

**Debugging:**
- Exec into pod: `kubectl exec <pod> -- env`
- Check pod spec env/envFrom: `kubectl get pod <pod> -o yaml`
- Verify ConfigMap/Secret data matches expected keys
