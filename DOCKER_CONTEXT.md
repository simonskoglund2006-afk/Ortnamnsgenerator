# Docker context: stekloud (`docker-simon`)

How to deploy and run containers on Simon's lab Docker host from this machine,
using a **Docker context over SSH**. Written for humans and for Claude. Follow
the rules here when writing compose files for this host.

> Facts below were collected from the live host on 2026-12-19. The host also
> has its own docs in `/opt/simon/` (`README.md`, `DEPLOYING.md`,
> `DEPLOY_CONTEXT.md`), version-controlled in
> `github.com/simonskoglund2006-afk/stekloud-infra`.

---

## 1. The target environment

| Item | Value |
|------|-------|
| SSH | `ssh root@dlnd.co -p 822` (key-only, no passwords). On the LAN: `root@192.168.4.10:22` |
| Hostname | `docker-simon` (Proxmox LXC container, kernel `7.0.2-6-pve`) |
| OS | Ubuntu 26.04 LTS, amd64 |
| Resources | 4 vCPU · 32 GiB RAM · **no swap** · 50 GB disk (ZFS subvol) |
| Docker | Engine 29.7.1 · Compose v5.4.0 (no `/etc/docker/daemon.json`, so defaults apply) |
| Reverse proxy | Traefik v3.7, compose project `traefik` in `/opt/simon/traefik` |
| Shared network | external bridge network **`proxy`** |
| Public domain | `*.simon.dlnd.co` (HTTPS terminated upstream) |
| Apps folder | `/opt/simon/apps/<app>/` |
| Data folder | `/opt/simon/data/<app>/` (raw datasets, not in git) |
| Firewall | ufw: only OpenSSH allowed, rate-**LIMIT**ed. Port 80 is published by Docker |
| Hardening | fail2ban (5 failures / 10 min → 1 h ban, escalating to 1 week), `MaxAuthTries 3` |

### How web traffic reaches a container

```
Internet ──https──▶ household edge nginx (192.168.5.2, terminates TLS for *.simon.dlnd.co)
         ──http───▶ Traefik on docker-simon :80 (routes by Host header)
         ──http───▶ your container, over the `proxy` network
```

TLS is handled upstream. On this host everything is plain HTTP on the `web`
entrypoint. Never configure certificates, ACME, `certresolver` or `websecure`.

### What is already running (don't collide with these)

| Compose project | Hostname | Notes |
|-----------------|----------|-------|
| `traefik` | `traefik.simon.dlnd.co` | dashboard, basic auth (user `simon`) |
| `hello` | `hello.simon.dlnd.co` | demo/template (`nginxdemos/hello`) |
| `whoami` | `whoami.simon.dlnd.co` | request echo |
| `plantraw` | `plantraw.simon.dlnd.co` | FastAPI on :8000, IP-allowlisted; volumes `plantraw_models`, `plantraw_output` |
| `ortsnamn` | `ortsnamn.simon.dlnd.co` | this repo's `api/` (FastAPI on :8000, stub), in `/opt/simon/apps/ortsnamn`, **public** |

Router, service and middleware names in Traefik labels are **global** across
all projects. Choose a unique slug for each new app.

---

## 2. One-time setup: the Docker context

Prerequisites on this Windows machine:
- The Docker CLI. Docker Desktop doesn't need to be running, because the remote daemon does the work.
- The Windows OpenSSH client (`C:\Windows\System32\OpenSSH\ssh.exe`). Docker calls `ssh` from `PATH`.
- Your SSH key in `~/.ssh` and its public half in `/root/.ssh/authorized_keys` on the host.

Make SSH non-interactive first. Add this to `~/.ssh/config`
(`C:\Users\simon\.ssh\config`):

```sshconfig
Host stekloud
    HostName dlnd.co
    Port 822
    User root
    IdentityFile ~/.ssh/id_ed25519      # adjust to your key
    ServerAliveInterval 30
```

