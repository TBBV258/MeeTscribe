#!/usr/bin/env python3
"""Passo opcional DEPOIS da reunião: WhisperX (lote) para texto final mais cuidado,
tempos por palavra e, se houver token Hugging Face, identificação de quem fala.
Uso: python refinar.py reuniao.webm --lang pt --model large-v3 [--speakers 4] [--hf-token ...]
Requer: pip install whisperx   (e ffmpeg). Não é usado ao vivo: demora vários segundos por minuto de áudio."""
import argparse, sys, os

def fmt(t): t=int(t); return f"{t//60:02d}:{t%60:02d}"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio"); ap.add_argument("--lang", default="pt"); ap.add_argument("--model", default="small")
    ap.add_argument("--device", default="cpu"); ap.add_argument("--compute", default="int8")
    ap.add_argument("--speakers", type=int); ap.add_argument("--hf-token", default=os.environ.get("HF_TOKEN"))
    ap.add_argument("--out", help="ficheiro de saída .txt (por omissão, junto ao áudio)")
    a = ap.parse_args()
    import whisperx
    audio = whisperx.load_audio(a.audio)
    model = whisperx.load_model(a.model, a.device, compute_type=a.compute, language=a.lang)
    res = model.transcribe(audio, batch_size=8, language=a.lang)
    am, meta = whisperx.load_align_model(language_code=a.lang, device=a.device)
    res = whisperx.align(res["segments"], am, meta, audio, a.device)
    if a.hf_token:
        from whisperx.diarize import DiarizationPipeline
        dz = DiarizationPipeline(token=a.hf_token, device=a.device)
        df = dz(audio, num_speakers=a.speakers) if a.speakers else dz(audio)
        res = whisperx.assign_word_speakers(df, res)
    else:
        print("Sem token Hugging Face: sem identificação de oradores.", file=sys.stderr)
    out = a.out or os.path.splitext(a.audio)[0] + ".refinado.txt"
    with open(out, "w", encoding="utf-8") as f:
        for s in res["segments"]:
            who = s.get("speaker"); f.write(f"[{fmt(s['start'])}]{' '+who+':' if who else ''} {s['text'].strip()}\n")
    print("Escrito:", out)

if __name__ == "__main__": main()
