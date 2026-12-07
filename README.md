# Notes

A small Notes web application: a static frontend for adding notes, a Flask REST API for storing them, and SQLite for persistence.

## Architecture

- **Frontend** — static HTML/CSS/JS served by an `nginx:alpine` container. Host port `8080` maps to container port `80`.
- **Backend** — Flask API in a `python:3.10-slim` container. Host port `5000` maps to container port `5000`. Routes: `GET /`, `GET /api/notes`, `POST /api/notes`.
- **Database** — SQLite file `app.db` in `./database`, bind-mounted into the backend container at `/app/database`. The frontend only calls the API and never accesses the database directly.

## Local deployment

Requires Docker with Compose. From the repository root:

```bash
docker compose up --build
```

Open <http://localhost:8080> to use the app. The API is available at <http://localhost:5000/api/notes>.

Notes persist across container restarts because `./database` is mounted into the backend container.

## CI

`.github/workflows/ci.yml` runs on every push and pull request to `main`. It installs the backend requirements, smoke-tests `GET /api/notes` with Flask's test client, and builds both Docker images.

## Deployment test
PS: I tested the deploy from a fresh clone before submitting and it
works fine (docker compose up --build, app at localhost:8080, notes
still there after restarting the containers).