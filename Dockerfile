FROM node:22-alpine AS frontend-build
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.11-slim AS app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PROSPECCAO_DATA_DIR=/data \
    PROSPECCAO_HOST=0.0.0.0 \
    PROSPECCAO_PORT=5000 \
    PYTHON_KEYRING_BACKEND=keyring.backends.null.Keyring

WORKDIR /app/backend
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ ./
COPY --from=frontend-build /app/frontend/dist /app/frontend/dist
RUN mkdir -p /data && chown -R 10001:10001 /data

USER 10001:10001
EXPOSE 5000
VOLUME ["/data"]
CMD ["python", "app.py"]
