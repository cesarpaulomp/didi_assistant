---
description: Regras e padrões de redação de documentações técnicas para agentes no projeto Didi
globs: docs/**/*.md
alwaysApply: true
---

# Diretrizes para Redação de Documentação (DOCS_AGENTS.md)

- **Versão:** `2.0.0`
- **Data da Versão:** 2026-12-02
- **Status:** Ativo / Obrigatório

Este documento orienta os agentes autônomos (Antigravity, OpenCode, Coding Agents) sobre os padrões rigorosos de criação, formatação, versionamento e evolução de documentos técnicos na pasta `docs/` do projeto **Didi**.

---

## 1. Regras Fundamentais de Redação

### 1.1. Cabeçalho Obrigatório e Versionamento Semântico
Todo documento criado ou mantido em `docs/` deve conter no início o seguinte bloco de metadados:

```markdown
# [Título do Documento ou Feature]

- **ID do Documento:** `[ex: settings/info ou settings/uc-001]` (quando aplicável)
- **Versão:** `1.0.0`
- **Data da Versão:** YYYY-MM-DD
- **Status:** [Rascunho | Proposta | Aprovado | Especificação de Implementação]
- **Componentes Relacionados:** `[ex: src/bluetooth/, src/database/]` (quando aplicável)

---
```

#### Regra de Incremento de Versão:
- Todo novo documento inicia estritamente na versão **`1.0.0`**.
- A cada revisão, refinamento ou alteração do documento, a versão **deve ser incrementada em `+0.0.1`** (ex: `1.0.1`, `1.0.2`).
- A `Data da Versão` deve ser atualizada para a data corrente (`YYYY-MM-DD`).

---

## 2. Nomenclatura e Organização de Arquivos em `docs/`

1. **Documentos Mestres e Estruturais:**
   - `docs/PRD.md`: Visão geral do produto, restrições de hardware e arquitetura macro.
   - `docs/TECH.md`: Padrões de código, 100% de cobertura de testes e requisitos de engenharia.
2. **Especificações de Funcionalidades / Casos de Uso (Estrutura por Pasta):**
   - Padrão de organização: `docs/<nome-da-feature>/` (ex: `docs/setup/`, `docs/settings/`).
   - `docs/<nome-da-feature>/info.md`: Informações compartilhadas relevantes para todos os casos de uso da feature (visão geral, índice de casos de uso, persistência, contratos BLE, payloads e integração com o SO).
   - `docs/<nome-da-feature>/uc-00X.md`: Regra de negócio e especificação individual de cada caso de uso (ex: `uc-001.md`, `uc-002.md`).

---

## 3. Estrutura Padrão para Especificações Técnicas de Features

Ao escrever uma nova especificação de funcionalidade em `docs/<nome-da-feature>/`:

### 3.1. Arquivo `info.md`
1. **Visão Geral e Contexto:**
   - Propósito da funcionalidade e premissas operacionais (ex: Raspberry Pi 3, 1 GB RAM, canais BLE ou Voz, ausência de interface web/desktop).
2. **Índice de Casos de Uso:**
   - Links relativos para os arquivos `uc-00X.md` da pasta.
3. **Modelo de Persistência / Dados:**
   - Definição de schemas SQLite, tabelas e chaves de configuração.
4. **Contratos de Comunicação e Payloads:**
   - UUIDs de serviços/características BLE (ou interfaces de áudio/eventos).
   - Exemplos JSON completos para operações (GET/POST/Eventos).
   - Políticas de segurança para dados sensíveis (ex: booleanos `hasPassword`/`isConfigured` em vez de expor senhas e API keys).
5. **Integração com Sistema Operacional / Restrições:**
   - Detalhar utilitários nativos (`nmcli`, `wpa_cli`, `arecord`, `aplay`) e medidas para não estourar 1 GB de RAM.

### 3.2. Arquivos `uc-00X.md`
Cada caso de uso deve residir em seu próprio arquivo (`uc-001.md`, `uc-002.md`, etc.) referenciando `./info.md` e contendo:
- **Ator Principal:** Usuário via App Mobile, Usuário via Voz, etc.
- **Pré-condições:** Estados de rede, Bluetooth, hardware ou banco de dados necessários.
- **Fluxo Principal:** Passo a passo numerado, claro e determinístico.
- **Fluxos Alternativos / Exceções:** Falha de hardware, dados inválidos, timeout.

---

## 4. Diretrizes de Estilo e Conteúdo

- **Linguagem:** Português técnico claro, conciso e com ortografia impecável.
- **Terminologia Consistente:**
  - *Wake Word*: sempre "Didi" (com breve pausa de até 1s).
  - Canais de comunicação: exclusivamente BLE (Configuração) ou Voz (Operação).
  - Headless: sem interface gráfica web ou desktop.
- **Rastreabilidade com Testes e Implementação:**
  - Cada requisito e regra de negócio deve ser redigida de forma verificável para que os testes unitários possam comprovar 100% de aderência ao caso de uso (conforme `docs/TECH.md`).
- **Idempotência com o `HIST.md`:**
  - Lembre-se de que agentes consultam a versão do documento contra o `HIST.md` para decidir se implementam código. Ao alterar regras de negócio, incremente a versão do documento para destravar o ciclo de atualização no código.
