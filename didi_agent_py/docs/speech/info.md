# Informações Gerais: Pipeline de Voz, Wake Word e Comandos (`speech`)

- **ID do Documento:** `speech/info`
- **Versão:** `1.0.0`
- **Data da Versão:** 2026-12-05
- **Status:** Aprovado / Especificação de Implementação
- **Ambiente/Linguagem:** Python 3.11.x – 3.13.x (Raspberry Pi 3, ARMv7, 1 GB RAM, Raspberry Pi OS)
- **Componentes Relacionados:** `didi_agent_py/src/speech/`, `didi_agent_py/src/audio/`, `didi_agent_py/src/settings/`, `didi_agent_py/src/config/`, `didi_agent_py/src/assets/`

---

## 1. Visão Geral e Escopo

Esta especificação define o pipeline completo de captura de voz, detecção de *wake word* (**"Didi"**), interrupção (**"Didi, pare"**), transcrição via `vosk`, roteamento de comandos sem IA (**Volume**, **Horas** e **Data**), encaminhamento para IA (**Gemini** + MCP), síntese de voz (**`edge-tts`**), efeitos sonoros locais (`src/assets/fx/`) e tratamento de falhas de rede ou ausência de API key.

### Idiomas Suportados (Escopo Estrito)
O agente e o aplicativo atendem **exclusivamente** aos 3 idiomas abaixo (conforme campo `language` salvo no SQLite via `docs/settings/info.md`):
- `pt-BR` (Português - Brasil)
- `en-US` (English - US)
- `es-ES` (Español - España)

### Política Online-Only para Comandos com Fala (`edge-tts` / IA)
- Esta versão **não oferece suporte a síntese de voz offline**.
- Todas as respostas faladas utilizam exclusivamente **`edge-tts`**.
- Caso o dispositivo esteja sem internet (ou ocorra falha de rede/DNS/timeout ao acessar `edge-tts` ou a API do Gemini), o sistema reproduz imediatamente **`src/assets/fx/connection_error.mp3`** e retorna para `IDLE`.
- Apenas a detecção de *wake word* (`didi.onnx`), a interrupção (`didi_stop_<lang>.onnx`) e a transcrição local (`vosk`) rodam em hardware local sem depender de rede.

---

## 2. Índice de Casos de Uso

- [`uc-001.md`](./uc-001.md): Acionamento por Voz (`Didi`)
- [`uc-002.md`](./uc-002.md): Interrupção e Cancelamento (`Didi, pare`)
- [`uc-003.md`](./uc-003.md): Comando Sem IA — Controle de Volume (`Volume 0 a 10`)
- [`uc-004.md`](./uc-004.md): Comando Sem IA — Consulta de Hora (`Que horas são?`)
- [`uc-005.md`](./uc-005.md): Comando Sem IA — Consulta de Data (`Que dia é hoje?`)
- [`uc-006.md`](./uc-006.md): Encaminhamento para IA (`Fallback` Inteligente via Gemini)
- [`uc-007.md`](./uc-007.md): IA Não Configurada (`Cérebro Indisponível`)
- [`uc-008.md`](./uc-008.md): Sem Internet ou Falha de Conexão (`connection_error.mp3`)

---

## 3. Stack Python Obrigatória (`Python 3.11.x – 3.13.x`)

Todas as bibliotecas abaixo possuem compatibilidade validada com ARM (Raspberry Pi 3) e devem constar no `requirements.txt`:

| Camada | Biblioteca Python | Função no Sistema | Observação de Compatibilidade |
| :--- | :--- | :--- | :--- |
| **Captura de Áudio** | `sounddevice` + `numpy` | Captura contínua do microfone ALSA (`audio_input_device`) em stream (`16 kHz`, mono, `int16`). | Substitui `pyaudio` (evita falhas de compilação no Python 3.13). |
| **Wake Word** | `openwakeword` | Detecta localmente **"Didi"** (`IDLE`) e **"Didi, pare"** (interrupção durante `LISTENING_COMMAND` / `SPEAKING`). | Leve (< 4% CPU no Pi 3), roda offline via ONNX/TFLite. |
| **VAD (Silêncio)** | `webrtcvad-wheels` | Detecta início de fala e mede **1.0 segundo de silêncio** contínuo após o comando. | Fork com *wheels* prontos para Python 3.12/3.13 sem compilar C. |
| **STT Local** | `vosk` | Transcrição local de voz para texto usando o modelo do idioma configurado no SQLite. | Baixo consumo de RAM (~50 MB). |
| **Formatação de Data** | `Babel` | Formata datas por extenso (dia da semana, dia, mês, ano) nos 3 idiomas suportados sem uso de Gemini nem dicionários hardcoded. | Usa dados CLDR embutidos no pacote Python (independe de `locale-gen` do SO). |
| **TTS (Voz)** | `edge-tts` | Sintetiza respostas em áudio `.mp3` na voz configurada (requer internet). | Roda em Python 3.11–3.13 sem dependências nativas pesadas. |
| **Reprodução** | `subprocess` (`mpg123`) | Reproduz `.mp3` na saída ALSA configurada (`audio_output_device`) e permite cancelamento imediato (`terminate()`/`kill()`). | Reutiliza o padrão de `src/audio/alert_player.py`. |
| **Controle de Volume** | `subprocess` (`amixer`) | Ajusta o volume ALSA (`0%` a `100%`) da placa de saída configurada. | Nativo do Raspberry Pi OS. |
| **IA (Fallback)** | `google-genai` | Processa comandos não locais via Gemini (+ plugins MCP) e gera cache dinâmico de frases no idioma ativo. | SDK oficial atualizado do Google. |

