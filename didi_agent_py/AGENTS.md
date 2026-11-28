# AGENTS.md — Diretrizes de Implementação para Agentes Autônomos (didi_agent_py)

- **Projeto:** `didi_agent_py` (Assistente de Voz IoT / Raspberry Pi 3 em Python)
- **Versão:** `1.1.0`
- **Data da Versão:** 2026-11-28
- **Status:** Ativo / Obrigatório

Este documento instrui os agentes autônomos (compatível com OpenCode / Coding Agents / Antigravity) sobre o fluxo rigoroso de trabalho e ciclo de vida de desenvolvimento no projeto **`didi_agent_py`**.

---

## 1. Regras Operacionais de Implementação

### Regra 1: Implementar Apenas Um Caso de Uso por Vez
- O agente deve focar estritamente em **um único caso de uso** (ex: `UC01`, `UC02`) por ciclo de tarefa.
- É proibido implementar múltiplos casos de uso ou escopos não solicitados simultaneamente.
- O escopo deve permanecer delimitado à especificação técnica referenciada em `didi_agent_py/docs/`.

### Regra 2: Verificação de Histórico (Nova Implementação vs. Update)
Antes de iniciar qualquer código:
1. O agente deve consultar o arquivo de histórico de implementações (`didi_agent_py/HIST.md`).
2. O agente deve ler o documento do caso de uso em `didi_agent_py/docs/` e verificar sua versão atual no cabeçalho (ex: `1.0.0`).
3. O agente deve comparar a versão atual do documento com os registros do `didi_agent_py/HIST.md`:
   - **Caso não exista registro prévio do caso de uso/documento no `HIST.md`:** Trata-se de uma **Nova Implementação**.
   - **Caso já exista registro no `HIST.md`:** Comparar a versão registrada com a versão do documento. Se a versão do documento for superior (ex: doc está em `1.0.1` e o `HIST.md` possui `1.0.0`), trata-se de um **Update/Refatoração**.

### Regra 3: Idempotência e Bloqueio por Versão Inalterada
- Se o documento do caso de uso já constar no `didi_agent_py/HIST.md` com a **mesma versão** atual do arquivo, **nenhuma implementação adicional deve ser feita**.
- O agente deve apenas reportar ao usuário que a versão atual já se encontra implementada e sincronizada.

### Regra 4: Gestão Obrigatória de Ambiente Virtual (`.venv`) e Dependências (`requirements.txt`)
- **Ambiente Virtual Obrigatório:** Todo comando de instalação ou execução de testes deve utilizar estritamente o ambiente virtual da raiz do projeto localizado em `didi_agent_py/.venv/`.
  - Windows: `didi_agent_py\.venv\Scripts\python.exe` / `pytest.exe`
  - Linux/Raspberry Pi: `didi_agent_py/.venv/bin/python` / `pytest`
- **Registro Obrigatório de Dependências:** Se o caso de uso exigir a introdução de uma nova biblioteca ou pacote externo:
  1. O agente **NUNCA deve apenas importar o pacote** no código.
  2. O agente **DEVE obrigatoriamente adicionar o pacote com sua versão** no arquivo `didi_agent_py/requirements.txt` (e/ou `pyproject.toml`).
  3. O agente deve instalar a biblioteca no `.venv` utilizando o executável do ambiente virtual (`.venv/bin/pip install -r requirements.txt`).

### Regra 5: Atualização Obrigatória do `HIST.md`
Após concluir a implementação do caso de uso e a validação completa de testes (conforme `didi_agent_py/docs/TECH.md`), o agente deve obrigatoriamente criar ou atualizar o arquivo `didi_agent_py/HIST.md` contendo a tabela de rastreabilidade:

| Documento / Caso de Uso | Versão Implementada | Data | Tipo |
| :--- | :--- | :--- | :--- |
| `docs/0001-settings.md` (`UC01`) | `1.0.0` | `YYYY-MM-DD` | Nova Implementação |
| `docs/0001-settings.md` (`UC02`) | `1.0.0` | `YYYY-MM-DD` | Nova Implementação |

---

## 2. Checklist Obrigatório de Execução do Agente

1. [ ] Ler a solicitação do usuário e identificar o documento e o Caso de Uso alvo em `didi_agent_py/docs/`.
2. [ ] Consultar `didi_agent_py/HIST.md` para checar versão anterior e status.
3. [ ] Ler `didi_agent_py/docs/TECH.md` para relembrar as regras de engenharia (100% de cobertura com pytest, type hints, restrição de 1 GB de RAM).
4. [ ] Se a versão já estiver no `didi_agent_py/HIST.md`, finalizar informando que já está implementado.
5. [ ] **Verificar dependências:** Caso necessite de novas bibliotecas, adicioná-las ao `requirements.txt` e instalá-las no `.venv`.
6. [ ] Implementar o código em `didi_agent_py/src/`.
7. [ ] Implementar suíte de testes unitários em `didi_agent_py/tests/unit/` cobrindo 100% das linhas e regras de negócio.
8. [ ] Executar os testes usando o pytest do `.venv` (`.venv/bin/pytest --cov=src`).
9. [ ] Registrar/atualizar o `didi_agent_py/HIST.md` com o documento, versão e data atual (`YYYY-MM-DD`).
