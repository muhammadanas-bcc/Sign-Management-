---
name: SquareCoil Replit setup
description: How the Django ERP was wired into this Replit — iframe fix, artifact registration, port management.
---

## Artifact registration
- Artifact TOML at `artifacts/squarecoil/.replit-artifact/artifact.toml` (kind: web, previewPath: /, localPort: 8000)
- Created via shell write + `verifyAndReplaceArtifactToml` (no Django type exists in createArtifact)
- Workflow name: `artifacts/squarecoil: web`
- Command uses absolute path: `PORT=8000 bash /home/runner/workspace/artifacts/squarecoil/start.sh`
  **Why:** artifact-managed workflows do not run from workspace root; relative paths fail.

## iframe / preview fix
- Django's `XFrameOptionsMiddleware` sends `X-Frame-Options: DENY` by default, blocking the Replit preview pane (which is an iframe).
- Fix: add `X_FRAME_OPTIONS = 'ALLOWALL'` to `squarecoil/settings.py`. Do NOT remove the middleware.
- Also add `CSRF_TRUSTED_ORIGINS = ['https://*.replit.dev', 'https://*.replit.app', 'https://*.repl.co']` for form POSTs through the proxy.

## Port cleanup
- If port 8000 is held after a crash or duplicate workflow: `fuser -k 8000/tcp` then restart.
- Pattern that works: `fuser -k 8000/tcp 2>/dev/null; kill $(lsof -t -i:8000 2>/dev/null) 2>/dev/null`
- `ss` and `netstat` are not available in this Nix environment; use `lsof` or `fuser`.

## Python packages
- Installed via `installLanguagePackages({ language: "python", packages: [...] })` — do NOT use `pip install` directly (Nix blocks it).
- Key packages: Django, psycopg2-binary, Pillow, django-crispy-forms, crispy-bootstrap5, django-widget-tweaks, whitenoise, python-decouple, reportlab, django-import-export, dj-database-url, gunicorn.