---

## 4. Modelos e Assets Locais

### 4.1. Modelos Wake Word (`src/assets/models/wakeword/`)
Os arquivos `.onnx` pré-treinados são carregados dinamicamente conforme o campo `language` do SQLite (normalizado para minúsculas, ex: `pt-BR` → `pt-br`):

| Caminho do Modelo | Função | Idioma |
| :--- | :--- | :--- |
| `src/assets/models/wakeword/didi.onnx` | Ativação geral (**"Didi"**) | Universal |
| `src/assets/models/wakeword/didi_stop_pt-br.onnx` | Interrupção (**"Didi, pare"**) | `pt-BR` |
| `src/assets/models/wakeword/didi_stop_en-us.onnx` | Interrupção (**"Didi, stop"**) | `en-US` |
| `src/assets/models/wakeword/didi_stop_es-es.onnx` | Interrupção (**"Didi, para"**) | `es-ES` |

- **Regra de Memória:** No boot (e sempre que `language` for atualizado via BLE), o `openWakeWord` mantém apenas **2 modelos** carregados em memória: `didi.onnx` + `didi_stop_<lang>.onnx`.

### 4.2. Modelos STT `vosk` (`src/assets/models/vosk/`)
Provisionados pelo `full-setup.sh` (`docs/setup/uc-002.md`):

| Idioma (`language`) | Caminho do Modelo |
| :--- | :--- |
| `pt-BR` | `src/assets/models/vosk/pt-br/vosk-model-small-pt-0.3` |
| `en-US` | `src/assets/models/vosk/en-us/vosk-model-small-en-us-0.15` |
| `es-ES` | `src/assets/models/vosk/es-es/vosk-model-small-es-0.42` |

### 4.3. Efeitos Sonoros Locais (`src/assets/fx/`)

| Arquivo | Evento | Comportamento |
| :--- | :--- | :--- |
| `src/assets/fx/ready.mp3` | Ativação por **"Didi"** | Tocado imediatamente após reconhecer `"Didi"`. A captura de fala (`LISTENING_COMMAND`) inicia logo após sua reprodução. |
| `src/assets/fx/alert.mp3` | Comando de Volume Inválido | Tocado quando o usuário diz um valor de volume fora da faixa `0..10` ou não numérico (ex: `"volume -1"`, `"volume 15"`, `"volume pipoca"`). |
| `src/assets/fx/connection_error.mp3` | Sem Internet / Falha de Rede | Tocado quando um comando exige `edge-tts` ou Gemini e o dispositivo está sem internet ou ocorre erro/timeout de rede. |

---

## 5. Estratégia Multilíngue e Cache Dinâmico (Sem Tradução Hardcoded)

O sistema **não mantém dicionários de tradução hardcoded** para respostas faladas:

1. **Data (`UC-05` — Sem Gemini):**
   - Usa `Babel` (`babel.dates.format_date`) com o locale correspondente ao `language` (`pt_BR`, `en_US`, `es_ES`) para gerar a data por extenso (ex: `"quarta-feira, 20 de dezembro de 2026"`).
2. **Cache Dinâmico de Templates (SQLite / `data/cache/`):**
   - Quando `language` ou `tts_voice` é alterado via BLE (ou no boot se o cache estiver vazio) e `gemini_api_key` estiver configurada com internet disponível, o sistema solicita ao Gemini os templates curtos no idioma ativo:
     - `AI_UNAVAILABLE`: equivalente a *"Desculpe, meu cérebro não está disponível."*
     - `TIME_RESPONSE`: template de hora atual (ex: *"Agora são {HH}:{MM}."*).
     - `DATE_RESPONSE`: template de data atual (ex: *"Hoje é {DATE}."*, onde `{DATE}` é formatado pelo `Babel`).
     - `VOLUME_RESPONSE`: template de confirmação de volume (ex: *"Volume {LEVEL}."*).
   - **Fallback Zero-Config:** Caso `gemini_api_key` nunca tenha sido configurada, utiliza-se o texto padrão base (`"Desculpe, meu cérebro não está disponível."`) para `AI_UNAVAILABLE`.
