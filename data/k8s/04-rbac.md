# RBAC and Authorization Issues

## Forbidden / Unauthorized Errors

API requests fail with 403 Forbidden because the subject lacks permissions.

**Common causes:**
- Missing or incorrect Role/ClusterRole definitions
- Missing or incorrect RoleBinding/ClusterRoleBinding
- ServiceAccount doesn't have required permissions
- Subject name or namespace mismatch in binding
- Leadership changes or role updates not applied

**Symptoms:**
- `kubectl` commands fail with "Error from server (Forbidden)"
- Application logs show 403 HTTP responses
- Controller manager logs show authorization failures

**Debugging steps:**
1. Check who you are: `kubectl auth whoami`
2. Check effective permissions: `kubectl auth can-i <verb> <resource>`
3. Check if using ServiceAccount: `kubectl get pod <pod-name> -o yaml | grep serviceAccountName`
4. List bindings: `kubectl get rolebindings,clusterrolebindings -A`
5. Check Role/ClusterRole rules: `kubectl get clusterrole <name> -o yaml`

## ServiceAccount Issues

Pods cannot authenticate to the Kubernetes API server.

**Common issues:**
- Default ServiceAccount lacks permissions
- Custom ServiceAccount not specified in pod spec
- ServiceAccount deleted but referenced by pod
- Token volume mount issues

**Best practices:**
- Create dedicated ServiceAccounts per application
- Use least-privilege RBAC rules
- Set automountServiceAccountToken: false when not needed
- Use bound service account tokens in K8s 1.21+

## RoleBinding Scope Confusion

Mixing RoleBindings (namespace-scoped) and ClusterRoleBindings (cluster-scoped).

**Common mistakes:**
- Using ClusterRoleBinding when only namespace-level access is needed
- Forgetting that RoleBinding in namespace X doesn't grant access in namespace Y
- Binding a ClusterRole with a RoleBinding (works) vs ClusterRoleBinding (grants cluster-wide)

**Debugging:**
- Check binding scope: `kubectl get rolebinding -A` vs `kubectl get clusterrolebinding`
- Verify binding subject names and types
- Use `kubectl auth can-i --list` for comprehensive permission check
