---
description: Regras e padrões de redação de documentações técnicas para agentes no repositório Didi (didi_agent_py e didi_app)
globs: **/*docs*/**/*.md
alwaysApply: true
---

# Diretrizes para Redação de Documentação Técnica (Didi)

- **Versão:** `1.2.0`
- **Data da Versão:** 2026-11-28
- **Status:** Ativo / Obrigatório

Este documento orienta os agentes Antigravity sobre os padrões rigorosos de criação, formatação, versionamento e evolução de documentos técnicos para ambos os subprojetos:
- **`didi_agent_py`**: Assistente de voz no Raspberry Pi 3 (Python 3.11+, BlueZ / dbus-next, BLE GATT Server, áudio, SQLite).
- **`didi_app`**: Aplicativo móvel nativo Android (Kotlin, Jetpack Compose, BLE GATT Client).

---

## 1. Padrão de Localização
- Especificações do assistente IoT: `didi_agent_py/docs/NNNN-<feature>.md`.
- Especificações do aplicativo Android: `didi_app/docs/NNNN-<feature>.md`.

---

## 2. Cabeçalho Obrigatório e Versionamento Semântico
Todo documento criado ou alterado em qualquer uma das pastas `docs/` deve conter no início:

```markdown
# [Título do Documento ou Feature]

- **ID do Documento:** `NNNN-<nome>`
- **Versão:** `1.0.0`
- **Data da Versão:** YYYY-MM-DD
- **Status:** [Rascunho | Proposta | Aprovado | Especificação de Implementação]
- **Componentes Relacionados:** [ex: didi_agent_py/src/... ou didi_app/src/...]

---
```

### Regra de Versionamento:
- Início estrito na versão **`1.0.0`**.
- Incremento obrigatório de **`+0.0.1`** a cada revisão/alteração (`1.0.1`, etc.).
- A alteração de versão no documento é a condição necessária para acionar ciclos de desenvolvimento registrados nos respectivos `HIST.md`.

---

## 3. Skills Antigravity Disponíveis
Para agilizar a criação de documentos, utilize ou recomende as skills:
- `/doc-agent`: Cria/revisa casos de uso para o Raspberry Pi (`didi_agent_py/docs/`).
- `/doc-app`: Cria/revisa casos de uso e telas para o aplicativo Android (`didi_app/docs/`).
