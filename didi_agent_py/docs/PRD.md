# Projeto Didi — Assistente de Voz DIY (IoT)

- **Versão:** `1.0.1`
- **Data da Versão:** 2026-11-29
- **Status:** Aprovado
- **Ambiente/Linguagem:** Python 3.11+

---

## 1. Visão Geral e Objetivo
O **Didi** é um assistente de voz inteligente e extensível projetado para rodar localmente em um **Raspberry Pi 3** (ARMv7 / Linux Raspberry Pi OS, 1 GB RAM) desenvolvido em **Python**. Ele substitui assistentes comerciais oferecendo captura de voz contínua, processamento de linguagem natural via API do Google Gemini, síntese de voz (TTS), configuração inicial via Bluetooth (BLE) e uma arquitetura modular de plugins baseada no padrão **MCP (Model Context Protocol)**.

**Não há interface web ou interface gráfica desktop neste projeto.** Toda a interação com o usuário ocorre exclusivamente por dois canais:
1. **Canal de Configuração (Bluetooth Low Energy - BLE):** Comunicação com um aplicativo mobile dedicado para pareamento inicial e gerenciamento de configurações (Wi-Fi, chave de API do Gemini, seleção de voz TTS, microfone e saída de áudio).
   - O protocolo adota características particionadas para garantir que nenhum payload ultrapasse o limite de **511 bytes** de leitura direta e **509 bytes** de escrita direta do ATT (com MTU 512).
2. **Canal de Operação (Voz):** Escuta passiva em busca da palavra de ativação (*wake word*) **"Didi"** (com breve pausa de até 1 segundo), seguida de captura do comando, processamento pela IA e resposta falada.

---

## 2. Stack Tecnológica e Restrições de Hardware
- **Hardware Alvo:** Raspberry Pi 3 (1 GB RAM) + Microfone USB + Saída de áudio P2/USB.
- **Linguagem e Runtime:** Python 3.11+ (com `asyncio` e gerenciador de dependências `poetry` ou `pip` / `pyproject.toml`).
- **Persistência Local:** SQLite nativo via módulo padrão `sqlite3` (ou ORM/Query Builder leve assíncrono como `aiosqlite`) para armazenar as preferências do usuário e credenciais de forma persistente.
- **Cérebro / IA:** SDK oficial `google-genai` (Google Gen AI SDK para Python) com suporte a *Function Calling*, áudio e texto.
- **Extensibilidade (Plugins):** Arquitetura *MCP Host* via subprocessos assíncronos (`asyncio.create_subprocess_exec` com transporte `stdio`), utilizando o SDK oficial `mcp` para Python (`mcp.client.stdio`), carregando dinamicamente servidores MCP registrados na pasta `/mcp`.
- **Servidor BLE (GATT):** Servidor BLE nativo em Linux através de BlueZ / D-Bus via `bleak` ou `bluez-peripheral` / `dbus-fast` para publicação de serviços GATT e características (`read`, `write`, `notify`).
- **Áudio e Sistema (Linux/ALSA):** Integração via utilitários nativos do Linux e bibliotecas de áudio otimizadas (`sounddevice`, `pyaudio`, `arecord`, `aplay`, `nmcli` / `wpa_cli` para Wi-Fi).

> **Atenção aos recursos de hardware:** Como o Raspberry Pi 3 possui apenas 1 GB de RAM, evite bibliotecas pesadas, processos em memória desnecessários ou múltiplos servidores HTTP rodando em paralelo. Prefira streams, geradores assíncronos, processos sob demanda e utilitários nativos do sistema operacional.

---

## 3. Arquitetura de Pastas e Fluxo de Dados

```text
didi_agent_py/
├── docs/                  # Especificações técnicas e pacotes de entrega (LEITURA OBRIGATÓRIA)
├── mcp/                   # Diretório de plugins/habilidades (cada subpasta é um MCP Server)
│   └── <nome-do-plugin>/
│       ├── mcp.json       # Manifesto de registro (nome, descrição, comando, enabled)
│       └── main.py        # Implementação do servidor MCP via stdio (Python)
├── src/
│   ├── bluetooth/         # Servidor BLE e características GATT (GET/SET configurações)
│   ├── database/          # Conexão SQLite, migrations e repositórios de configuração
│   ├── audio/             # Detecção de wake word ("Didi"), gravação (STT) e reprodução (TTS)
│   ├── ai/                # Integração com Gemini API e orquestração de Function Calling
│   ├── mcp_host/          # Gerenciador de processos filhos e comunicação JSON-RPC com /mcp
│   ├── network/           # Integração com nmcli / wpa_cli para Wi-Fi
│   ├── settings/          # Serviços e regras de negócio de configuração
│   └── main.py            # Entrypoint principal e máquina de estados do assistente
├── tests/
│   └── unit/              # Suíte de testes unitários com pytest
├── pyproject.toml         # Configuração do projeto, dependências e pytest/coverage
└── README.md
```