Check it: `ssh stekloud hostname` should print `docker-simon` with no prompts.
The first connection asks you to accept the host key. Do that once by hand,
because Docker can't answer the prompt.

Create the context:

```powershell
docker context create stekloud --description "docker-simon via dlnd.co:822" --docker "host=ssh://stekloud"
# or without the ssh alias:
docker context create stekloud --docker "host=ssh://root@dlnd.co:822"
```

Use it:

```powershell
docker --context stekloud ps          # one-off (safest: explicit every time)
$env:DOCKER_CONTEXT = "stekloud"      # this PowerShell session only
docker context use stekloud           # global default; remember to switch back!
docker context use default            # back to local Docker Desktop
docker context ls                     # * marks the active one
```

> ⚠️ `docker context use` is global and persistent. While it's active, every
> `docker` command in every terminal hits the **server**, including
> `docker system prune` and `docker compose down -v`. Prefer `--context stekloud`
> or `$env:DOCKER_CONTEXT` for anything destructive.

---

## 3. Gotchas specific to remote contexts

1. **SSH rate limit.** Every `docker` CLI call opens a **new SSH connection**.
   ufw `LIMIT` blocks an IP that makes ≥ 6 new SSH connections within 30 s. The
   symptom is `banner exchange: Connection to UNKNOWN port -1: Connection timed out`.
   It clears by itself after about 30 s. So:
   - Don't run `docker` in tight loops or watch-scripts against this context.
   - Use a single long-lived command (`docker compose logs -f`) instead of
     polling `docker ps`.
   - Windows OpenSSH doesn't support `ControlMaster` multiplexing, so that
     workaround isn't available. For heavy interactive work, `ssh stekloud` and
     run `docker` on the host.
   - Failed key **auth** (not just connections) counts toward fail2ban (5 → 1 h ban).