3. **Mapeamento de Voz (`tts_voice` → `edge-tts`):**
   - O campo `tts_voice` do SQLite (`src/config/supported_options.py`) deve ser mapeado internamente para a voz neural correspondente do `edge-tts` no idioma ativo (ex: `pt-BR-FranciscaNeural` / `pt-BR-AntonioNeural`, `en-US-JennyNeural` / `en-US-GuyNeural`, `es-ES-ElviraNeural` / `es-ES-AlvaroNeural`).

---

## 6. Roteador de Comandos Locais (Normalização + Regex por Idioma)

Após a transcrição pelo `vosk`, o texto passa por normalização (**minúsculas, remoção de acentos e pontuação**) e é avaliado por expressões regulares / palavras-chave por idioma **antes** de acionar a IA:

| Intenção | `pt-BR` | `en-US` | `es-ES` | Destino |
| :--- | :--- | :--- | :--- | :--- |
| **Volume** | `\bvolume\b` | `\bvolume\b` | `\bvolumen\b` | `UC-03` |
| **Horas** | `\b(que horas sao\|qual a hora\|me diz as horas)\b` | `\b(what time is it\|whats the time\|tell me the time)\b` | `\b(que hora es\|que horas son\|dime la hora)\b` | `UC-04` |
| **Data** | `\b(que dia e hoje\|qual a data de hoje\|que dia hoje)\b` | `\b(what day is today\|whats todays date\|what is the date)\b` | `\b(que dia es hoy\|cual es la fecha de hoy)\b` | `UC-05` |
| **Outros** | Qualquer outro texto | Qualquer outro texto | Qualquer outro texto | `UC-06` (ou `UC-07` se sem API key) |

> **Nota sobre Volume (`UC-03`):** Ao detectar a palavra-chave de volume, o parser extrai o argumento subsequente (dígito, negativo ou numeral por extenso de `0` a `10` no idioma ativo). Se o argumento for inválido (`< 0`, `> 10` ou não numérico, como `"pipoca"`), o fluxo **não** vai para a IA: toca `src/assets/fx/alert.mp3` e retorna para `IDLE`.

---

## 7. Máquina de Estados, Áudio ALSA e Hot-Reload

1. **`IDLE` (Aguardando Acionamento):**
   - Monitora o stream de áudio (`16 kHz`, mono, `int16`) do `audio_input_device` configurado via `openwakeword` aguardando `didi.onnx`.
2. **`LISTENING_COMMAND` (Escutando Comando):**
   - Reproduz `src/assets/fx/ready.mp3` na saída `audio_output_device` e aguarda o término da reprodução antes de iniciar a captura do comando (evitando captar o próprio bip).
   - Monitora atividade de voz com `webrtcvad-wheels` e também monitora `didi_stop_<lang>.onnx` para cancelamento imediato.
   - **Regra de Silêncio:** Após detectar início de fala, uma pausa contínua de **1.0 segundo de silêncio** encerra a gravação e avança para `PROCESSING`.
   - **Timeout sem fala:** Se nenhuma fala for detectada em até **4.0 segundos**, retorna silenciosamente para `IDLE`.
3. **`PROCESSING` (Roteamento e Execução):**
   - Transcreve via `vosk`.
   - Avalia o Roteador Local (`UC-03`, `UC-04`, `UC-05`).
   - Se não corresponder, verifica `gemini_api_key` no SQLite (`UC-07` se vazia) ou encaminha para `UC-06` (Gemini + MCP).
   - Qualquer falha de conectividade no `edge-tts` ou Gemini aciona `UC-08` (`connection_error.mp3`).
4. **`SPEAKING` (Reproduzindo Resposta):**
   - Reproduz o áudio `.mp3` gerado pelo `edge-tts` via `mpg123 -q -a <audio_output_device>`.
   - Mantém o microfone ativo monitorando **`didi_stop_<lang>.onnx`** (`UC-02`). Ao detectar interrupção, encerra imediatamente o processo `mpg123` (`kill()` / `terminate()`) e retorna para `IDLE` em menos de `500 ms`.
5. **Hot-Reload via BLE:**
   - Alterações em `language`, `tts_voice`, `gemini_api_key`, `audio_input_device` ou `audio_output_device` via BLE (`docs/settings/uc-002.md`) devem notificar o pipeline de voz para recarregar os modelos ativos (`openwakeword` / `vosk`), reconfigurar streams ALSA e atualizar o cache dinâmico de frases no próximo ciclo `IDLE`.
