# AGENTS.md — Diretrizes de Implementação para Agentes Autônomos (didi_app)

- **Projeto:** `didi_app` (Aplicativo Android Nativo / Kotlin / Jetpack Compose)
- **Versão:** `1.1.0`
- **Data da Versão:** 2026-11-29
- **Status:** Ativo / Obrigatório

Este documento instrui os agentes autônomos (compatível com OpenCode / Coding Agents) sobre o fluxo rigoroso de trabalho e ciclo de vida de desenvolvimento no projeto **`didi_app`**.

---

## 1. Regras Operacionais de Implementação

### Regra 1: Escopo e Execução de Casos de Uso
- O agente pode implementar **um ou múltiplos casos de uso** (ex: `UC01`, `UC02`, `UC04`) em um mesmo ciclo de tarefa, conforme solicitado pelo usuário ou quando casos de uso correlacionados fizerem parte da mesma funcionalidade/documento.
- O escopo deve permanecer rigorosamente delimitado às especificações técnicas referenciadas em `didi_app/docs/`.
- É proibido implementar escopos arbitrários não documentados ou não solicitados.

### Regra 2: Verificação de Histórico (Nova Implementação vs. Update)
Antes de iniciar qualquer código:
1. O agente deve consultar o arquivo de histórico de implementações (`didi_app/HIST.md`).
2. O agente deve ler o(s) documento(s) dos casos de uso em `didi_app/docs/` e verificar a versão atual no cabeçalho (ex: `1.0.0`, `1.0.3`).
3. Para cada caso de uso solicitado, comparar a versão atual do documento com os registros do `didi_app/HIST.md`:
   - **Caso não exista registro prévio do caso de uso/documento no `HIST.md`:** Trata-se de uma **Nova Implementação**.
   - **Caso já exista registro no `HIST.md`:** Comparar a versão registrada com a versão do documento. Se a versão do documento for superior (ex: doc está em `1.0.3` e o `HIST.md` possui `1.0.2`), trata-se de um **Update/Refatoração**.

### Regra 3: Idempotência e Bloqueio por Versão Inalterada
- Se todos os casos de uso solicitados de um documento já constarem no `didi_app/HIST.md` com a **mesma versão** atual do arquivo, **nenhuma implementação adicional deve ser feita**.
- O agente deve apenas reportar ao usuário que a versão atual já se encontra implementada e sincronizada.
- Caso apenas parte dos casos de uso solicitados esteja desatualizada ou pendente de implementação, o agente deve implementar os casos de uso pendentes/atualizados e manter os demais.

### Regra 4: Atualização Obrigatória do `HIST.md`
Após concluir a implementação dos casos de uso e a validação completa de testes (conforme `didi_app/docs/TECH.md`), o agente deve obrigatoriamente registrar ou atualizar cada caso de uso implementado no arquivo `didi_app/HIST.md` contendo a tabela de rastreabilidade:

| Documento / Caso de Uso | Versão Implementada | Data | Tipo | Observações |
| :--- | :--- | :--- | :--- | :--- |
| `docs/0002-device-configuration.md` (`UC01`) | `1.0.3` | `YYYY-MM-DD` | Update/Refatoracao | Leitura particionada sequencial BLE |
| `docs/0002-device-configuration.md` (`UC04`) | `1.0.3` | `YYYY-MM-DD` | Update/Refatoracao | Escrita atômica unificada BLE |

---

## 2. Checklist Obrigatório de Execução do Agente

1. [ ] Ler a solicitação do usuário e identificar o(s) documento(s) e Caso(s) de Uso alvo em `didi_app/docs/`.
2. [ ] Consultar `didi_app/HIST.md` para checar versão anterior e status de cada caso de uso.
3. [ ] Ler `didi_app/docs/TECH.md` para relembrar as regras de engenharia (100% de cobertura de testes, limites ATT 511/509 bytes, chamadas sequenciais GATT, boas práticas Android).
4. [ ] Se todas as versões já estiverem no `didi_app/HIST.md`, finalizar informando que já está implementado.
5. [ ] Se for nova ou update, implementar código em `didi_app/src/`.
6. [ ] Implementar suíte de testes unitários cobrindo 100% das linhas e as regras de todos os casos de uso implementados.
7. [ ] Executar e validar a bateria de testes.
8. [ ] Registrar/atualizar o `didi_app/HIST.md` para cada caso de uso implementado com o documento, versão e data atual (`YYYY-MM-DD`).
