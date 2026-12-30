// Whisper dentro do navegador (transformers.js + onnxruntime-web). O áudio nunca sai do computador.
// A biblioteca vem do jsDelivr e o modelo do Hugging Face; ficam em cache depois da primeira vez.
import { pipeline, env } from 'https://cdn.jsdelivr.net/npm/@huggingface/transformers@4.3.2/dist/transformers.min.js';
env.allowLocalModels = false;
if (self.crossOriginIsolated) env.backends.onnx.wasm.numThreads = Math.max(1, Math.min(8, Math.floor((navigator.hardwareConcurrency || 2) * .75)));
let asr = null, chave = '';

async function carregar(modelo, gpu) {
  const k = modelo + '|' + gpu;
  if (asr && chave === k) return;
  if (asr) { try { await asr.dispose(); } catch {} asr = null; }
  const partes = {};
  const progress_callback = p => {
    if (p.status !== 'progress' || !p.total) return;
    partes[p.file] = [p.loaded, p.total];
    const v = Object.values(partes);
    postMessage({ tipo: 'descarga', lido: v.reduce((a, x) => a + x[0], 0), total: v.reduce((a, x) => a + x[1], 0) });
  };
  const nome = 'onnx-community/whisper-' + modelo;
  if (gpu && self.navigator.gpu && await navigator.gpu.requestAdapter().catch(() => null)) {
    try {
      asr = await pipeline('automatic-speech-recognition', nome, { device: 'webgpu', dtype: { encoder_model: 'fp32', decoder_model_merged: 'q4' }, progress_callback });
      await asr(new Float32Array(16000), { language: 'pt', max_new_tokens: 1 });
      chave = k; postMessage({ tipo: 'pronto', em: 'placa gráfica' }); return;
    } catch (e) { asr = null; }
  }
  asr = await pipeline('automatic-speech-recognition', nome, { device: 'wasm', dtype: 'int8', progress_callback });
  chave = k; postMessage({ tipo: 'pronto', em: 'processador' });
}

let fila = Promise.resolve();
onmessage = ({ data: m }) => { fila = fila.then(async () => {
  try {
    if (m.tipo === 'carregar') { await carregar(m.modelo, m.gpu); return; }
    const t0 = performance.now(), dur = m.audio.length / 16000;
    const o = { task: 'transcribe', return_timestamps: true, max_new_tokens: Math.min(440, Math.ceil(dur * 12) + 24) };
    if (m.lingua) o.language = m.lingua;
    const r = await asr(m.audio, o);
    const segs = (r.chunks || []).map(c => ({ st: c.timestamp[0] ?? 0, en: Math.min(c.timestamp[1] ?? dur, dur), tx: c.text.trim() })).filter(s => s.tx);
    postMessage({ tipo: 'texto', id: m.id, segs, ms: performance.now() - t0 });
  } catch (e) { postMessage({ tipo: 'erro', id: m.id, erro: String(e && e.message || e) }); }
}); };
