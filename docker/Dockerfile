# Pinned coldbuffer runner image.
# Untrusted Hub model code is executed only inside this image with
# --network none, --read-only, --user 65534:65534, --cap-drop ALL,
# --memory 4g, --pids-limit 128 and no secrets mounted.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    HF_HUB_OFFLINE=1 \
    TRANSFORMERS_OFFLINE=1 \
    TOKENIZERS_PARALLELISM=false \
    HOME=/tmp

COPY docker/requirements.txt /tmp/cb-requirements.txt
RUN pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu \
        torch==2.9.1+cpu torchvision==0.24.1+cpu torchaudio==2.9.1+cpu \
 && pip install --no-cache-dir -r /tmp/cb-requirements.txt \
 && rm -f /tmp/cb-requirements.txt

COPY src/coldbuffer/container_inspect.py /app/container_inspect.py
RUN chmod 0555 /app/container_inspect.py
WORKDIR /app
