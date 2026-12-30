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

// Segundos de fala (som acima do ruído de fundo) no áudio a partir da amostra p.
function falaApos(f, p) {
  const Q = 320, e = [];
  for (let i = 0; i + Q <= f.length; i += Q) { let s = 0; for (let j = i; j < i + Q; j++) s += f[j] * f[j]; e.push(Math.sqrt(s / Q)); }
  const o = e.slice().sort((a, b) => a - b), q = x => o[Math.floor((o.length - 1) * x)] || 0;
  const l = Math.max(.0025, Math.min(q(.1) * 3, q(.95) * .18));
  let n = 0; for (let i = Math.floor(p / Q); i < e.length; i++) if (e[i] >= l) n++;
  return n * Q / 16000;
}
// O Whisper por vezes entra em ciclo («que ter que ter que ter…»). Grupos de 1 a 8 palavras ditos 4 ou mais vezes seguidas ficam só uma vez.
function semCiclos(tx) {
  const w = tx.trim().split(/\s+/), k = w.map(x => x.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '')), r = [];
  let ciclo = false;
  for (let i = 0; i < w.length;) {
    let salto = 0;
    for (let n = 1; n <= 8 && !salto; n++) {
      let v = 1; while (i + (v + 1) * n <= w.length && k.slice(i, i + n).join(' ') === k.slice(i + v * n, i + (v + 1) * n).join(' ')) v++;
      if (v >= 4) { r.push(...w.slice(i, i + n)); salto = v * n; ciclo = true; }
    }
    if (salto) i += salto; else r.push(w[i++]);
  }
  return { tx: r.join(' '), ciclo };
}
// Lê o áudio todo: se o Whisper parar antes do fim e ainda houver fala, continua a partir de onde parou.
async function ler(audio, lingua) {
  const segs = []; let ini = 0;
  for (let volta = 0; volta < 6; volta++) {
    const x = ini ? audio.slice(ini) : audio, dur = x.length / 16000, base = ini / 16000;
    const o = { task: 'transcribe', return_timestamps: true, max_new_tokens: Math.min(440, Math.ceil(dur * 12) + 24) };
    if (lingua) o.language = lingua;
    const r = await asr(x, o), cs = r.chunks || [];
    for (const c of cs) {
      const { tx, ciclo } = semCiclos(c.text);
      if (!tx || (ciclo && volta)) continue;   // um ciclo num resto de áudio é invenção, não fala
      segs.push({ st: base + (c.timestamp[0] ?? 0), en: base + Math.min(c.timestamp[1] ?? dur, dur), tx });
    }
    const fim = cs.length ? cs[cs.length - 1].timestamp[1] : null;
    if (fim == null || fim < .5) break;
    const p = Math.round(fim * 16000);
    if (x.length - p < 24000 || falaApos(x, p) < 1) break;
    ini += p;
  }
  return segs;
}

let fila = Promise.resolve();
onmessage = ({ data: m }) => { fila = fila.then(async () => {
  try {
    if (m.tipo === 'carregar') { await carregar(m.modelo, m.gpu); return; }
    const t0 = performance.now(), segs = await ler(m.audio, m.lingua);
    postMessage({ tipo: 'texto', id: m.id, segs, ms: performance.now() - t0 });
  } catch (e) { postMessage({ tipo: 'erro', id: m.id, erro: String(e && e.message || e) }); }
}); };
