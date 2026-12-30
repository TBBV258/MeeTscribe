// Distingue vozes no navegador: características mel (80 bandas, estilo Kaldi) + modelo CAM++ (3D-Speaker) + agrupamento.
import * as ort from 'https://cdn.jsdelivr.net/npm/onnxruntime-web@1.31.0-dev.20260914-8d85527a0/dist/ort.wasm.min.mjs';
ort.env.wasm.wasmPaths = 'https://cdn.jsdelivr.net/npm/onnxruntime-web@1.31.0-dev.20260914-8d85527a0/dist/';
ort.env.wasm.numThreads = self.crossOriginIsolated ? Math.max(1, Math.min(4, Math.floor((navigator.hardwareConcurrency || 2) / 2))) : 1;
const N = 400, S = 160, F = 512, B = 80;
const mel = f => 1127 * Math.log(1 + f / 700);
const jan = Float64Array.from({ length: N }, (_, i) => Math.pow(.5 - .5 * Math.cos(2 * Math.PI * i / (N - 1)), .85));
const filtros = (() => { const a = mel(20), b = mel(8000), d = (b - a) / (B + 1), r = [];
  for (let m = 0; m < B; m++) { const l = a + m * d, c = l + d, h = c + d, f = [];
    for (let k = 0; k < F / 2; k++) { const x = mel(k * 16000 / F); if (x > l && x < h) f.push([k, x <= c ? (x - l) / d : (h - x) / d]); } r.push(f); } return r; })();
function fft(re, im) { const n = F;
  for (let i = 1, j = 0; i < n; i++) { let b = n >> 1; for (; j & b; b >>= 1) j ^= b; j ^= b; if (i < j) { let t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; } }
  for (let L = 2; L <= n; L <<= 1) { const h = L >> 1, a = -2 * Math.PI / L; for (let k = 0; k < h; k++) { const c = Math.cos(a * k), s = Math.sin(a * k);
    for (let i = k; i < n; i += L) { const j = i + h, x = re[j] * c - im[j] * s, y = re[j] * s + im[j] * c; re[j] = re[i] - x; im[j] = im[i] - y; re[i] += x; im[i] += y; } } } }
function fbank(x) { const T = 1 + Math.floor((x.length - N) / S), o = new Float32Array(T * B), re = new Float64Array(F), im = new Float64Array(F), md = new Float64Array(B);
  for (let t = 0; t < T; t++) { re.fill(0); im.fill(0); let m = 0; for (let i = 0; i < N; i++) m += x[t * S + i]; m /= N;
    for (let i = N - 1; i >= 0; i--) { const c = x[t * S + i] - m, p = x[t * S + Math.max(0, i - 1)] - m; re[i] = (c - .97 * p) * jan[i]; } fft(re, im);
    for (let b = 0; b < B; b++) { let e = 0; for (const [k, w] of filtros[b]) e += w * (re[k] * re[k] + im[k] * im[k]); e = Math.log(Math.max(e, 1.19e-7)); o[t * B + b] = e; md[b] += e; } }
  for (let b = 0; b < B; b++) { md[b] /= T; for (let t = 0; t < T; t++) o[t * B + b] -= md[b]; } return [o, T]; }
let sess = null;
onmessage = async ({ data: { partes, limiar = .5 } }) => { try {
  sess ||= await ort.InferenceSession.create(new URL('vendor/campplus.onnx', import.meta.url).href, { executionProviders: ['wasm'] });
  const E = [];
  for (let i = 0; i < partes.length; i++) { const p = partes[i];
    if (p.length < 8000) E.push(null); else { const [f, T] = fbank(p.length > 128000 ? p.slice(0, 128000) : p), nome = sess.inputNames[0];
      const v = (await sess.run({ [nome]: new ort.Tensor('float32', f, [1, T, B]) }))[sess.outputNames[0]].data, n = Math.hypot(...v); E.push(Float32Array.from(v, a => a / n)); }
    postMessage({ tipo: 'progresso', feito: i + 1, total: partes.length }); }
  // agrupamento aglomerativo (ligação média) por semelhança de cosseno, primeiro com as frases mais longas
  const cos = (a, b) => a.reduce((s, x, i) => s + x * b[i], 0), ok = E.map((e, i) => e && partes[i].length >= 24000 ? i : -1).filter(i => i >= 0);
  const base = (ok.length ? ok : E.map((e, i) => e ? i : -1).filter(i => i >= 0)).sort((a, b) => partes[b].length - partes[a].length).slice(0, 400);
  const norm = v => { const n = Math.hypot(...v) || 1; return v.map(x => x / n); };
  let G = base.map(i => ({ m: [i], c: Array.from(E[i]) }));
  while (G.length > 1) { let melhor = limiar, par = null; for (let a = 0; a < G.length; a++) for (let b = a + 1; b < G.length; b++) { const s = cos(G[a].c, G[b].c); if (s > melhor) { melhor = s; par = [a, b]; } }
    if (!par) break; const [a, b] = par, x = G[a], y = G[b]; G[a] = { m: x.m.concat(y.m), c: norm(x.c.map((v, i) => v * x.m.length + y.c[i] * y.m.length)) }; G.splice(b, 1); }
  let ant = 0; const ids = E.map(e => { if (!e) return -1; let m = -2, q = 0; G.forEach((g, i) => { const s = cos(g.c, e); if (s > m) { m = s; q = i; } }); return q; });
  const ordem = new Map(); const saida = ids.map(q => { if (q < 0) return ant; if (!ordem.has(q)) ordem.set(q, ordem.size); return ant = ordem.get(q); });
  postMessage({ tipo: 'vozes', ids: saida, n: ordem.size || 1 });
} catch (e) { postMessage({ tipo: 'erro', erro: String(e && e.message || e) }); } };
