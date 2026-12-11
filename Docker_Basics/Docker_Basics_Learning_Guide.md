# Docker Basics: From Dockerfile to Docker Compose

A beginner-friendly recap of the Docker concepts and practical work we covered, using your visit-counter app.

## 1. The big picture

Docker packages applications so they can run in a consistent environment.

- **Dockerfile:** instructions for building an image.
- **Image:** the packaged template for an application.
- **Container:** a running instance created from an image.
- **Port mapping:** connects a port on your computer to a port inside the container.
- **Volume:** storage managed separately from a container, used to keep data.
- **Docker Compose:** reads a YAML file that describes how to build and run one or more containers.

~~~text
Dockerfile + app files
        │ docker build
        ▼
      Image
        │ docker run or docker compose up
        ▼
    Container
      ├── port mapping lets your computer reach the app
      └── volume keeps app data when a container is removed
~~~

## 2. Image and container

An **image** is a packaged template. A **container** is a running instance made from that template. One image can be used to create multiple containers.

In our example:

- Image: volume-demo (or the image Compose built, docker_learning-visit-counter)
- Container: a running copy of the visit-counter app
- Volume: storage containing the counter file

The image is the package Docker uses; the container is the running app.

## 3. Docker registry

A **registry** stores Docker images so they can be downloaded or shared. Docker Hub is one example; organizations can use private registries.

~~~text
Build image locally → push image to a registry → another machine pulls it → start a container
~~~

A registry stores images. It does not run the application.

## 4. Dockerfile: instructions for building an image

A Dockerfile is a text file named exactly Dockerfile, with no file extension.

Our example:

~~~dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY app.py .
EXPOSE 5000
CMD ["python", "app.py"]
~~~

- **FROM python:3.12-slim** — start with an image that includes Python.
- **WORKDIR /app** — use /app as the working folder inside the image.
- **COPY app.py .** — copy app.py from the project folder into /app inside the image.
- **EXPOSE 5000** — document that the app is expected to listen on container port 5000. This does not publish the port to your computer.
- **CMD ["python", "app.py"]** — run the Python app when a container starts from the image.

The Dockerfile describes how to build an image. It does not start a container.

## 5. Build an image

Your project folder is:

~~~text
C:\CSCFrameworkUAT\Amar\Project_A\Docker_Learning\
├── Dockerfile
├── app.py
└── compose.yaml
~~~

In PowerShell:

~~~powershell
cd C:\CSCFrameworkUAT\Amar\Project_A\Docker_Learning
docker build -t volume-demo .
~~~

Command breakdown:

- **cd ...** — move PowerShell into the project folder.
- **docker build** — build an image using the Dockerfile.
- **-t volume-demo** — tag/name the image volume-demo.
- **.** — use the current folder as the build context. Docker can use files in this folder, including app.py.

The dot means “use this folder.” Building creates an image; it does not start a container.

## 6. Ports: connect your computer to the app

The app listens on port 5000 inside the container. Docker maps a port on your computer to that port inside the container.

The format is:

~~~text
-p COMPUTER_PORT:CONTAINER_PORT
~~~

Our example:

~~~powershell
docker run -p 8081:5000 volume-demo
~~~

This means:

~~~text
Your computer:8081 → container:5000 → app
~~~

Open http://localhost:8081 in your browser.

Other examples:

| Mapping | Meaning |
|---|---|
| -p 8081:5000 | Computer port 8081 connects to app port 5000 in the container |
| -p 8080:8000 | Computer port 8080 connects to app port 8000 in the container |
| -p 3000:3000 | Port 3000 on the computer connects to port 3000 in the container |

The app must actually listen on the container port. Our app listens on 5000 and binds to 0.0.0.0 so it can receive connections through the container network. EXPOSE documents a port; -p publishes the connection to the computer.

## 7. Volumes: keep data when containers are replaced

A container has its own writable storage. If an app saves important files only there, those files may be lost when that container is removed.

A **named volume** is storage Docker manages separately from the container. The app must write files into the container folder where the volume is mounted.

Our app writes the visit count to:

~~~text
/app/data/visits.txt
~~~

This option connects a named volume to that folder:

~~~powershell
-v appdata:/app/data
~~~

- **appdata** — the named volume Docker manages.
- **/app/data** — the folder inside the container where the app saves the counter file.

~~~text
Docker-managed volume appdata → container folder /app/data → app writes visits.txt
~~~

The volume preserves only the files stored under its mounted folder. If the app writes to another location, the volume will not preserve that file. Docker manages the volume's actual storage location on your computer; normally you refer to the volume by name.

Example:

~~~powershell
docker run -d --name visit-counter -p 8081:5000 -v appdata:/app/data volume-demo
~~~

- **docker run** — create and start a container.
- **-d** — run it in the background.
- **--name visit-counter** — give the container this name.
- **-p 8081:5000** — map computer port 8081 to container port 5000.
- **-v appdata:/app/data** — mount the volume at the app’s data folder.
- **volume-demo** — use this image.

What happens to the count:

- Recreate a container and attach the same appdata volume: the count continues.
- Attach a new, empty volume: the app starts a new count in that volume.
- Attach no volume: a newly created container has no saved count file, so this app starts at zero. The old appdata volume still contains its old count.

