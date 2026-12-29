# MeeTscribe — Transcritor de Reuniões (baixo atraso)

Reescrito de raiz. A v2 esperava por uma pausa na fala antes de transcrever (Pipecat + VAD), por isso o texto chegava tarde. A v3 usa o **WhisperLive** (streaming sobre uma janela deslizante): o texto provisório aparece enquanto se fala e fixa-se logo a seguir.

## Página web (GitHub Pages)
`docs/index.html` é a página de apresentação animada e `docs/app.html` é a app. Publicam-se em **https://tbbv258.github.io/MeeTscribe/** depois de activar Settings → Pages (branch `main`, pasta `/docs`). A app é só a interface: o áudio vai para **o seu servidor WhisperLive**, cujo endereço `wss://…/ws` se indica em *Definições* (fica guardado no navegador). Como a página é HTTPS, o servidor também tem de ser `wss://` (use o Caddy do `deploy/`). Design: baseado no esboço Stitch «Transcritor» (claro/escuro e móvel).

## O que está testado e o que não está

| Parte | Estado |
|---|---|
| Cliente web (microfone → PCM 16 kHz → WebSocket → ecrã, exportar .txt/.md/.srt, histórico, reconexão) | Testado em Chromium com microfone simulado |
| Protocolo com o servidor WhisperLive **real** (commit 71cc34e) | Testado, mas com um **modelo falso** (os pesos do Whisper não se descarregam no ambiente onde construí isto) |
| Chave de acesso (`bearer`) | Testada: sem chave e chave errada são recusadas |
| **Velocidade e precisão reais do Whisper, atraso real, português de Moçambique** | **Não testado.** Depende do seu servidor |
| Docker / Caddy / HTTPS | Escrito, **não executado** (sem Docker onde construí) |
| `refinar.py` (WhisperX) | Escrito, só verificada a sintaxe |
| Captura de áudio do Meet/Teams pelo separador | Não testada (Chrome/Edge no computador) |

O número «Atraso aprox.» no ecrã mede, em tempo real, a diferença entre o áudio enviado e o fim do último texto recebido. Use-o para saber o atraso verdadeiro no seu servidor.

## Instalar (servidor com Docker)

```bash
cd deploy
cp .env.example .env     # edite DOMAIN e API_KEY
docker compose up -d --build
```
Abra `https://<DOMAIN>/`. O microfone exige HTTPS (ou `localhost`). O Caddy obtém o certificado sozinho se o domínio apontar para o servidor. Na primeira ligação o modelo é descarregado (small ≈ 500 MB), por isso o primeiro arranque demora.

Sem Docker: `pip install faster-whisper websockets "onnxruntime>=1.20" numba kaldialign soundfile "av<19"`, clonar `collabora/WhisperLive` no commit `71cc34e` e correr `python run_server.py --port 9090 --backend faster_whisper --max_connection_time 14400`. Depois sirva a pasta `docs/` por HTTPS e faça proxy de `/ws` para a porta 9090.

## Como reduzir o atraso (por ordem de efeito)

1. **Modelo mais pequeno ou GPU.** Em CPU use `base` ou `small`; `medium` e `large-v3-turbo` só com GPU NVIDIA. É o factor dominante.
2. **Servidor perto** (rede local ou VPS na região) e **uma só reunião de cada vez**.
3. **Microfone de conferência USB** colocado ao centro. Áudio limpo evita repetições e correcções tardias.
4. Preencher «Nomes e termos» com siglas e nomes (SAM, GES20, LOGISAM, Odoo…).

## Reuniões online
Escolha «Microfone + áudio do separador», carregue em Iniciar e, na janela do navegador, escolha o separador do Meet/Teams e marque **Partilhar áudio do separador** (Chrome ou Edge, no computador). Use auscultadores para não haver eco. Para capturar o som do sistema inteiro ou de apps de desktop, veja o Meetily abaixo.

## Depois da reunião (opcional)
`deploy/refinar.py` usa o **WhisperX** em lote: texto final mais cuidado, tempos por palavra e, com um token Hugging Face (modelo pyannote), identificação de quem fala. Guarde o áudio com «Guardar áudio» e corra:
`python refinar.py reuniao.webm --lang pt --model small --speakers 4`

## Repositórios avaliados
- **WhisperLive** (MIT): servidor de streaming usado, sem modificações.
- **WhisperX** (BSD-2): só no passo opcional, não é streaming.
- **openai/whisper** (MIT): o modelo por baixo de tudo.
- **Meetily** (MIT): app de desktop pronta (captura microfone + som do sistema, resumos). Boa alternativa se quiser algo instalado no computador.
- **SenseVoice**: não serve, o modelo publicado não suporta português.

## Privacidade
O áudio vai para o servidor que configurar e não é guardado por esta app. O histórico no navegador guarda só texto. Peça autorização aos participantes.

## Licenças
Em `docs/vendor/` estão cópias de Motion e WOW.js (MIT) e das fontes Alata, Instrument Sans e Source Code Pro (OFL), com os textos em `LICENSES.txt`. Os efeitos inspirados em Magic UI e react-parallax e a grelha ao estilo Tailblocks foram escritos de raiz, sem React.

O código deste repositório é seu para licenciar (adicione um ficheiro LICENSE). Usa, sem os copiar, WhisperLive (MIT), WhisperX (BSD-2) e Whisper (MIT).

## Testes
`tests/stub_server.py` arranca o servidor WhisperLive real com um modelo falso (clone `collabora/WhisperLive` ao lado, no commit 71cc34e, ou defina `WHISPERLIVE_DIR`). `tests/e2e.py` corre o cliente em Chromium (Playwright) com um ficheiro WAV como microfone.
