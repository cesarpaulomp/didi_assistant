# Diretrizes Técnicas e Padrões de Desenvolvimento (TECH.md)

- **Versão:** `1.0.3`
- **Data da Versão:** 2026-11-30
- **Status:** Ativo
- **Ambiente/Linguagem:** Python 3.11+

---

Este documento define as regras arquiteturais, padrões de engenharia e diretrizes de desenvolvimento obrigatórias que todos os desenvolvedores e agentes autônomos de IA devem seguir rigorosamente ao contribuir para o projeto **Didi Python (`didi_agent_py`)**.

---

## Regra de Versionamento de Documentação
Todos os arquivos de documentação técnica (`docs/*.md`) devem conter um cabeçalho de versão iniciado em `1.0.0`. A cada revisão ou alteração subsequente no documento, o número de versão deve ser incrementado em `+0.0.1` (ex: `1.0.1`, `1.0.2`).

---

## 1. Gestão de Ambiente Virtual e Dependências

### 1.1. Padrão de Ambiente Virtual (`.venv`)
- O projeto adota estritamente o diretório `.venv/` na raiz de `didi_agent_py/` como o ambiente virtual oficial.
- Toda execução de scripts, runners de testes (`pytest`) ou instaladores (`pip`) deve apontar para os binários internos do `.venv`:
  - Linux/Raspberry Pi: `didi_agent_py/.venv/bin/python`, `didi_agent_py/.venv/bin/pytest`, `didi_agent_py/.venv/bin/pip`
  - Windows: `didi_agent_py\.venv\Scripts\python.exe`, `didi_agent_py\.venv\Scripts\pytest.exe`, `didi_agent_py\.venv\Scripts\pip.exe`

### 1.2. Registro Estrito no `requirements.txt`
- Qualquer novo pacote de terceiros importado em `src/` ou `tests/` **deve obrigatoriamente** ser declarado com sua respectiva versão mínima ou fixada no arquivo `requirements.txt` (e `pyproject.toml`).
- É estritamente proibido deixar dependências "invisíveis" (instaladas no ambiente, mas ausentes no `requirements.txt`).

---

## 1.2. Threads e Loop do Servidor BLE
- Objetos D-Bus (`MessageBus`, `Adapter`, proxies do BlueZ) pertencem ao loop asyncio principal do `BleServer`.
- Escritas GATT (settings e teste de audio) sao agendadas nesse loop com `run_coroutine_threadsafe` e **nunca bloqueiam** a thread principal. Nao use `asyncio.run` nem `join` dentro de um setter.
- Leituras GATT (getters) podem usar `_run_coro`, porque nao tocam em objetos D-Bus.
- Falhas de tarefas que escapam do controller sao registradas em `event=ble.task.error`.

---

## 2. Limites de Engenharia de Protocolo BLE (GATT / ATT MTU)

### 2.1. Limites Estritos de Tamanho de Payload
- **Teto do Atributo ATT:** 512 bytes.
- **Teto de Leitura Direta (Read Response):** MTU − 1 bytes (**511 bytes** para MTU negociado em 512).
- **Teto de Escrita Direta (Write Request):** MTU − 3 bytes (**509 bytes** para MTU negociado em 512).
- **Regra de Serialização UTF-8:** Payloads JSON transmitidos pelo BLE devem ser serializados com `ensure_ascii=False` e aferidos em contagem real de bytes UTF-8 (`len(json_str.encode('utf-8'))`).
- **Teto Seguro da Característica de Hardware:** A característica `0000D1D3` aplica poda automática de itens excedentes para garantir um limite estrito de **480 bytes** em UTF-8.

---

## 3. Cobertura de Testes e Regras de Negócio (Mandatório)

### Regra 1: Cobertura de Testes Unitários de 100% e Validação de Casos de Uso
- **100% de Cobertura de Linhas (Line Coverage):** Todo código-fonte criado ou alterado em `src/` deve possuir testes unitários correspondentes executados via `pytest` com plugin `pytest-cov`, garantindo 100% de cobertura de linhas (`statements`, `branches`, `functions` e `lines`).
- **Aderência aos Casos de Uso:** Os testes unitários não devem apenas exercitar caminhos felizes de execução, mas sim validar explicitamente todas as regras de negócio, fluxos alternativos, validações de erro e restrições descritas nos documentos de casos de uso (ex: `docs/settings/info.md`, `docs/settings/uc-00X.md` e PRDs subsequentes).
- **Sem Falsos Positivos:** Mocks (`unittest.mock`, `pytest-mock`, `unittest.mock.AsyncMock`) devem ser estritamente tipados e refletir comportamentos reais dos componentes e subsistemas (ex: SQLite, ALSA, BLE/BlueZ, Gemini API).

