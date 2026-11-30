# Diretrizes Técnicas e Padrões de Desenvolvimento Android (TECH.md)

- **Projeto:** `didi_app` (Android Nativo / Kotlin / Jetpack Compose)
- **Versão:** `1.0.2`
- **Data da Versão:** 2026-11-30
- **Status:** Ativo

---

Este documento define as regras arquiteturais, padrões de engenharia e requisitos obrigatórios para o desenvolvimento do aplicativo móvel **`didi_app`**.

---

## 1. Cobertura de Testes e Regras de Negócio (Mandatório)

### Regra 1: Cobertura de Testes Unitários de 100% e Validação de Casos de Uso
- **100% de Cobertura de Linhas:** Todo código de regras de negócio, viewmodels, repositórios e parsers BLE criados em `src/` deve ter 100% de cobertura de testes unitários.
- **Validação de Casos de Uso:** Cada caso de uso documentado em `didi_app/docs/` deve ser expressamente testado em seus fluxos de sucesso, tratamento de permissões e falhas de conexão BLE.
- **Uso de Robolectric Permitido:** É expressamente permitido o uso do framework **Robolectric** para testes unitários executados na JVM (`test/`), visando simular componentes do framework Android (como `Context`, `BluetoothAdapter`, `BluetoothGatt`, `Intent`, `Looper` e ciclo de vida) sem a necessidade de emuladores ou dispositivos físicos lentos.
  - Testes com Robolectric devem manter rápida execução na JVM.
  - Recomenda-se configurar `testOptions { unitTests.isIncludeAndroidResources = true }` caso recursos ou assets sejam avaliados.
  - Deve-se priorizar o isolamento via injeção de dependência e fakes/mocks, utilizando Robolectric sempre que classes do SDK Android forem requeridas no fluxo de teste unitário.

---

## 2. Padrões de Engenharia Android e Protocolo BLE

- **Stack:** Kotlin, Jetpack Compose, Material 3, Coroutines, StateFlow.
- **Arquitetura:** MVVM / MVI desacoplado com repositórios e injeção de dependências.
- **Limites de Engenharia BLE (ATT MTU 512):**
  - Solicitação explícita de `requestMtu(512)` no handshake.
  - Teto de atributo ATT: **512 bytes**.
  - Limite de leitura simples direta: MTU − 1 = **511 bytes**.
  - Limite de escrita direta: MTU − 3 = **509 bytes**.
  - **Operações Sequenciais:** Uma única operação GATT pendente por vez. Leituras particionadas (`0000D1D2` e `0000D1D3`) são encadeadas sequencialmente via callbacks.
- **Permissões:** Fluxos adequados para permissões em tempo de execução no Android 12+ (`BLUETOOTH_SCAN`, `BLUETOOTH_CONNECT`, etc.).

---

## 3. Regra de Versionamento de Documentação
Todos os arquivos em `didi_app/docs/*.md` devem conter cabeçalho iniciando na versão `1.0.0`, com incrementos de `+0.0.1` a cada alteração ou refinamento subsequente.
