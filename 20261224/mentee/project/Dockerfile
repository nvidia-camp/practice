# 같은 소스에 Compose가 지정한 CPU 또는 CUDA용 PyTorch를 설치합니다.
FROM python:3.13-slim
ARG TORCH_INDEX=https://download.pytorch.org/whl/cpu
ARG TORCH_VERSION=2.7.1
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/app \
    HF_HOME=/home/lab/.cache/huggingface HF_HUB_DISABLE_TELEMETRY=1
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates openssl libgomp1 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /app/requirements.txt
# torch를 먼저 지정된 index에서 설치. 두 환경에서 같은 버전, 다른 build 사용.
RUN python -m pip install --no-cache-dir "torch==${TORCH_VERSION}" --index-url "${TORCH_INDEX}" && \
    python -m pip install --no-cache-dir -r requirements.txt && python -m pip check
RUN useradd --create-home --uid 1000 --shell /bin/bash lab && \
    mkdir -p /home/lab/.cache/huggingface && chown -R lab:lab /home/lab
COPY app /app/app
COPY origin.json /app/origin.json
COPY bootstrap /app/bootstrap
COPY scripts /app/scripts
COPY deployment_support.py serve.py /app/
RUN mkdir -p /app/outputs && chown lab:lab /app/outputs
USER lab
EXPOSE 8000
# 서비스는 TLS 파일 준비 후 시작. 하나의 worker로 모델 중복 로딩 방지.
CMD ["uvicorn", "serve:make_app", "--factory", "--host", "0.0.0.0", "--port", "8000", "--workers", "1", "--no-access-log", "--no-proxy-headers", "--ssl-keyfile", "/app/runtime/key.pem", "--ssl-certfile", "/app/runtime/cert.pem"]
