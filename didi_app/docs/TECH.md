# Diretrizes Técnicas e Padrões de Desenvolvimento Android (TECH.md)

- **Projeto:** `didi_app` (Android Nativo / Kotlin / Jetpack Compose)
- **Versão:** `1.0.0`
- **Data da Versão:** 2026-11-21
- **Status:** Ativo

---

Este documento define as regras arquiteturais, padrões de engenharia e requisitos obrigatórios para o desenvolvimento do aplicativo móvel **`didi_app`**.

---

## 1. Cobertura de Testes e Regras de Negócio (Mandatório)

### Regra 1: Cobertura de Testes Unitários de 100% e Validação de Casos de Uso
- **100% de Cobertura de Linhas:** Todo código de regras de negócio, viewmodels, repositórios e parsers BLE criados em `src/` deve ter 100% de cobertura de testes unitários.
- **Validação de Casos de Uso:** Cada caso de uso documentado em `didi_app/docs/` deve ser expressamente testado em seus fluxos de sucesso, tratamento de permissões e falhas de conexão BLE.

---

## 2. Padrões de Engenharia Android

- **Stack:** Kotlin, Jetpack Compose, Material 3, Coroutines, StateFlow.
- **Arquitetura:** MVVM / MVI desacoplado com repositórios e injeção de dependências.
- **Comunicação BLE:** Gerenciamento seguro de conexão BLE, fragmentação de pacotes e tratamento gracioso de desconexões com feedback ao usuário.
- **Permissões:** Fluxos adequados para permissões em tempo de execução no Android 12+ (`BLUETOOTH_SCAN`, `BLUETOOTH_CONNECT`, etc.).

---

## 3. Regra de Versionamento de Documentação
Todos os arquivos em `didi_app/docs/*.md` devem conter cabeçalho iniciando na versão `1.0.0`, com incrementos de `+0.0.1` a cada alteração ou refinamento subsequente.
