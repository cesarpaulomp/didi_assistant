# Diretrizes Técnicas e Padrões de Desenvolvimento (TECH.md)

- **Versão:** `1.0.2`
- **Data da Versão:** 2026-11-29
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
- **Aderência aos Casos de Uso:** Os testes unitários não devem apenas exercitar caminhos felizes de execução, mas sim validar explicitamente todas as regras de negócio, fluxos alternativos, validações de erro e restrições descritas nos documentos de casos de uso (ex: `docs/0001-settings.md` e PRDs subsequentes).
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