2. **Build context is uploaded from here.** `docker compose build` /
   `up --build` tars the local build directory and streams it over SSH to the
   remote daemon. Keep a tight `.dockerignore` (`.git`, `__pycache__`, `.venv`,
   datasets, `*.csv` you don't need in the image). Images are built for
   **linux/amd64** on the server.

3. **Compose files and `.env` are read locally.** Variable substitution uses
   the `.env` next to your compose file on *this* machine. `env_file:` contents
   are sent to the remote container. Don't commit `.env`.

4. **Bind mounts resolve on the server, not here.** `./data:/data` would
   mount a Windows path string on the Linux host, which either doesn't exist or
   becomes an empty dir. Instead:
   - use **named volumes** for anything the app writes, or
   - use **absolute server paths** for host data, e.g.
     `/opt/simon/data/<app>:/data:ro`, and upload the data with
     `scp -P 822 -r .\CSV root@dlnd.co:/opt/simon/data/<app>/`.
   - To copy files into a running container: `docker --context stekloud cp file <container>:/path`.

5. **`ports:` publishes on the server.** Port 80 is taken by Traefik. You
   generally shouldn't publish ports at all (see rules). ufw doesn't protect
   Docker-published ports, but the server isn't directly exposed to the
   internet except via the edge nginx and SSH port-forward.

6. **Two ways to deploy, and they shouldn't mix for one app:**
   - **Remote context (from this repo):** fast iteration, no git on the server.
     Compose labels record the *local* working dir, so the server copy in
     `/opt/simon/apps/` won't exist.
   - **On-server (house style):** `git clone` into `/opt/simon/apps/<app>/`,
     then `docker compose up -d --build` over `ssh`. Reproducible and visible to
     anyone on the box. Prefer this for anything long-lived.

   The same `name:` (compose project) deployed from both places fights over
   the same containers.

7. **Resources.** No swap: a container that blows past RAM gets OOM-killed.
   For ML training jobs, set `mem_limit` / `cpus` so one job can't starve
   everything else.

---

## 4. Hard rules for compose files on this host

1. Declare the external network in every compose file:
   ```yaml
   networks:
     proxy:
       external: true
   ```
2. The web-facing service joins `proxy` and carries the labels
   `traefik.enable=true`, a unique `Host(...)` rule, and `entrypoints=web`.
3. If the app listens on anything other than port 80 inside the container, add
   `traefik.http.services.<name>.loadbalancer.server.port=<PORT>`.
   Common ports: FastAPI/uvicorn 8000, Flask 5000, Streamlit 8501, Gradio 7860,
   Node 3000. A wrong or missing port gives a **502**.
4. Don't add a `ports:` mapping to web services. Traefik reaches them over `proxy`.
5. Set `restart: unless-stopped` on every long-running service.
6. Backends (Postgres, Redis, …) go on a private network, get no Traefik labels,
   don't join `proxy`, and persist data in named volumes.
7. Secrets come from `.env` (gitignored). Always ship a `.env.example`.
8. Use either `build: .` (repo has a Dockerfile) or `image: ghcr.io/...`, not both.
9. Don't use HTTPS/TLS/ACME/`certresolver`/`websecure` anywhere.
10. Anything that can modify state (training, settings edits, uploads) must not
    be wide open. Use an IP allowlist (below) or basic auth.

---

## 5. Templates

### A) Single web app from this repo's Dockerfile

```yaml
name: myapp

services:
  myapp:
    build: .
    restart: unless-stopped
    env_file: .env                     # omit if no env vars
    networks: [proxy]
    labels:
      - traefik.enable=true
      - "traefik.http.routers.myapp.rule=Host(`myapp.simon.dlnd.co`)"
      - traefik.http.routers.myapp.entrypoints=web
      - traefik.http.services.myapp.loadbalancer.server.port=8000   # if not 80

networks:
  proxy:
    external: true
```

### B) Web app + Postgres

```yaml
name: myapp

services:
  web:
    build: .
    restart: unless-stopped
    env_file: .env
    depends_on: [db]
    networks: [proxy, internal]
    labels:
      - traefik.enable=true
      - "traefik.http.routers.myapp.rule=Host(`myapp.simon.dlnd.co`)"
      - traefik.http.routers.myapp.entrypoints=web
      - traefik.http.services.myapp.loadbalancer.server.port=8000

  db:
    image: postgres:16
    restart: unless-stopped
    environment:
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: ${POSTGRES_DB}
    volumes: [dbdata:/var/lib/postgresql/data]
    networks: [internal]               # NOT on proxy, NO labels

networks:
  proxy:
    external: true
  internal: {}

volumes:
  dbdata: {}
```
The app reaches the DB at hostname `db`, e.g. `postgresql://user:pass@db:5432/mydb`.

### C) Restrict access by source IP (copied from `plantraw`)

```yaml
    labels:
      # ...router labels as above, plus:
      - traefik.http.routers.myapp.middlewares=myapp-allowlist
      - traefik.http.middlewares.myapp-allowlist.ipallowlist.sourcerange=192.168.0.0/16,193.11.184.0/24
      - traefik.http.middlewares.myapp-allowlist.ipallowlist.ipstrategy.depth=1
```
`depth=1` is required. Every request arrives from the edge nginx (inside
`192.168.0.0/16`), so without it the allowlist would match the proxy and let
the whole internet in. `193.11.184.0/24` is BTH campus Wi-Fi (eduroam NAT). It
admits any device on campus, an accepted risk.

### D) Basic auth instead of an IP allowlist

Generate a hash with `htpasswd -nb user pass`, put it in `.env` as
`MYAPP_AUTH=user:$apr1$...`, then add these labels:
```yaml
      - traefik.http.routers.myapp.middlewares=myapp-auth
      - "traefik.http.middlewares.myapp-auth.basicauth.users=${MYAPP_AUTH:?set MYAPP_AUTH in .env}"
```
In `.env`, leave the `$` unescaped (compose interpolates the variable once).
If you paste a hash directly into a label, double every `$` → `$$`.

### E) Batch/worker job (no web UI)

Leave out the labels and the `proxy` network. Keep outputs in a named volume:
```yaml
services:
  job:
    build: .
    restart: "no"
    mem_limit: 8g
    cpus: 3
    volumes:
      - /opt/simon/data/myapp:/data:ro
      - results:/app/output
volumes:
  results: {}
```
Run it with `docker --context stekloud compose run --rm job`, and get results
with `docker --context stekloud cp <container>:/app/output .` (or mount the volume
in a throwaway container).

---

## 6. Deploy workflows

### Via the remote context (from this machine)

```powershell
docker --context stekloud compose up -d --build     # build + start
docker --context stekloud compose ps
docker --context stekloud compose logs -f           # one connection, fine
docker --context stekloud compose down              # stop (keeps volumes)
```

### On the server (house style, for long-lived apps)

```bash
ssh stekloud
cd /opt/simon/apps
git clone https://<user>:<PAT>@github.com/<user>/<repo>.git myapp   # fine-grained PAT, Contents: read
cd myapp && cp .env.example .env && nano .env
docker compose up -d --build
# update later:
git pull && docker compose up -d --build
```

### Copy a local folder to the server (no git), in a single SSH connection

```bash
# Git Bash, from the folder to deploy:
tar -cf - . | ssh stekloud 'mkdir -p /opt/simon/apps/myapp && cd /opt/simon/apps/myapp && tar --no-same-owner -xf - && docker compose up -d --build'
```
`--no-same-owner` is required. Without it tar tries to apply your Windows
UID/GID, which the unprivileged LXC rejects, and tar exits with an error.

### Verify routing (from the server)

```bash
curl -s -o /dev/null -w '%{http_code}\n' -H 'Host: myapp.simon.dlnd.co' http://localhost/
```
Expect `200`. Then it's live at `https://myapp.simon.dlnd.co`. You don't need
to restart Traefik: it watches Docker and picks up labels automatically.

---

## 7. Troubleshooting

| Symptom | Likely cause |
|---------|--------------|
| `banner exchange ... Connection timed out` | ufw SSH rate limit (too many `docker` calls). Wait ~30 s. |
| `Permission denied (publickey)` | Key not in `authorized_keys`, or wrong `IdentityFile`. Repeated failures lead to a fail2ban ban. |
| `404 page not found` | `Host()` rule doesn't match the URL, the container isn't on `proxy`, or `traefik.enable=true` is missing. |
| `502 Bad Gateway` | Wrong/missing `loadbalancer.server.port`, the app binds to `127.0.0.1` instead of `0.0.0.0`, or the app crashed. |
| `403 Forbidden` | IP allowlist rejected you (check your public IP). |
| Container restarting | `docker --context stekloud compose logs` shows the error. Check for OOM with `docker inspect <c> --format '{{.State.OOMKilled}}'`. |
| Empty data dir in container | Relative bind mount resolved on the server (see §3.4). |
| Traefik dashboard | `https://traefik.simon.dlnd.co`, user `simon`, password in `/opt/simon/traefik/.dashboard-password`. |

---

## 8. Checklist before deploying

- [ ] `networks: proxy: external: true` is declared, and only the web service joins it.
- [ ] Router/service/middleware names and the `Host()` are unique (not `hello`, `whoami`, `plantraw`, `traefik`, `dashboard`).
- [ ] `loadbalancer.server.port` is set if the app isn't on port 80, and the app binds to `0.0.0.0`.
- [ ] No `ports:`, and no TLS/ACME config.
- [ ] `restart: unless-stopped` is set on long-running services.
- [ ] There are no relative bind mounts (named volumes or absolute `/opt/simon/...` paths only).
- [ ] Secrets are in `.env`, and `.env.example` is committed.
- [ ] `.dockerignore` excludes `.git`, `__pycache__`, venvs and large data.
- [ ] Anything state-changing is behind an allowlist or auth.
- [ ] You're on the intended context (`docker context ls`).
