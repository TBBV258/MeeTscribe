# MeeTscribe

Transcritor de reuniões que corre inteiro no navegador. Grava ao vivo ou importa um ficheiro de áudio e passa-o a texto com o Whisper, sem servidor. O áudio não sai do computador.

- Apresentação: https://tbbv258.github.io/MeeTscribe/
- App: https://tbbv258.github.io/MeeTscribe/docs/app.html

## Usar
1. Abra a app no Chrome, Edge ou Firefox.
2. Carregue em **Importar áudio** (ou largue o ficheiro na página), ou em **Iniciar gravação**.
3. Na primeira vez espere pela descarga do Whisper (cerca de 80 MB no modo equilibrado, usado ao vivo, e 250 MB no modo preciso, usado nos ficheiros importados). Depois fica em cache.
4. No fim pode identificar quem fala, dar nomes às vozes, corrigir frases e exportar (.md, .txt, .srt).

**Palavras erradas numa gravação ao vivo?** No fim, escolha «Preciso (small)», cerca de 250 MB, e carregue em «Transcrever de novo». É mais lento e acerta mais.
**Reuniões online:** «Microfone + separador» só funciona no Chrome e no Edge para computador.

## Como funciona
| Ficheiro | Função |
|---|---|
| `docs/index.html` | página de apresentação animada |
| `docs/app.html` | a app (interface baseada no esboço Stitch) |
| `docs/whisper-worker.js` | Whisper com Transformers.js 4.3.2; modelos `onnx-community/whisper-*` |
| `docs/vozes-worker.js` | distingue vozes com o modelo CAM++ (3D-Speaker) e agrupamento |
| `docs/sw.js` | permite usar vários núcleos do processador no GitHub Pages; guarda a app em cache |

## O que foi testado
Em Chromium, com o Whisper **base real** e uma reunião sintética em português de 35 s com duas vozes: importar MP3, gravar ao vivo com microfone simulado, separar as vozes, dar nomes, exportar e histórico.

Ainda por testar: vozes reais e português de Moçambique, os modelos tiny e small dentro do navegador, a opção da placa gráfica, o som do separador (Meet/Teams), Firefox e reuniões longas. Ficheiros com mais de cerca de 2 horas podem esgotar a memória do navegador.

Testes: `tests/app_test.py` (precisa dos pesos do Whisper base e das bibliotecas em local, ver `tests/rt.py`).

## Licenças
Whisper (MIT), Transformers.js e 3D-Speaker/CAM++ (Apache-2.0), ONNX Runtime, Motion e WOW.js (MIT), fontes Alata, Instrument Sans e Source Code Pro (OFL). Textos em `docs/vendor/LICENSES.txt`. Este repositório ainda não tem licença própria.

A versão anterior, com servidor WhisperLive, está no histórico do Git.
