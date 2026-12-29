"""Servidor WhisperLive REAL com um modelo falso (sem descarregar pesos).
Serve só para validar protocolo, parciais/finais e o cliente web.
NÃO mede velocidade nem precisão do Whisper."""
import sys, types, argparse
import os
sys.path.insert(0, os.environ.get("WHISPERLIVE_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "WhisperLive")))
import whisper_live.backend.faster_whisper_backend as fb

class Seg:
    def __init__(s, start, end, text):
        s.start, s.end, s.text = start, end, text
        s.no_speech_prob, s.avg_logprob, s.words = 0.0, -0.1, None

class FakeModel:
    def __init__(self, *a, **k): pass
    def transcribe(self, audio, **kw):
        dur = len(audio) / 16000.0
        n = int(dur)
        if n < 1: return [], types.SimpleNamespace(language="pt", language_probability=1.0)
        # um segmento por bloco de 4 s; o último fica "em curso"
        segs, t, i = [], 0.0, 0
        while t < dur:
            e = min(t + 4.0, dur)
            segs.append(Seg(t, e, f" frase {i} com {int(e - t)} palavras"))
            t, i = e, i + 1
        return segs, types.SimpleNamespace(language="pt", language_probability=1.0)

fb.WhisperModel = FakeModel
fb.ServeClientFasterWhisper.create_model = lambda self, device: setattr(self, "transcriber", FakeModel())

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--port", type=int, default=9090)
    ap.add_argument("--api_key", default=None)
    a = ap.parse_args()
    from whisper_live.server import TranscriptionServer
    TranscriptionServer().run("127.0.0.1", port=a.port, backend="faster_whisper",
        max_clients=2, max_connection_time=7200, api_key=a.api_key, single_model=True)
