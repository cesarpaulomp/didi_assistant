# Diretrizes Técnicas e Padrões de Desenvolvimento (TECH.md)

- **Versão:** `1.0.0`
- **Data da Versão:** 2026-11-21
- **Status:** Ativo

---

Este documento define as regras arquiteturais, padrões de engenharia e diretrizes de desenvolvimento obrigatórias que todos os desenvolvedores e agentes autônomos de IA devem seguir rigorosamente ao contribuir para o projeto **Didi**.

---

## Regra de Versionamento de Documentação
Todos os arquivos de documentação técnica (`docs/*.md`) devem conter um cabeçalho de versão iniciado em `1.0.0`. A cada revisão ou alteração subsequente no documento, o número de versão deve ser incrementado em `+0.0.1` (ex: `1.0.1`, `1.0.2`).

---

## 1. Cobertura de Testes e Regras de Negócio (Mandatório)

### Regra 1: Cobertura de Testes Unitários de 100% e Validação de Casos de Uso
- **100% de Cobertura de Linhas (Line Coverage):** Todo código-fonte criado ou alterado em `src/` deve possuir testes unitários correspondentes que garantam 100% de cobertura de linhas (`statements`, `branches`, `functions` e `lines`).
- **Aderência aos Casos de Uso:** Os testes unitários não devem apenas exercitar caminhos felizes de execução, mas sim validar explicitamente todas as regras de negócio, fluxos alternativos, validações de erro e restrições descritas nos documentos de casos de uso (ex: `docs/0001-settings.md` e PRDs subsequentes).
- **Sem Falsos Positivos:** Mocks devem ser estritamente tipados e refletir comportamentos reais dos componentes e subsistemas (ex: SQLite, ALSA, BLE, Gemini API).

---

## 2. Princípios de Engenharia e Boas Práticas

### 2.1. Consciência de Recursos de Hardware (Raspberry Pi 3)
- O hardware alvo possui apenas **1 GB de RAM** e processador ARMv7 quad-core.
- **Evitar Vazamentos de Memória e Processos Zumbis:** Recursos abertos (conexões de banco, streams de áudio, processos filhos de servidores MCP) devem ser devidamente fechados e gerenciados por ciclo de vida limpo.
- **Processamento sob Demanda:** Não manter buffers pesados em memória; utilizar streams nativos do Node.js sempre que manipular áudio ou I/O.
- **Subprocessos Efêmeros:** Comandos do sistema operacional (`arecord`, `aplay`, `nmcli`) devem ser invocados de forma pontual e controlada via `child_process.execFile` ou `spawn`, evitando spawning indiscriminado.

### 2.2. Tipagem e Qualidade de Código (TypeScript)
- **TypeScript Estrito (`strict: true`):** Proibido o uso de `any` explícito ou implícito, a menos que indispensável e explicitamente documentado o motivo.
- **Tratamento Resiliente de Erros:** Erros de hardware (ex: microfone desconectado, falha de conexão BLE ou Wi-Fi incorreto) devem ser capturados, tratados e registrados com logs claros, sem provocar *crashes* na aplicação principal.
- **Injeção de Dependências:** Classes e módulos de serviços devem permitir injeção de dependências (interfaces de repositório, drivers de áudio, clientes de rede) para facilitar testes unitários isolados e determinísticos.

---

## 3. Estrutura e Convenções de Testes
- **Localização dos Testes:** Arquivos de teste devem residir preferencialmente próximos ao código (`<nome>.spec.ts` ou `<nome>.test.ts`) ou espelhados na pasta `tests/unit/`.
- **Nomenclatura BDD:** Testes devem descrever o comportamento esperado usando estilo `describe` / `it`:
  - `describe('SettingsService', () => { it('deve mascarar a senha do wifi com exatamente 10 asteriscos', () => { ... }) })`
- **Validação de Casos de Uso:** Cada caso de uso documentado em `docs/` deve ter seu equivalente nominal nos blocos de teste para rastreabilidade de requisitos.
