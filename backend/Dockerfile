# ── Backend ──────────────────────────────────────────────────────────────────
FROM python:3.10-slim AS backend

WORKDIR /app

# System deps required by Playwright / Chromium
RUN apt-get update && apt-get install -y --no-install-recommends \
    wget curl gnupg ca-certificates \
    libnss3 libxss1 libatk-bridge2.0-0 libx11-xcb1 \
    libxcomposite1 libxrandr2 libxdamage1 libpangocairo-1.0-0 \
    libgbm1 libasound2 libxfixes3 libxcursor1 \
    fonts-liberation libappindicator3-1 xdg-utils \
    && rm -rf /var/lib/apt/lists/*

# Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright Chromium + its OS deps
RUN playwright install chromium --with-deps

# Application source
COPY app/ ./app/

# Data dir for persisted auth & sqlite db
RUN mkdir -p /data

ENV PYTHONPATH=/app
ENV AUTH_FILE=/data/auth.json
ENV DATABASE_URL=sqlite:////data/sql_app.db

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
