# Projeto Didi — Assistente de Voz DIY (IoT)

- **Versão:** `1.0.0`
- **Data da Versão:** 2026-11-21
- **Status:** Aprovado

---

## 1. Visão Geral e Objetivo
O **Didi** é um assistente de voz inteligente e extensível projetado para rodar localmente em um **Raspberry Pi 3** (ARMv7 / Linux Raspberry Pi OS, 1 GB RAM). Ele substitui assistentes comerciais oferecendo captura de voz contínua, processamento de linguagem natural via API do Google Gemini, síntese de voz (TTS), configuração inicial via Bluetooth (BLE) e uma arquitetura modular de plugins baseada no padrão **MCP (Model Context Protocol)**.

**Não há interface web ou interface gráfica desktop neste projeto.** Toda a interação com o usuário ocorre exclusivamente por dois canais:
1. **Canal de Configuração (Bluetooth Low Energy - BLE):** Comunicação com um aplicativo mobile dedicado para pareamento inicial e gerenciamento de configurações (Wi-Fi, chave de API do Gemini, seleção de voz TTS, microfone e saída de áudio).
2. **Canal de Operação (Voz):** Escuta passiva em busca da palavra de ativação (*wake word*) **"Didi"** (com breve pausa de até 1 segundo), seguida de captura do comando, processamento pela IA e resposta falada.

---

## 2. Stack Tecnológica e Restrições de Hardware
- **Hardware Alvo:** Raspberry Pi 3 (1 GB RAM) + Microfone USB + Saída de áudio P2/USB.
- **Linguagem e Runtime:** Node.js (LTS) com TypeScript (`tsx` ou build ESM/CJS).
- **Persistência Local:** SQLite (preferencialmente `better-sqlite3`) para armazenar as preferências do usuário e credenciais de forma persistente.
- **Cérebro / IA:** SDK oficial `@google/genai` (Gemini API) com suporte a *Function Calling* e áudio/texto.
- **Extensibilidade (Plugins):** Arquitetura *MCP Host* via processos filhos (`child_process.spawn` com transporte `stdio`), carregando dinamicamente servidores MCP registrados na pasta `/mcp`.
- **Áudio e Sistema (Linux/ALSA):** Integração via utilitários nativos do Linux (`arecord`, `aplay`, `nmcli` / `wpa_cli` para Wi-Fi, BlueZ / `@abandonware/bleno` para BLE).

> **Atenção aos recursos de hardware:** Como o Raspberry Pi 3 possui apenas 1 GB de RAM, evite bibliotecas pesadas, processos em memória desnecessários ou múltiplos servidores HTTP rodando em paralelo. Prefira streams, processos sob demanda e utilitários nativos do sistema operacional.

---

## 3. Arquitetura de Pastas e Fluxo de Dados

```text
didi/
├── docs/                  # Especificações técnicas e pacotes de entrega (LEITURA OBRIGATÓRIA)
├── mcp/                   # Diretório de plugins/habilidades (cada subpasta é um MCP Server)
│   └── <nome-do-plugin>/
│       ├── mcp.json       # Manifesto de registro (nome, descrição, comando, enabled)
│       └── index.ts       # Implementação do servidor MCP via stdio
├── src/
│   ├── bluetooth/         # Servidor BLE e características GATT (GET/SET configurações)
│   ├── database/          # Conexão SQLite, migrations e repositórios de configuração
│   ├── audio/             # Detecção de wake word ("Didi"), gravação (STT) e reprodução (TTS)
│   ├── ai/                # Integração com Gemini API e orquestração de Function Calling
│   ├── mcp-host/          # Gerenciador de processos filhos e comunicação JSON-RPC com /mcp
│   └── index.ts           # Entrypoint principal e máquina de estados do assistente
└── package.json
```