## 8. Check the running app

Open this in a browser:

~~~text
http://localhost:8081
~~~

Or test it in PowerShell:

~~~powershell
Invoke-WebRequest http://localhost:8081
~~~

Our successful response included:

~~~text
StatusCode : 200
Content    : Hello! This page has been visited 3 time(s).
~~~

HTTP status 200 means the request succeeded. Refreshing the page makes another request and increases the count.

Useful inspection commands:

- **docker ps** — list running containers.
- **docker ps -a** — list running and stopped containers.
- **docker logs visit-counter** — show messages from that container, including HTTP requests.
- **docker port visit-counter** — show the container’s published ports.
- **Invoke-WebRequest http://localhost:8081** — request the local app from PowerShell.

The app logs showed GET requests with status 200, and PowerShell received the page with status 200.

## 9. Remove a container and volume

For a container started directly with docker run:

~~~powershell
docker stop visit-counter
docker rm visit-counter
~~~

- **docker stop** — stop the running container.
- **docker rm** — remove that stopped container.
- The named volume appdata remains unless you explicitly delete it.

To delete the volume and its saved count, after no container is using it:

~~~powershell
docker volume rm appdata
~~~

This permanently deletes the saved data. Do this only when you intend to erase it.

## 10. Docker Compose

Docker Compose puts container settings in a file named compose.yaml. Compose reads that file so you do not need to repeat a long docker run command.

Your Compose configuration uses the existing volume named exactly appdata:

~~~yaml
services:
  visit-counter:
    build: .
    ports:
      - "8081:5000"
    volumes:
      - appdata:/app/data

volumes:
  appdata:
    external: true
    name: appdata
~~~

Explanation:

- **services** — list the applications Compose should run.
- **visit-counter** under services — the service name.
- **build: .** — build from the Dockerfile in the current project folder.
- **ports** — publish computer port 8081 to container port 5000.
- **volumes** under the service — mount the volume at /app/data.
- **volumes** at the top level — describe which named volume Compose should use.
- **external: true** — tell Compose the volume already exists and should be reused.
- **name: appdata** — use the exact Docker volume name appdata.

Indentation matters: external and name must be nested under the top-level appdata entry.

Start it from the folder containing compose.yaml:

~~~powershell
docker compose up --build -d
~~~

- **docker compose up** — read compose.yaml and start its services.
- **--build** — build the image from the Dockerfile first.
- **-d** — run the container in the background.

Check it:

~~~powershell
docker compose ps
~~~

This lists Compose containers, status, and port mappings. Your output showed:

~~~text
NAME                              IMAGE                           SERVICE         STATUS
docker_learning-visit-counter-1   docker_learning-visit-counter   visit-counter   Up
~~~

Compose generated the container name. You did not write the full name in compose.yaml:

- **docker_learning** — project name, derived from the project folder name.
- **visit-counter** — service name from compose.yaml.
- **1** — first container instance for that service.

The image name docker_learning-visit-counter was generated from the project and service because the Compose file used build: . without an explicit image name. You can set an image name explicitly with an image field if you want.

Stop the Compose app:

~~~powershell
docker compose down
~~~

This stops and removes the Compose container and its network. It keeps named volumes. Since appdata is declared external, Compose does not delete it, including when using docker compose down -v. To delete this external volume, bring the Compose container down, then explicitly run docker volume rm appdata.

## 11. Our practical exercise, in order

1. Created Dockerfile and app.py in Docker_Learning.
2. Built an image.
3. Started the visit-counter app and mapped computer port 8081 to container port 5000.
4. Connected the appdata volume to /app/data.
5. Opened the app and confirmed it returned HTTP 200.
6. Removed and recreated a container with the same volume; the count continued.
7. Saved compose.yaml and configured Compose to reuse the existing appdata volume.
8. Started the app with docker compose up --build -d.
9. Checked docker compose ps and tested with Invoke-WebRequest; the count increased.
10. Ran docker compose down to stop and remove the Compose container while retaining the external volume.

## 12. Quick reference

| Goal | Command |
|---|---|
| Move to the project folder | cd C:\CSCFrameworkUAT\Amar\Project_A\Docker_Learning |
| Build image from current folder | docker build -t volume-demo . |
| Run container with port and volume | docker run -d --name visit-counter -p 8081:5000 -v appdata:/app/data volume-demo |
| List running containers | docker ps |
| List all containers | docker ps -a |
| View container logs | docker logs visit-counter |
| Test app from PowerShell | Invoke-WebRequest http://localhost:8081 |
| Start Compose app | docker compose up --build -d |
| Check Compose services | docker compose ps |
| Stop/remove Compose container and network | docker compose down |
| Delete named volume and its data | docker volume rm appdata |

## 13. Remember these points

- A Dockerfile builds an image; it does not start a container.
- docker run starts a container from an image.
- Docker Compose reads compose.yaml to build and start configured services.
- Port mapping order is computer-port:container-port.
- A volume keeps data only when the app writes to the mounted folder.
- Reusing the same volume preserves its files; a new empty volume has no old count.
- Compose may generate container and image names using the project and service names.
- docker compose down keeps named volumes. Deleting a volume deletes its saved data.

