# Running RiverLab on a PC (Windows, Mac or Linux)

RiverLab runs on your own computer: a web app you open in your browser at
**http://localhost:3000**. Nothing is hosted online. The easiest way to run it is with
**Docker**, which starts the database, the solver and the app together with one command.

**You need:** a 64-bit PC with at least **8 GB of RAM** (16 GB is better for big solves) and
about **15 GB of free disk space**. The first start takes **15–40 minutes**, because it
compiles the solver. After that it starts in under a minute.

---

## Step 1: Install Docker

- **Windows 10/11 or Mac:** download and install **Docker Desktop** from
  https://www.docker.com/products/docker-desktop/. On Windows, accept the default "Use WSL 2"
  option; restart the PC if the installer asks. Open Docker Desktop once and wait until it
  says it is running (the whale icon in the taskbar or menu bar stops animating).
- **Linux:** install Docker Engine and the Compose plugin
  (https://docs.docker.com/engine/install/), then add yourself to the `docker` group
  (`sudo usermod -aG docker $USER`) and log out and back in.

**Give Docker enough memory (Windows and Mac):** Docker Desktop → Settings → Resources →
Memory: at least **6 GB**, then "Apply & restart".

## Step 2: Get RiverLab

Either:
- **With Git** (recommended, makes updating easy): install Git from https://git-scm.com/, then
  open a terminal (Windows: **PowerShell**; Mac: **Terminal**) and run:
  ```
  git clone https://github.com/DentedCrepe/RiverLabs.git
  cd RiverLabs
  ```
- **Without Git:** on https://github.com/DentedCrepe/RiverLabs click **Code → Download ZIP**,
  unzip it, and open a terminal in the unzipped folder (Windows: open the folder, then
  right-click in it → "Open in Terminal").

(The repository must be shared with you, or public, for either to work.)

## Step 3: Create your settings file

In the RiverLab folder, copy the example settings:

- Windows (PowerShell): `Copy-Item .env.example .env`
- Mac / Linux: `cp .env.example .env`

Open `.env` in a text editor (Windows: `notepad .env`; Mac: `open -e .env`) and change the
database password. It appears **three times**; use the same new password in all three places:
```
POSTGRES_PASSWORD=change-me-local-only
RIVERLAB_DATABASE_URL=postgresql+psycopg://riverlab:change-me-local-only@localhost:5432/riverlab
RIVERLAB_TEST_DATABASE_URL=postgresql+psycopg://riverlab:change-me-local-only@localhost:5432/riverlab_test
```
Use letters and numbers only (no `@`, `:` or `/`). Save the file.

## Step 4: Start it

In the terminal, in the RiverLab folder:
```
docker compose up --build
```
The first time this downloads and compiles everything (15–40 minutes; lots of text scrolls
past, which is normal). When a line like `frontend-1  | ✓ Ready` appears, open
**http://localhost:3000** in your browser.

Leave that terminal window open while you use RiverLab.

## Everyday use

| To… | Do this (in the RiverLab folder) |
|---|---|
| Stop RiverLab | Press **Ctrl+C** in its terminal, or run `docker compose down` |
| Start it again | `docker compose up` (fast: nothing is rebuilt) |
| Run it in the background | `docker compose up -d` (then stop with `docker compose down`) |
| Update to the newest version | `git pull`, then `docker compose up --build` |

Your games, solves and progress are kept between restarts and updates (in Docker volumes).
`docker compose down -v` would **delete** them, so don't add `-v` unless you mean to.

## Optional extras

- **Push/fold trainer:** the first time you open Trainer, it offers to build its exact equity
  table. That takes a while (tens of minutes) once, then it is ready.
- **AI tutor in the Academy:** it uses Anthropic's API and needs your own API key (billed to
  you; create one at https://console.anthropic.com/). Add a line `ANTHROPIC_API_KEY=your-key`
  to `.env`, then restart (`docker compose down`, then `docker compose up`). Keep `.env`
  private and never share or upload it.

## If something goes wrong

| Problem | Fix |
|---|---|
| `set POSTGRES_PASSWORD in .env` | You skipped Step 3, or are not in the RiverLab folder. |
| `Cannot connect to the Docker daemon` / `docker: command not found` | Start Docker Desktop and wait until it is running; on Linux check the `docker` group step. |
| `port is already allocated` (3000, 8000 or 5432) | Something else uses that port. Close it, or add e.g. `FRONTEND_PORT=3001` to `.env` and open http://localhost:3001. |
| The build stops with `killed` or out-of-memory errors | Give Docker more memory (Step 1), then run `docker compose up --build` again. |
| `no space left on device` | Free disk space, and in Docker Desktop use Troubleshoot → "Clean / Purge data" or run `docker builder prune`. |
| The page loads but says the API is unreachable | Wait a minute after start-up (the database and API start first), then reload. |
| Changed the password after the first start | The database keeps the first password. Put the old one back, or reset everything with `docker compose down -v` (this deletes your data). |

## For developers
To change the code with hot reload instead of Docker images, see the README's "local
development" option (`scripts/setup.sh`, then `scripts/dev.sh`). It needs Rust, Python with
uv, Node.js and Docker for the database. On Windows, run it inside WSL 2 (Ubuntu).
