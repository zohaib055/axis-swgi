FROM registry.access.redhat.com/ubi9/ubi-minimal:latest

LABEL name="swgi-operator" \
      vendor="Axis Systems" \
      maintainer="support@example.com" \
      version="0.1.0" \
      release="1" \
      summary="SWGI operator control plane" \
      description="Kubernetes operator that manages SWGI operand deployment, scaling, lifecycle, and configuration."

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /opt/app-root/src

COPY axis-swgi-operator/requirements.txt requirements.txt
USER 0
RUN microdnf update -y \
    && microdnf install -y python3.11 python3.11-pip shadow-utils \
    && microdnf remove -y nodejs npm nodejs-libs nodejs-docs || true \
    && microdnf clean all \
    && rm -rf /var/cache/yum /var/cache/dnf /var/cache/microdnf
RUN ln -sf /usr/bin/python3.11 /usr/bin/python3 \
    && ln -sf /usr/bin/pip3.11 /usr/bin/pip3 \
    && pip3 install --upgrade pip setuptools wheel \
    && pip3 install --upgrade -r requirements.txt

COPY axis-swgi-operator /opt/app-root/src/axis-swgi-operator

USER 1001

ENTRYPOINT ["python3", "-m", "kopf", "run", "/opt/app-root/src/axis-swgi-operator/controller/main.py"]
