# AGENTS.md — Diretrizes de Implementação para Agentes Autônomos (didi_app)

- **Projeto:** `didi_app` (Aplicativo Android Nativo / Kotlin / Jetpack Compose)
- **Versão:** `1.0.0`
- **Data da Versão:** 2026-11-21
- **Status:** Ativo / Obrigatório

Este documento instrui os agentes autônomos (compatível com OpenCode / Coding Agents) sobre o fluxo rigoroso de trabalho e ciclo de vida de desenvolvimento no projeto **`didi_app`**.

---

## 1. Regras Operacionais de Implementação

### Regra 1: Implementar Apenas Um Caso de Uso por Vez
- O agente deve focar estritamente em **um único caso de uso** (ex: `UC01`, `UC02`) por ciclo de tarefa.
- É proibido implementar múltiplos casos de uso ou escopos não solicitados simultaneamente.
- O escopo deve permanecer delimitado à especificação técnica referenciada em `didi_app/docs/`.

### Regra 2: Verificação de Histórico (Nova Implementação vs. Update)
Antes de iniciar qualquer código:
1. O agente deve consultar o arquivo de histórico de implementações (`didi_app/HIST.md`).
2. O agente deve ler o documento do caso de uso em `didi_app/docs/` e verificar sua versão atual no cabeçalho (ex: `1.0.0`).
3. O agente deve comparar a versão atual do documento com os registros do `didi_app/HIST.md`:
   - **Caso não exista registro prévio do caso de uso/documento no `HIST.md`:** Trata-se de uma **Nova Implementação**.
   - **Caso já exista registro no `HIST.md`:** Comparar a versão registrada com a versão do documento. Se a versão do documento for superior (ex: doc está em `1.0.1` e o `HIST.md` possui `1.0.0`), trata-se de um **Update/Refatoração**.

### Regra 3: Idempotência e Bloqueio por Versão Inalterada
- Se o documento do caso de uso já constar no `didi_app/HIST.md` com a **mesma versão** atual do arquivo, **nenhuma implementação adicional deve ser feita**.
- O agente deve apenas reportar ao usuário que a versão atual já se encontra implementada e sincronizada.

### Regra 4: Atualização Obrigatória do `HIST.md`
Após concluir a implementação do caso de uso e a validação completa de testes (conforme `didi_app/docs/TECH.md`), o agente deve obrigatoriamente criar ou atualizar o arquivo `didi_app/HIST.md` contendo a tabela de rastreabilidade:

| Documento / Caso de Uso | Versão Implementada | Data | Tipo |
| :--- | :--- | :--- | :--- |
| `docs/0001-setup-wizard.md` (`UC01`) | `1.0.0` | `YYYY-MM-DD` | Nova Implementação |

---

## 2. Checklist Obrigatório de Execução do Agente

1. [ ] Ler a solicitação do usuário e identificar o documento e o Caso de Uso alvo em `didi_app/docs/`.
2. [ ] Consultar `didi_app/HIST.md` para checar versão anterior e status.
3. [ ] Ler `didi_app/docs/TECH.md` para relembrar as regras de engenharia (100% de cobertura de testes, boas práticas Android).
4. [ ] Se a versão já estiver no `didi_app/HIST.md`, finalizar informando que já está implementado.
5. [ ] Se for nova ou update, implementar código em `didi_app/src/`.
6. [ ] Implementar suíte de testes unitários cobrindo 100% das linhas e as regras do caso de uso.
7. [ ] Executar e validar a bateria de testes.
8. [ ] Registrar/atualizar o `didi_app/HIST.md` com o documento, versão e data atual (`YYYY-MM-DD`).
