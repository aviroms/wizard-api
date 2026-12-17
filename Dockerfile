FROM python:3.12.16-slim-trixie@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016

# Fixam arhiva APT, inclusiv dependintele tranzitive. Exceptia Valid-Until
# se aplica numai arhivei istorice semnate; HTTPS si semnaturile APT raman verificate.
RUN rm -f /etc/apt/sources.list /etc/apt/sources.list.d/debian.sources \
    && printf '%s\n' \
        'deb [check-valid-until=no] https://snapshot.debian.org/archive/debian/20261216T000000Z/ trixie main' \
        'deb [check-valid-until=no] https://snapshot.debian.org/archive/debian/20261216T000000Z/ trixie-updates main' \
        'deb [check-valid-until=no] https://snapshot.debian.org/archive/debian-security/20261216T000000Z/ trixie-security main' \
        > /etc/apt/sources.list.d/wizard-snapshot.list \
    && apt-get update \
    && apt-get install -y --no-install-recommends \
        s3270=4.3ga10-5 \
        3270-common=4.3ga10-5 \
        ca-certificates \
        openssl \
    && rm -rf /var/lib/apt/lists/*

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    HOME=/home/wizard

WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir --only-binary=:all: --no-deps -r requirements.txt \
    && python -m pip check \
    && groupadd --gid 10001 wizard \
    && useradd --uid 10001 --gid 10001 --create-home --shell /usr/sbin/nologin wizard \
    && mkdir -p /run/secrets /run/config
COPY app/__init__.py app/main.py app/healthcheck.py ./app/

USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=3 CMD ["python", "-m", "app.healthcheck"]
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1", "--no-access-log"]