---

## 3. Princípios de Engenharia e Boas Práticas

### 3.1. Consciência de Recursos de Hardware (Raspberry Pi 3)
- O hardware alvo possui apenas **1 GB de RAM** e processador ARMv7 quad-core.
- **Evitar Vazamentos de Memória e Processos Zumbis:** Recursos abertos (conexões de banco SQLite, streams de áudio com `sounddevice`/`pyaudio`, processos filhos assíncronos de servidores MCP) devem ser devidamente fechados usando context managers (`async with` ou `with`) e gerenciados por ciclo de vida limpo.
- **Processamento sob Demanda:** Não manter buffers pesados em memória; utilizar geradores assíncronos (`async for`), streams e chunks sempre que manipular áudio ou I/O.
- **Subprocessos Efêmeros:** Comandos do sistema operacional (`arecord`, `aplay`, `nmcli`) devem ser invocados de forma pontual e controlada via `asyncio.create_subprocess_exec` ou `subprocess.run`, evitando spawning indiscriminado ou shells inseguros (`shell=False`).

### 3.2. Tipagem e Qualidade de Código (Python)
- **Tipagem Estrita (Type Hints com `mypy` / `pyright`):** Todas as funções, métodos e atributos de classes devem conter Type Hints explícitos (`typing`, `collections.abc`). Proibido o uso de `Any` genérico sem justificativa documentada.
- **Formatação e Linting:** Utilizar `ruff` ou `black` / `flake8` para garantir formatação consistente e PEP 8.
- **Tratamento Resiliente de Erros:** Erros de hardware (ex: microfone desconectado, falha de conexão BLE ou Wi-Fi incorreto) devem ser capturados, tratados com exceções customizadas e registrados com logs claros (`logging`), sem provocar encerramento abrupto (*crashes*) da aplicação principal.
- **Injeção de Dependências:** Classes e módulos de serviços devem permitir injeção de dependências (protocolos/interfaces de repositório, drivers de áudio, clientes de rede) para facilitar testes unitários isolados e determinísticos.

---

## 4. Estrutura e Convenções de Testes
- **Localização dos Testes:** Arquivos de teste devem residir em `tests/unit/` espelhando a estrutura de `src/` (ex: `tests/unit/test_settings_service.py` ou `test_<modulo>.py`).
- **Nomenclatura BDD / Clara:** Testes devem descrever o comportamento esperado usando funções descritivas ou classes de contexto:
  ```python
  def test_deve_mascarar_senha_wifi_com_booleano_has_password():
      ...
  ```
- **Execução do Test Runner:**
  ```bash
  # Sempre utilizando o interpretador do .venv:
  .venv/bin/pytest --cov=src --cov-report=term-missing --cov-fail-under=100
  ```
- **Validação de Casos de Uso:** Cada caso de uso documentado em `docs/` deve ter seu equivalente nominal nos blocos de teste para rastreabilidade de requisitos.

---

## 5. Logs Estruturados (Mandatório)

Todo código criado ou alterado em `src/` **deve emitir logs estruturados** que permitam rastrear o início, o resultado e os dados trocados em cada operação de caso de uso — especialmente operações BLE e de áudio. A ausência de logs é considerada defeito de implementação.

### 5.1. Configuração do Logger

Usar exclusivamente o módulo `logging` da biblioteca padrão. Cada módulo deve instanciar seu próprio logger com `__name__`:

```python
import logging
logger = logging.getLogger(__name__)
```

O nível de raiz deve ser configurado na inicialização da aplicação (`main.py` ou similar):

```python
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
```

### 5.2. Eventos Obrigatórios de Log por Operação

#### BLE — Escrita Recebida (POST / UC02 / UC03)
Sempre que o GATT Server receber uma escrita em qualquer característica, deve-se logar:

```python
logger.info("[BLE][WRITE] Característica=%s | Payload=%s", char_uuid, payload_str)
```

Exemplo real esperado ao receber salvamento de configurações (`0000D1D2`):
```
2026-11-30T14:00:01 [INFO] src.bluetooth.ble_server: [BLE][WRITE] Característica=0000D1D2 | Payload={"deviceName":"Didi Sala","language":"pt-BR","audio":{"selectedInput":"hw:1,0","selectedOutput":"hw:0,0"}}
```

