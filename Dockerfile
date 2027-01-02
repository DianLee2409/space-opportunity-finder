FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ingest.py app.py ./
COPY app/ app/
COPY data/ucs_satellites.xlsx data/ucs_satellites.xlsx
COPY tests/ tests/
COPY pytest.ini pytest.ini

RUN python app/build_assets.py && \
    python ingest.py && \
    python -c "import sqlite3; db=sqlite3.connect('data/space.db'); count=db.execute('SELECT COUNT(*) FROM satellites').fetchone()[0]; db.close(); assert count >= 2000, f'Expected at least 2000 rows, found {count}'; print(f'Database verification: {count} rows')" && \
    chmod 444 data/space.db && \
    useradd --create-home --shell /usr/sbin/nologin appuser && \
    chown -R appuser:appuser /app

USER appuser

EXPOSE 5000

CMD ["python", "app.py"]