# Lesson 01: Set up tools and your first cluster

**Status:** In progress
**Started:** 2026-12-06
**Branch:** `lesson/01-kubectl-setup`

---

## 1. Goal

Install the tools, create a local Kubernetes cluster on your laptop, and check that it works.

## 2. Why we need this

Kubernetes is controlled through an API. You need two things:

- A **cluster** to talk to (we use kind, which runs Kubernetes inside Docker).
- A **client** to send commands (we use kubectl).

Without both, you can read about Kubernetes but cannot practice it.

## 3. Tools

| Tool | What it does | Why we use it |
|---|---|---|
| Docker Desktop | Runs containers | kind uses it to run the cluster node |
| kubectl | Sends commands to the cluster | Used in every lesson |
| kind | Creates a cluster inside Docker | Free, fast to create and delete |

## 4. Steps I completed

1. **Checked Docker**

   ```powershell
   docker --version
   docker run hello-world
   ```

   Expected: `Hello from Docker!`

2. **Installed kubectl**

   ```powershell
   winget install -e --id Kubernetes.kubectl
   ```

   Result: `kubectl` v1.37.3 installed.

3. **Fixed the old kubectl conflict**

   Docker Desktop had its own older kubectl (v1.34.1) first in PATH. Instead of deleting Docker's copy, I added a PowerShell function to choose the new one:

   ```powershell
   Add-Content $PROFILE 'function k8s137 { $env:Path = "C:\Users\Amar\AppData\Local\Microsoft\WinGet\Packages\Kubernetes.kubectl_Microsoft.Winget.Source_8wekyb3d8bbwe;" + $env:Path }'
   ```

   Run `k8s137` in a new PowerShell window to use v1.37.3.

4. **Installed kind**

   ```powershell
   winget install -e --id Kubernetes.kind
   kind version
   ```

   Result: `kind v0.33.0`

5. **Created the cluster**

   ```powershell
   kind create cluster --name lab
   kubectl get nodes
   ```

   Result:

   ```
   NAME                STATUS   ROLES           AGE   VERSION
   lab-control-plane   Ready    control-plane   37s   v1.37.0
   ```

6. **Checked the system pods**

   ```powershell
   kubectl get pods -A
   ```

   Result: 9 pods in `kube-system` and `local-path-storage`, all `Running`. These are the Kubernetes parts running as pods.

## 5. What I learned

- A **cluster** has a **control plane** (the brain) and **worker nodes** (where apps run).
- In kind, the whole cluster runs as one Docker container: `lab-control-plane`.
- **kubectl** talks to the **API server**, which is the front door of the cluster.
- **kind** writes the cluster login into your kubeconfig file and sets the context to `kind-lab`.

## 6. Security notes

- The kubeconfig file (`C:\Users\<you>\.kube\config`) holds login keys. Never share it or commit it.
- `docker ps` showed the API port as `127.0.0.1:65070`. Only your laptop can reach it, which is the safe default.

## 7. Troubleshooting log

| Problem | Cause | Fix |
|---|---|---|
| `failed to connect to the docker API ... dockerDesktopLinuxEngine` | Docker Desktop was still starting | Open Docker Desktop, wait for "Engine running", retry |
| `kubectl version` shows old version after install | Docker's older kubectl comes first in PATH | Use the `k8s137` function (step 3) |
| `.gitignore` shows as `gitignore` in Windows | The downloaded file lost its leading dot | `Rename-Item -Path gitignore -NewName .gitignore` |
| `git init` asks "Choose hash algorithm" | Git offers SHA-1 or SHA-256 | Choose `sha1` to match GitHub |

## 8. Hands-on task (next)

Deploy one app and watch it:

```powershell
kubectl create deployment hello --image=nginx
kubectl get pods
kubectl describe pod <POD_NAME>
kubectl delete pod <POD_NAME>
kubectl get pods
```

**Expected:**
- After `create`, one pod named `hello-...` appears and becomes `Running`.
- After `delete pod`, a **new** pod with a different name appears. The Deployment created it.

Record your output in the **Results** section below.

## 9. Results

_To be filled after the hands-on task._

## 10. Interview questions

1. What is the difference between a control plane and a worker node?
2. What does the kubelet do?
3. If you delete a pod that belongs to a Deployment, why does a new one appear?
4. Why is kubeconfig a security risk?

## 11. Next lesson

Lesson 02: Pods, Deployments and Services.