Exemplo ao receber comando de teste de áudio (`0000D1D4`):
```
2026-11-30T14:00:05 [INFO] src.bluetooth.ble_server: [BLE][WRITE] Característica=0000D1D4 | Payload={"action":"play_test_sound","outputDevice":"hw:0,0"}
```

#### BLE — Leitura Respondida (GET / UC01)
Ao responder a uma leitura de característica, logar o payload enviado:

```python
logger.debug("[BLE][READ] Característica=%s | Bytes=%d | Payload=%s", char_uuid, len(data), payload_str)
```

Exemplo esperado na leitura de `0000D1D2`:
```
2026-11-30T14:00:02 [DEBUG] src.bluetooth.ble_server: [BLE][READ] Característica=0000D1D2 | Bytes=306 | Payload={"version":"1.0","deviceName":"Didi Sala","audio":{"selectedInput":"hw:1,0","selectedOutput":"hw:0,0"},...}
```

#### BLE — Notificação Enviada (NOTIFY / UC02 / UC03)
Ao emitir qualquer notificação BLE, logar:

```python
logger.info("[BLE][NOTIFY] Característica=%s | Payload=%s", char_uuid, payload_str)
```

Exemplo esperado após salvar configurações:
```
2026-11-30T14:00:03 [INFO] src.bluetooth.ble_settings_controller: [BLE][NOTIFY] Característica=0000D1D2 | Payload={"status":"success"}
```

Exemplo após tocar o áudio de teste:
```
2026-11-30T14:00:06 [INFO] src.bluetooth.audio_test_handler: [BLE][NOTIFY] Característica=0000D1D4 | Payload={"status":"playing","outputDevice":"hw:0,0"}
2026-11-30T14:00:08 [INFO] src.bluetooth.audio_test_handler: [BLE][NOTIFY] Característica=0000D1D4 | Payload={"status":"completed","outputDevice":"hw:0,0"}
```

#### Áudio — Reprodução (`src/audio/`)
```python
logger.info("[AUDIO][PLAY] Dispositivo=%s | Arquivo=%s", device_id, file_path)
logger.info("[AUDIO][PLAY][OK] Dispositivo=%s | Duração=%.2fs", device_id, elapsed)
logger.error("[AUDIO][PLAY][ERRO] Dispositivo=%s | Erro=%s", device_id, str(exc))
```

#### Configurações — Persistência (`src/settings/` / `src/database/`)
```python
logger.info("[SETTINGS][SAVE] Chaves=%s", list(payload.keys()))
logger.info("[SETTINGS][SAVE][OK] Chaves persistidas=%s", committed_keys)
logger.error("[SETTINGS][SAVE][ERRO] %s", str(exc))
```

#### Áudio — Detecção de Dispositivos ALSA
```python
logger.debug("[AUDIO][SCAN] Entradas detectadas=%d | Saídas detectadas=%d", len(inputs), len(outputs))
logger.debug("[AUDIO][SCAN] Saídas: %s", [d.id for d in outputs])
```

### 5.3. Níveis de Log por Contexto

| Nível      | Uso                                                                 |
|:-----------|:--------------------------------------------------------------------|
| `DEBUG`    | Payloads completos (GET), listas ALSA, detalhes de parsing         |
| `INFO`     | Início e sucesso de operações BLE (WRITE, NOTIFY), reprodução áudio |
| `WARNING`  | Fallback ativado (ex: P2 default por ausência de seleção), truncamento de payload |
| `ERROR`    | Falhas de hardware, erros de validação BLE, exceções capturadas     |
| `CRITICAL` | Falha ao inicializar GATT Server ou BLE adapter                     |

### 5.4. Regras Obrigatórias

- **Nunca logar credenciais em texto plano:** `wifi.password`, `gemini.apiKey` e qualquer chave secreta devem ser **omitidos** ou substituídos por `***` nos logs.
- **Payload BLE truncado em log:** Payloads acima de 200 caracteres no log devem ser truncados com `payload_str[:200] + "…"` para não poluir o terminal no Raspberry Pi.
- **Log de fallback P2:** Sempre que o sistema adotar `hw:0,0` como saída default por ausência de configuração, emitir `WARNING`:
  ```python
  logger.warning("[AUDIO][DEFAULT] Nenhuma saída configurada. Usando P2 padrão: hw:0,0")
  ```
- **Log de início de servidor BLE:** Ao subir o GATT Server, logar todos os UUIDs registrados:
  ```python
  logger.info("[BLE][SERVER] Serviço GATT ativo | UUID=%s | Características=%s", SERVICE_UUID, [SETTINGS_UUID, HARDWARE_UUID, AUDIO_TEST_UUID])
  ```
