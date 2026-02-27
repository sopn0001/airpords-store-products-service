#!/bin/bash
# Azure App Service startup script for FastAPI + Gunicorn + Uvicorn
# -w: number of worker processes (2 is safe for B1 tier with 1.75 GB RAM)
# -k: worker class (UvicornWorker enables async support for FastAPI)
# --bind: listen on the port Azure injects via the PORT env var (default 8000)

exec gunicorn -w 2 \
  -k uvicorn.workers.UvicornWorker \
  --bind "0.0.0.0:${PORT:-8000}" \
  --timeout 120 \
  --access-logfile - \
  --error-logfile - \
  main:app
