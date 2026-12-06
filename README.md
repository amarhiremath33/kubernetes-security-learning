# Kubernetes Security Learning (2027)

A beginner-friendly, hands-on guide to Kubernetes, built step by step for a career in **DevSecOps, Application Security (AppSec), Cloud Security and Product Security**.

Every topic follows the same pattern: the problem, a simple explanation, a diagram, a hands-on lab, the security angle, and interview questions.

---

## Table of contents

1. [Docker in 5 minutes](#1-docker-in-5-minutes)
2. [Big picture: Kubernetes architecture](#2-big-picture-kubernetes-architecture)
3. [Core Kubernetes objects](#3-core-kubernetes-objects)
4. [kubectl cheat sheet](#4-kubectl-cheat-sheet)
5. [Lab setup on Windows](#5-lab-setup-on-windows)
6. [Learning path (folder structure)](#6-learning-path-folder-structure)
7. [Security rules for this repo](#7-security-rules-for-this-repo)
8. [Glossary](#8-glossary)
9. [Quick interview answers](#9-quick-interview-answers)

---

## 1. Docker in 5 minutes

You need Docker before Kubernetes, because Kubernetes runs containers.

| Word | Simple meaning | Analogy |
|---|---|---|
| **Image** | A packaged copy of an app and everything it needs | A recipe box with all ingredients |
| **Container** | A running copy of an image | A meal cooked from that recipe |
| **Registry** | A store where images are kept (Docker Hub is the most common) | A library of recipe boxes |

Two commands you already ran:

```powershell
docker --version          # checks Docker is installed
docker run hello-world    # downloads an image and runs it as a container
```

**Why Kubernetes needs this:** Kubernetes does not run your app directly. It runs **containers**, and each container starts from an **image**.

**Docker alone vs Kubernetes**

| | Docker | Kubernetes |
|---|---|---|
| Runs containers | Yes, on one machine | Yes, across many machines |
| If a machine dies | Containers on it stop | Containers are restarted on other machines |
| Health checks and restarts | Limited | Built in |
| Scaling (3 copies, then 10) | Manual | Automatic or with one command |

---

## 2. Big picture: Kubernetes architecture

A Kubernetes **cluster** has two halves:

- **Control plane:** the brain. It makes decisions and stores the cluster's state.
- **Worker nodes:** the hands. They run your apps.

```mermaid
flowchart TB
    YOU["You<br/>kubectl command"] --> API

    subgraph CP["Control plane (the brain)"]
        API["API server<br/>front desk"]
        ETCD["etcd<br/>database of cluster state"]
        SCH["Scheduler<br/>picks which node runs a pod"]
        CM["Controller manager<br/>fixes differences from what you asked"]
        API <--> ETCD
        SCH --> API
        CM --> API
    end

    subgraph W1["Worker node 1"]
        K1["kubelet<br/>node agent"]
        R1["containerd<br/>starts containers"]
        KP1["kube-proxy<br/>network routing"]
        P1["Pod A"]
        P2["Pod B"]
        K1 --> R1 --> P1
        R1 --> P2
    end

    subgraph W2["Worker node 2"]
        K2["kubelet"]
        R2["containerd"]
        P3["Pod C"]
        K2 --> R2 --> P3
    end

    API --> K1
    API --> K2
```

### What each part does

| Part | Where it runs | Job | Analogy |
|---|---|---|---|
| **API server** | Control plane | Receives every request (from `kubectl` and other parts) | Front desk |
| **etcd** | Control plane | Stores everything the cluster knows | Filing cabinet |
| **Scheduler** | Control plane | Decides which node a new pod goes to | Assigner |
| **Controller manager** | Control plane | Watches and fixes differences ("you asked for 3 copies, only 2 run, start 1 more") | Watcher |
| **kubelet** | Every worker node | Gets instructions from the API server and reports status back | Branch manager |
| **containerd** | Every worker node | Actually starts and stops containers (Docker uses the same engine underneath) | Worker |
| **kube-proxy** | Every worker node | Routes network traffic to the right pod | Traffic police |

### What happens when you run a command

Example: `kubectl create deployment hello --image=nginx`

1. `kubectl` sends the request to the **API server**.
2. The API server saves the request in **etcd**.
3. The **controller manager** sees "one copy is needed" and creates a pod request.
4. The **scheduler** picks a node with free space.
5. The **kubelet** on that node sees the instruction.
6. **containerd** downloads the image and starts the container.
7. The kubelet reports back: the pod is **Running**.

---

## 3. Core Kubernetes objects

Objects are the "things" you describe in YAML and send to the cluster.

### Pod
- **What:** The smallest unit Kubernetes runs. A pod wraps one or more containers.
- **Analogy:** A seat on a bus. The container is the passenger.
- **Each pod gets its own IP address.** That IP changes when the pod is replaced.

### Node
- **What:** A computer (real or virtual) that runs pods.
- **In our lab:** one node, named `lab-control-plane`.

### ReplicaSet
- **What:** Keeps a set number of identical pods running.
- **Analogy:** "Always keep 3 waiters on duty."

### Deployment
- **What:** Manages a ReplicaSet. It handles updates and rollbacks.
- **Analogy:** The shift supervisor who hires replacements and runs new versions safely.

### Service
- **What:** A stable name and address in front of pods. Pods come and go, but a Service stays the same.
- **Analogy:** A reception desk. Visitors ask for "sales," and the desk sends them to whichever salesperson is free.

### Namespace
- **What:** A way to split one cluster into groups (for example `dev`, `test`, `prod`).
- **Analogy:** Rooms in an office building.

### ConfigMap
- **What:** Stores normal settings (not passwords) for an app.

### Secret
- **What:** Stores sensitive values like passwords and API keys.
- **Security warning:** Secrets are only **base64-encoded**, not encrypted by default. Base64 is not security. We cover this in the security phase.

### Quick example: a Deployment in YAML

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: hello
spec:
  replicas: 3              # keep 3 pods running
  selector:
    matchLabels:
      app: hello
  template:
    metadata:
      labels:
        app: hello         # label used to find these pods
    spec:
      containers:
      - name: web
        image: nginx       # the image to run
```

Apply it with:

```powershell
kubectl apply -f deployment.yaml
```

---

## 4. kubectl cheat sheet

| Command | What it does |
|---|---|
| `kubectl version --client` | Shows your kubectl version |
| `kubectl cluster-info` | Shows where the cluster API is |
| `kubectl get nodes` | Lists nodes |
| `kubectl get pods` | Lists pods in the default namespace |
| `kubectl get pods -A` | Lists pods in all namespaces |
| `kubectl get all` | Lists common objects in the default namespace |
| `kubectl create deployment NAME --image=IMAGE` | Creates a deployment from an image |
| `kubectl apply -f FILE.yaml` | Creates or updates objects from a YAML file |
| `kubectl describe pod POD_NAME` | Shows details and recent events (first step when troubleshooting) |
| `kubectl logs POD_NAME` | Shows the app's logs |
| `kubectl delete pod POD_NAME` | Deletes a pod (a Deployment creates a new one) |
| `kubectl config current-context` | Shows which cluster kubectl is talking to |

**Never run this and share the output:** `kubectl config view --raw` (it shows login keys).

---

## 5. Lab setup on Windows

| Tool | Why we need it |
|---|---|
| **Docker Desktop** | Runs containers. Keep it open during labs. |
| **kubectl** | The command-line tool that talks to Kubernetes |
| **kind** | Creates a small Kubernetes cluster inside Docker, on your laptop |

Create the lab cluster:

```powershell
kind create cluster --name lab
kubectl get nodes
```

Delete the lab when you are done (frees RAM and disk space):

```powershell
kind delete cluster --name lab
```

**Docker Desktop's built-in Kubernetes** (in the Docker side panel) is not used in this course. kind is easier to reset.

**Keep your laptop space in mind.** Delete old clusters you do not use.

---

## 6. Learning path (folder structure)

```
kubernetes-security-learning/
├── README.md                  <- this file
├── docs/                      <- short theory notes and diagrams
├── 01-fundamentals/           <- pods, deployments, services, kubectl
├── 02-operations/             <- troubleshooting, probes, storage, scaling
├── 03-networking/             <- services, DNS, network policies
├── 04-security/               <- RBAC, pod security, secrets, network security
├── 05-devsecops-cicd/         <- image scanning, policy as code, pipelines
├── 06-appsec/                 <- vulnerable API lab, OWASP risks in Kubernetes
└── 07-product-security/       <- threat modeling, assessment report
```

Each lab folder will have:
- `README.md` (what the problem is, setup, steps, expected output)
- YAML files used in the lab
- A **Remediation** section and a **Verification** section

---

## 7. Security rules for this repo

- **Never commit** your kubeconfig file (`C:\Users\<you>\.kube\config`). It holds login keys.
- **Never commit** real passwords, tokens, or certificates.
- **Never commit** secrets to Git. Even if you delete them later, they stay in Git history.
- Use `.gitignore` (included in this repo) to block common secret files.
- Run intentionally vulnerable labs **only on your own laptop**, never on a public server.

---

## 8. Glossary

| Term | Meaning |
|---|---|
| Cluster | A group of nodes managed by one control plane |
| Control plane | The part of Kubernetes that makes decisions |
| Node | A worker machine that runs pods |
| Pod | Smallest unit that Kubernetes runs; wraps containers |
| Container | A running app packaged with its dependencies |
| Image | The packaged template a container starts from |
| Deployment | Manages pods and updates them safely |
| Service | Stable address in front of pods |
| Namespace | A group or room inside a cluster |
| kubeconfig | File that tells kubectl how to log in to clusters |
| YAML | Text format used to describe Kubernetes objects |
| Label | A tag on an object, used to find it (`app: hello`) |
| RBAC | Who is allowed to do what in the cluster (covered in security phase) |

---

## 9. Quick interview answers

**Q: What is Kubernetes?**
A system that runs containers across many machines, keeps the desired number of copies running, and replaces failed copies automatically.

**Q: Docker vs Kubernetes?**
Docker builds and runs containers, usually on one machine. Kubernetes manages containers across many machines, with health checks, scaling, and self-healing.

**Q: What is the control plane?**
The brain of the cluster: API server, etcd, scheduler, and controller manager.

**Q: What does the kubelet do?**
It runs on each worker node, receives instructions from the API server, starts containers through the container runtime, and reports status back.

**Q: What happens if a node crashes?**
The controller notices, and the scheduler starts replacement pods on healthy nodes. The old pods are not moved; new ones are created with new names and IPs.

---

## Git setup (PowerShell 7 or Git Bash)

Run these from the project folder:

```powershell
cd E:\claude_projects\Kubernetes_2027

git init
git branch -M main

git config user.name "Your Name"
git config user.email "your-email@example.com"

git add README.md .gitignore
git commit -m "Initial commit: Kubernetes basics guide and gitignore"
```

Create an empty public repo on GitHub first: go to https://github.com/new, name it `kubernetes-security-learning`, set it to **Public**, and do **not** tick "Add a README". Then connect and push:

```powershell
git remote add origin https://github.com/amarhiremath33/kubernetes-security-learning.git
git push -u origin main
```

Check the status anytime:

```powershell
git status
git log --oneline
```
