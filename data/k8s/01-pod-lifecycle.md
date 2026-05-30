# Pod Lifecycle Issues

## CrashLoopBackOff

A pod enters CrashLoopBackOff when a container repeatedly crashes and Kubernetes backs off from restarting it.

**Common causes:**
- Application code errors or unhandled exceptions
- Missing environment variables or configuration
- Incorrect command or entrypoint arguments
- Liveness/readiness probe failures

**Symptoms:**
- `kubectl get pods` shows status `CrashLoopBackOff`
- Container restart count increases
- Pod may show `Error` or `CreateContainerError`

**Debugging steps:**
1. `kubectl logs <pod-name>` — check application logs
2. `kubectl describe pod <pod-name>` — check events and container state
3. Verify environment variables and ConfigMap/Secret references
4. Check if the image exists and is pullable

## OOMKilled

OOMKilled means a container exceeded its memory limit and was terminated by the kernel.

**Symptoms:**
- Pod status shows OOMKilled
- Container restart reason is OOMKilled
- `dmesg` shows out-of-memory killer invoked

**Solutions:**
- Increase memory limits in the pod spec
- Profile application memory usage
- Add memory requests to guarantee allocation
- Consider memory limits in the same order of magnitude as requests

## ImagePullBackOff / ErrImagePull

The kubelet cannot pull the container image from the registry.

**Common causes:**
- Image name or tag is incorrect
- Registry requires authentication
- Registry DNS resolution failure
- Image does not exist in the registry

**Solutions:**
- Verify image name and tag spelling
- Check imagePullSecrets for private registries
- Verify registry DNS and network connectivity
- Ensure the image was pushed to the registry

## CreateContainerError

The container runtime failed to create the container.

**Common causes:**
- Invalid container command or arguments
- Missing volumes or volume mounts
- Container runtime issues

**Solutions:**
- Check `kubectl describe pod` for specific error messages
- Verify volume and mount paths exist
- Ensure container runtime is healthy on the node
