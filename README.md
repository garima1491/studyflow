# StudyFlow

A Flask study dashboard with task CRUD, SQLite storage and a deterministic mock study planner. No AI API key is required. Registration and login are not implemented: tasks are shared by everyone using the same server. Use locally or in a trusted private environment; do not expose it as a public multi-user service.

## Local setup

Install Python 3.10+ and open a terminal in the project root.

```sh
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
```

Open http://127.0.0.1:5000. Stop with Ctrl+C. The local server is for development only.

## Tests

```sh
python -m unittest discover -s tests -v
```

Tests use temporary SQLite files, not the local database. Browser layout and live hosting still need manual verification.

## Configuration

`STUDYFLOW_DATABASE` optionally sets the SQLite file path. Default: `instance/studyflow.sqlite3` under the application instance directory. The process needs write permission to its parent directory. `.env.example` documents the setting; this project does not automatically load `.env` files. Set variables in your shell or hosting dashboard. Never commit secrets. No API key is currently needed. If adding a provider later, keep its key in a server-side environment variable only, never in JavaScript or API responses.

## Deployment (not performed)

Use a Python host supporting a persistent writable disk and a long-running WSGI process. Example build command: `python -m pip install -r requirements.txt`. Example start command on Linux: `gunicorn wsgi:app --bind 0.0.0.0:$PORT`. Configure PORT as required by your host. Set `STUDYFLOW_DATABASE` to an absolute file path on the mounted persistent disk. Verify the mount exists and is writable before starting; otherwise SQLite may write to ephemeral storage. Use one instance and a single worker for this starter setup. Back up the database using SQLite's backup mechanism; a repository is not a database backup. On ephemeral or multi-instance hosts, use a managed database and adapt the storage layer first. Database schema is created on startup; migrations are not yet implemented.

This app has no accounts or per-user access controls. Before public deployment, implement authentication, per-user ownership and appropriate production security controls, and test them. No paid resources or deployments have been created by this project preparation.

## GitHub

Create an empty repository on GitHub (do not initialize with a README if uploading this project). From the project root:

```sh
git init
git add .
git status
git commit -m "Prepare StudyFlow for deployment"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Review `git status` and staged files before committing. Do not commit `.env`, databases, virtual environments or credentials. If already a Git repository, inspect `git remote -v` before adding a remote. GitHub may prompt for authentication. A private repository is recommended until the app is ready for public use.
