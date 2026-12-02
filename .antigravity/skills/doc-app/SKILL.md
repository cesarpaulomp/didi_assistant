---
name: doc-app
description: Elabora e revisa documentações técnicas, telas, fluxos UX e integração BLE para o projeto didi_app (App Nativo Android / Kotlin / Jetpack Compose). Use quando o usuário pedir para documentar ou criar casos de uso no didi_app ou invocar /doc-app.
---

# Skill: Redação de Documentação — `didi_app`

Esta skill orienta a criação e atualização de especificações de casos de uso, telas, fluxos de usuário e contratos de integração para o projeto **`didi_app`** (aplicativo nativo Android de controle do Didi).

---

## 1. Diretrizes de Contexto do `didi_app`
- **Plataforma:** Aplicativo Nativo Android (Kotlin / Jetpack Compose / Coroutines / Flow).
- **Finalidade:** Fornecer interface móvel elegante e intuitiva para pareamento BLE, descoberta de rede Wi-Fi local e parametrização do assistente `didi_agent`.
- **Comunicação:** Bluetooth Low Energy (BLE) Client (GATT Client).
- **Responsabilidades do App:**
  - Escanear redes Wi-Fi disponíveis no smartphone para oferecer opções ao usuário.
  - Conectar ao GATT Server do Didi (UUID `0000D1D1-0000-1000-8000-00805F9B34FB`).
  - Ler configurações via característica GATT (`settings/uc-001` do agente) e exibir opções (idiomas, vozes TTS, microfones, saídas de áudio).
  - Enviar payload consolidado via escrita GATT (`settings/uc-002` do agente).

---

## 2. Padrão de Nomenclatura e Localização
- Pasta da feature: `didi_app/docs/<nome-da-feature>/` (ex: `didi_app/docs/ble-scan-connect/`, `didi_app/docs/device-configuration/`).
  - `info.md`: Informações compartilhadas relevantes para todos os casos de uso da feature (visão geral, índice de casos de uso, componentes de UI Jetpack Compose, integração BLE e permissões Android).
  - `uc-00X.md`: Regra de negócio individual por caso de uso (ex: `uc-000.md`, `uc-001.md`).
- Documentos mestres: `didi_app/docs/PRD.md` e `didi_app/docs/TECH.md`.

---

## 3. Estrutura Obrigatória dos Documentos

### 3.1. `info.md` (Contexto Compartilhado da Feature)
```markdown
# Informações Gerais: [Título da Funcionalidade / Tela]

- **ID do Documento:** `<feature>/info`
- **Versão:** `1.0.0`
- **Data da Versão:** YYYY-MM-DD
- **Status:** [Rascunho | Proposta | Aprovado | Especificação de Implementação]
- **Componentes Relacionados:** `didi_app/app/src/...`

---

## 1. Visão Geral e Contexto
(Objetivo da tela ou fluxo móvel no app Android).

## 2. Índice de Casos de Uso
- [`uc-001.md`](./uc-001.md): [Nome do Caso de Uso]

## 3. Componentes de UI e Fluxo de Telas (Jetpack Compose)
(Descrição das telas, estados de UI `StateFlow`, diálogos e componentes visuais).

## 4. Integração BLE e Contratos com didi_agent
(Estrutura de dados consumida e enviada para o dispositivo Didi via BLE).

## 5. Permissões e Requisitos de Sistema Android
(Permissões em AndroidManifest.xml: `BLUETOOTH_SCAN`, `BLUETOOTH_CONNECT`, `ACCESS_FINE_LOCATION`, etc.).
```

### 3.2. `uc-00X.md` (Regra de Negócio por Caso de Uso)
```markdown
# UC-00X: [Nome do Caso de Uso]

- **ID do Documento:** `<feature>/uc-00X`
- **Versão:** `1.0.0`
- **Data da Versão:** YYYY-MM-DD
- **Status:** [Rascunho | Proposta | Aprovado | Especificação de Implementação]
- **Contexto Compartilhado:** [`info.md`](./info.md)
- **Componentes Relacionados:** `didi_app/app/src/...`

---

## Regra de Negócio e Especificação

- **Ator Principal:** Usuário final (App Mobile).
- **Pré-condições:** (ex: Bluetooth habilitado, permissões de localização/Nearby Devices concedidas).
- **Fluxo Principal:** (Passo a passo da interação do usuário com a UI).
- **Fluxos Alternativos / Exceções:** (ex: falha de pareamento BLE, Wi-Fi sem conexão).
```

---

## 4. Regras de Versionamento e Rastreabilidade
- **Nova Documentação:** Inicia em **`1.0.0`**.
- **Revisão/Atualização:** Incrementar em **`+0.0.1`** (ex: `1.0.1`).
- As implementações no Android devem ser rastreadas no `didi_app/HIST.md`.
