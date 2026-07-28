# Multi-stage build: compile the React frontend, then serve it from the
# FastAPI backend as one container — the simplest possible deploy shape
# for a free HF Spaces instance (one process, no reverse proxy needed).

FROM node:20-slim AS frontend-build
WORKDIR /frontend
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

FROM python:3.11-slim
WORKDIR /app

# Install backend deps first (better layer caching — code changes don't
# invalidate this layer, so rebuilds are fast)
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ .

# Must land at /app/app/static to match app/main.py's static-dir lookup
COPY --from=frontend-build /frontend/dist ./app/static

# HF Spaces expects the app on port 7860 by default
EXPOSE 7860
ENV WHISPER_MODEL_SIZE=base

CMD uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-7860}
