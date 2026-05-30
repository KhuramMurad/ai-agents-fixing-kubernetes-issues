# Storage Issues

## PersistentVolumeClaim Pending

PVC remains in Pending state because no suitable PV exists.

**Common causes:**
- No StorageClass defined or default StorageClass missing
- StorageClass provisioner not installed (e.g., CSI driver missing)
- Insufficient storage capacity in the cluster
- Access modes mismatch (ReadWriteOnce vs ReadWriteMany)
- Volume type not supported by the provisioner

**Symptoms:**
- `kubectl get pvc` shows status `Pending`
- Pod events show `FailedMount` or `PersistentVolumeClaim is not bound`
- StorageClass missing or not found

**Debugging steps:**
1. `kubectl describe pvc <pvc-name>` — check events
2. `kubectl get storageclass` — verify StorageClass exists
3. Check StorageClass provisioner: `kubectl describe storageclass <name>`
4. Verify CSI driver pods if applicable: `kubectl get pods -n <csi-namespace>`
5. Check available PVs: `kubectl get pv`

## Volume Mount Failures

Pods fail to start because volumes cannot be mounted.

**Common causes:**
- HostPath directory doesn't exist on the node
- Permission issues with host-mounted volumes
- NFS/network storage unreachable
- SELinux or AppArmor blocking mounts
- SubPath not found in the volume

**Symptoms:**
- Pod stuck in `ContainerCreating` or `PodInitializing`
- Events show `FailedMount` with specific error
- Application logs show "permission denied"

**Solutions:**
- Create host directories before pod creation
- Adjust fsGroup and runAsUser in pod securityContext
- Verify NFS/CIFS exports are reachable
- Check SELinux contexts: `ls -Z <mount-path>`
- Use `kubectl debug` to inspect node mount points

## Persistent Volume Retention Issues

PVC/PV lifecycle and data persistence issues.

**Common scenarios:**
- PVC deleted but PV not reclaimed (Retain policy)
- Recycle policy deprecated in newer versions
- Delete policy causes data loss when PVC is deleted

**PV reclaim policies:**
- Retain — PV kept after PVC deletion, manual reclamation needed
- Delete — PV and underlying storage deleted automatically
- Recycle — deprecated, basic scrub (rm -rf /volume/*)

**Best practices:**
- Use Retain for production data
- Implement backup solutions for persistent data
- Use CSI snapshots for volume backups
- Set reclaim policy based on data criticality
