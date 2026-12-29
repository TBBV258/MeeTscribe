FROM python:3.11-slim
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg git && rm -rf /var/lib/apt/lists/*
# WhisperLive fixado num commit conhecido (só o servidor faster-whisper, sem torch)
RUN pip install --no-cache-dir "faster-whisper==1.2.0" websockets "onnxruntime>=1.20,<2" numba kaldialign soundfile "av<19" numpy
RUN git clone -q https://github.com/collabora/WhisperLive.git /src && cd /src && git checkout -q 71cc34e
WORKDIR /src
ENV HF_HOME=/models OMP_NUM_THREADS=4
EXPOSE 9090
# --max_connection_time alto: por omissão são 300 s, o que cortava reuniões longas
CMD ["sh","-c","python run_server.py --port 9090 --backend faster_whisper --max_clients ${MAX_CLIENTS:-2} --max_connection_time ${MAX_SECONDS:-14400} ${API_KEY:+--api_key $API_KEY}"]
