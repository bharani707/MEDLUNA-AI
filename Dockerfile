ARG PYTHON_BASE=python:3.11-slim-trixie
FROM ${PYTHON_BASE}
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
RUN apt-get update && apt-get upgrade -y && apt-get install -y --no-install-recommends tesseract-ocr fonts-dejavu-core libgomp1 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY medluna ./medluna
COPY migrations ./migrations
COPY alembic.ini app.py ./
RUN useradd --uid 10001 --create-home medluna && mkdir /state && chown medluna:medluna /state
USER 10001
ENV MEDLUNA_DB=/state/medluna.sqlite3
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health',timeout=3)"
CMD ["uvicorn","medluna.api:app","--host","0.0.0.0","--port","8000"]
