# AGENTS.md — Diretrizes de Implementação para Agentes Autônomos (didi_agent_py)

- **Projeto:** `didi_agent_py` (Assistente de Voz IoT / Raspberry Pi 3 em Python)
- **Versão:** `1.3.0`
- **Data da Versão:** 2026-12-02
- **Status:** Ativo / Obrigatório

Este documento instrui os agentes autônomos (compatível com OpenCode / Coding Agents / Antigravity) sobre o fluxo rigoroso de trabalho e ciclo de vida de desenvolvimento no projeto **`didi_agent_py`**.

---

## 1. Estrutura e Localização dos Casos de Uso (`docs/`)

As especificações de funcionalidades em `didi_agent_py/docs/` são organizadas em pastas por tema/feature (`docs/<feature>/`):
- **`docs/<feature>/info.md`:** Guarda informações compartilhadas relevantes para todos os casos de uso daquela feature (visão geral, contexto de hardware, schemas SQLite, contratos BLE/GATT, payloads e integração com o sistema operacional).
- **`docs/<feature>/uc-00X.md`:** Guarda as regras de negócio específicas de cada caso de uso individual (ex: `uc-001.md`, `uc-002.md`, `uc-003.md`), incluindo ator principal, pré-condições, fluxo principal e fluxos alternativos/exceções.

> **Como encontrar e ler um caso de uso:**
> 1. Liste ou navegue pelas pastas de feature dentro de `didi_agent_py/docs/` (ex: `docs/setup/`, `docs/settings/`).
> 2. Leia sempre o arquivo `docs/<feature>/info.md` para obter o contexto compartilhado, contratos e payloads.
> 3. Leia o(s) arquivo(s) `docs/<feature>/uc-00X.md` correspondente(s) ao(s) caso(s) de uso solicitado(s) para obter as regras de negócio e a **versão individual** do caso de uso.

*(Documentos mestres na raiz: `didi_agent_py/docs/PRD.md` e `didi_agent_py/docs/TECH.md`.)*

---

## 2. Regras Operacionais de Implementação

### Regra 1: Escopo e Execução de Casos de Uso
- O agente pode implementar **um ou múltiplos casos de uso** (ex: `uc-001`, `uc-002`) em um mesmo ciclo de tarefa, conforme solicitado pelo usuário ou quando casos de uso correlacionados fizerem parte da mesma funcionalidade.
- O escopo deve permanecer rigorosamente delimitado às especificações técnicas referenciadas em `didi_agent_py/docs/<feature>/`.
- É proibido implementar escopos arbitrários não documentados ou não solicitados.

### Regra 2: Verificação de Histórico (Nova Implementação vs. Update)
Antes de iniciar qualquer código:
1. O agente deve consultar o arquivo de histórico de implementações (`didi_agent_py/HIST.md`).
2. O agente deve ler o `info.md` e o(s) arquivo(s) `uc-00X.md` dos casos de uso alvo em `didi_agent_py/docs/<feature>/` e verificar a versão atual no cabeçalho de cada `uc-00X.md` (ex: `1.0.0`, `1.0.5`).
3. Para cada caso de uso solicitado, comparar a versão atual do `uc-00X.md` com os registros do `didi_agent_py/HIST.md`:
   - **Caso não exista registro prévio do caso de uso no `HIST.md`:** Trata-se de uma **Nova Implementação**.
   - **Caso já exista registro no `HIST.md`:** Comparar a versão registrada com a versão do `uc-00X.md`. Se a versão do documento for superior (ex: `uc-001.md` está em `1.0.5` e o `HIST.md` possui `1.0.0`), trata-se de um **Update/Refatoração**.

### Regra 3: Idempotência e Bloqueio por Versão Inalterada
- Se todos os casos de uso solicitados de um documento já constarem no `didi_agent_py/HIST.md` com a **mesma versão** atual do arquivo, **nenhuma implementação adicional deve ser feita**.
- O agente deve apenas reportar ao usuário que a versão atual já se encontra implementada e sincronizada.
- Caso apenas parte dos casos de uso solicitados esteja desatualizada ou pendente de implementação, o agente deve implementar os casos de uso pendentes/atualizados e manter os demais.

### Regra 4: Gestão Obrigatória de Ambiente Virtual (`.venv`) e Dependências (`requirements.txt`)
- **Ambiente Virtual Obrigatório:** Todo comando de instalação ou execução de testes deve utilizar estritamente o ambiente virtual da raiz do projeto localizado em `didi_agent_py/.venv/`.
  - Windows: `didi_agent_py\.venv\Scripts\python.exe` / `pytest.exe`
  - Linux/Raspberry Pi: `didi_agent_py/.venv/bin/python` / `pytest`
- **Registro Obrigatório de Dependências:** Se os casos de uso exigirem a introdução de uma nova biblioteca ou pacote externo:
  1. O agente **NUNCA deve apenas importar o pacote** no código.
  2. O agente **DEVE obrigatoriamente adicionar o pacote com sua versão** no arquivo `didi_agent_py/requirements.txt` (e/ou `pyproject.toml`).
  3. O agente deve instalar a biblioteca no `.venv` utilizando o executável do ambiente virtual (`.venv/bin/pip install -r requirements.txt`).

### Regra 5: Atualização Obrigatória do `HIST.md`
Após concluir a implementação dos casos de uso e a validação completa de testes (conforme `didi_agent_py/docs/TECH.md`), o agente deve obrigatoriamente registrar ou atualizar cada caso de uso implementado no arquivo `didi_agent_py/HIST.md` contendo a tabela de rastreabilidade:

| Documento / Caso de Uso | Versão Implementada | Data | Tipo | Observações |
| :--- | :--- | :--- | :--- | :--- |
| `docs/settings/uc-001.md` | `1.0.5` | `YYYY-MM-DD` | Update/Refatoração | Leitura particionada BLE |
| `docs/settings/uc-002.md` | `1.0.7` | `YYYY-MM-DD` | Update/Refatoração | Escrita atômica unificada |

---

## 3. Checklist Obrigatório de Execução do Agente

1. [ ] Ler a solicitação do usuário e localizar a pasta da feature e os arquivos `info.md` e `uc-00X.md` em `didi_agent_py/docs/<feature>/`.
2. [ ] Consultar `didi_agent_py/HIST.md` para checar versão anterior e status de cada caso de uso.
3. [ ] Ler `didi_agent_py/docs/TECH.md` para relembrar as regras de engenharia (100% de cobertura com pytest, type hints, limites ATT de 511/509 bytes, restrição de 1 GB de RAM).
4. [ ] Se todas as versões já estiverem no `didi_agent_py/HIST.md`, finalizar informando que já está implementado.
5. [ ] **Verificar dependências:** Caso necessite de novas bibliotecas, adicioná-las ao `requirements.txt` e instalá-las no `.venv`.
6. [ ] Implementar o código dos casos de uso em `didi_agent_py/src/`.
7. [ ] Implementar suíte de testes unitários em `didi_agent_py/tests/unit/` cobrindo 100% das linhas e regras de negócio de todos os casos de uso implementados.
8. [ ] Executar os testes usando o pytest do `.venv` (`.venv/bin/pytest --cov=src`).
9. [ ] Registrar/atualizar o `didi_agent_py/HIST.md` para cada caso de uso implementado com documento, versão e data atual (`YYYY-MM-DD`).
