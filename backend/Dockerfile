FROM p15915baseimagesde.azurecr.io/rhel9:latest

LABEL maintainer="narzeus.nabartey@ing.com" \
      description="FastAPI backend for network health checks" \
      version="1.0.0"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

USER root
WORKDIR /opt/network-health-checker

COPY requirements.txt ./requirements.txt

RUN dnf install -y --setopt=install_weak_deps=False python3.11 \
    && dnf update -y --security --setopt=install_weak_deps=False \
    && dnf clean all \
    && rm -rf /var/cache/dnf /var/tmp/* /tmp/* \
    && python3.11 -m ensurepip --upgrade \
    && python3.11 -m pip install --upgrade pip==26.1 "setuptools>=70.0.0" \
    && python3.11 -m pip install --no-cache-dir -r requirements.txt \
    && rm -f /opt/backend/requirements.txt \
    && dnf clean all \
    && rm -rf /var/cache/dnf /var/tmp/* /tmp/* /root/.cache

COPY app ./app

RUN find / -perm /6000 -type f -exec chmod a-s {} \; || true

RUN useradd -r -u 1000 -g 0 appuser \
    && chown -R 1000:0 /opt/network-health-checker \
    && chmod -R g=u /opt/network-health-checker

USER 1000

EXPOSE 8080

CMD ["python3.11", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
