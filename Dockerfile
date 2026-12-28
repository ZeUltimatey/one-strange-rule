FROM ubuntu:24.04
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-pip python3-cairo ffmpeg fonts-ubuntu libegl1 libgl1 libgl1-mesa-dri && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY src src
RUN pip install --no-cache-dir --break-system-packages ".[voice]"
ENV ONESTRANGERULE_MODELS=/models PYTHONUNBUFFERED=1
WORKDIR /out
ENTRYPOINT ["one-strange-rule"]
