---
name: doc-agent
description: Elabora e revisa documentações técnicas e casos de uso para o projeto didi_agent_py (Raspberry Pi / Linux / IoT / Headless / BLE / Voz / Python). Use quando o usuário pedir para documentar ou criar casos de uso no didi_agent_py ou invocar /doc-agent.
---

# Skill: Redação de Documentação — `didi_agent_py`

Esta skill orienta a criação e atualização de especificações de casos de uso e documentos técnicos para o projeto **`didi_agent_py`** (serviço autônomo executado no Raspberry Pi 3 em Python).

---

## 1. Diretrizes de Contexto do `didi_agent_py`
- **Dispositivo Alvo:** Raspberry Pi 3 (ARMv7, 1 GB RAM, Linux Raspberry Pi OS).
- **Linguagem & Runtime:** Python 3.11+ (BlueZ / dbus-next / SQLite nativo).
- **Modo de Operação:** Totalmente *headless* (sem display gráfico, sem interface web).
- **Canais de Interação:**
  1. **Configuração:** Bluetooth Low Energy (BLE) com GATT Server (comunicação com app mobile `didi_app`).
  2. **Operação:** Comandos de voz com a wake word **"Didi"** (com pausa breve de até 1s).
- **Persistência:** SQLite (`sqlite3` nativo Python).
- **Segurança de Credenciais:** Nunca retornar senhas de Wi-Fi ou chaves de API nas consultas; usar booleanos (`hasPassword: true/false`, `isConfigured: true/false`).

---

## 2. Padrão de Nomenclatura e Localização
- Local de destino: `didi_agent_py/docs/NNNN-<nome-da-feature>.md` (onde `NNNN` é sequencial de 4 dígitos, ex: `0001-settings.md`).
- Documentos mestres: `didi_agent_py/docs/PRD.md` e `didi_agent_py/docs/TECH.md`.

---

## 3. Estrutura Obrigatória do Documento
Todo documento deve seguir rigorosamente o padrão:

```markdown
# [Título da Funcionalidade / Caso de Uso]

- **ID do Documento:** `NNNN-<nome>`
- **Versão:** `1.0.0`
- **Data da Versão:** YYYY-MM-DD
- **Status:** [Rascunho | Proposta | Aprovado | Especificação de Implementação]
- **Componentes Relacionados:** `didi_agent_py/src/...`

---

## 1. Visão Geral e Contexto
(Contextualizar o hardware Raspberry Pi, baixo uso de RAM e ausência de web/desktop).

## 2. Casos de Uso
### UCXX: [Nome do Caso de Uso]
- **Ator Principal:** [Usuário via App Mobile BLE | Usuário via Voz]
- **Pré-condições:**
- **Fluxo Principal:** (Passos determinísticos)
- **Fluxos Alternativos / Exceções:**

## 3. Modelo de Persistência (SQLite)
(Tabelas, schemas, índices, campos).

## 4. Contratos de Comunicação e Payloads
(UUIDs BLE, estruturas JSON GET/POST completas, integridade de segurança).

## 5. Integração com Sistema Operacional (Raspberry Pi OS)
(Uso de comandos nativos do ALSA `arecord`/`aplay`, rede `nmcli`/`wpa_cli`, controle de 1 GB RAM).
```

---

## 4. Regras de Versionamento e Rastreabilidade
- **Nova Documentação:** Começa estritamente em **`1.0.0`**.
- **Revisão/Atualização:** Incrementar em **`+0.0.1`** (ex: `1.0.1`).
- Informar ao usuário que a versão do documento é usada pelos agentes de implementação para conferência no `didi_agent_py/HIST.md`.
