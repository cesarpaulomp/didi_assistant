# Informações Gerais: Scripts de Setup e Inicialização do Ambiente

- **ID do Documento:** `setup/info`
- **Versão:** `1.0.1`
- **Data da Versão:** 2026-12-05
- **Status:** Aprovado / Especificação de Implementação
- **Ambiente/Linguagem:** Python 3.11+ / Bash (Linux Debian/Raspberry Pi OS Bookworm)
- **Componentes Relacionados:** `didi_agent_py/full-setup.sh`, `didi_agent_py/setup.sh`, `didi_agent_py/requirements.txt`

---

## 1. Visão Geral e Contexto

O **Didi Agent (Python)** opera em modo *headless* em um **Raspberry Pi 3** (1 GB de memória RAM) rodando Raspberry Pi OS (Debian Bookworm). Devido às restrições de hardware e à necessidade de reprodutibilidade em novos dispositivos ou em ambientes de desenvolvimento local, o processo de inicialização e instalação do projeto deve ser padronizado através de scripts Bash determinísticos e idempotentes.

Esta especificação define os requisitos, o comportamento e a implementação de dois scripts de automação que devem residir na raiz do projeto `didi_agent_py/`:
1. **`full-setup.sh`**: Responsável pela preparação completa da máquina (bare-metal/Raspberry Pi), instalando os pacotes necessários do sistema operacional via `apt-get`, configurando permissões de usuário (áudio, Bluetooth, rede), inicializando o ambiente virtual Python (`.venv`) e instalando todas as dependências do `requirements.txt`.
2. **`setup.sh`**: Responsável exclusivamente pela criação/atualização do ambiente virtual isolado Python (`.venv`) e pela instalação dos pacotes Python declarados em `requirements.txt`. Ideal para atualizações rotineiras de código ou ambientes onde os pacotes de sistema Linux já se encontram provisionados.

---

## 2. Índice de Casos de Uso

- [`uc-001.md`](./uc-001.md): Setup Rápido de Dependências Python (`setup.sh`)
- [`uc-002.md`](./uc-002.md): Setup Completo de Sistema e Hardware (`full-setup.sh`)

---

## 3. Especificação dos Arquivos e Implementação

### 3.1. Arquivo `setup.sh`

Localização: `didi_agent_py/setup.sh`  
Permissão: Executável (`chmod +x setup.sh`)

```bash
#!/usr/bin/env bash
set -e

# Garante a execução a partir do diretório onde o script reside
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=== [Didi Agent] Iniciando Setup do Ambiente Python ==="

# Verifica presença do Python 3
if ! command -v python3 &> /dev/null; then
    echo "ERRO: python3 não foi encontrado no sistema. Instale o Python 3.11+ antes de prosseguir."
    exit 1
fi

# Cria o ambiente virtual caso não exista
if [ ! -d ".venv" ]; then
    echo "Criando ambiente virtual isolado em .venv/..."
    python3 -m venv .venv
else
    echo "Ambiente virtual .venv já existente. Reutilizando..."
fi

# Ativa o ambiente virtual
echo "Ativando ambiente virtual..."
source .venv/bin/activate

# Atualiza ferramentas fundamentais do pip
echo "Atualizando pip, setuptools e wheel..."
pip install --upgrade pip setuptools wheel

# Instala as dependências declaradas
if [ -f "requirements.txt" ]; then
    echo "Instalando dependências de requirements.txt..."
    pip install -r requirements.txt
else
    echo "AVISO: requirements.txt não encontrado na raiz do projeto."
fi

echo "=== [Didi Agent] Setup Python concluído com sucesso! ==="
echo "Para ativar o ambiente manualmente: source .venv/bin/activate"
```

---

### 3.2. Arquivo `full-setup.sh`

Localização: `didi_agent_py/full-setup.sh`  
Permissão: Executável (`chmod +x full-setup.sh`)

```bash
#!/usr/bin/env bash
set -e

# Garante a execução a partir do diretório onde o script reside
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "========================================================"
echo "=== [Didi Agent] Setup Completo do Sistema (Debian/Pi) ==="
echo "========================================================"

# Identifica se é necessário usar sudo
SUDO=""
if [ "$EUID" -ne 0 ]; then
    if command -v sudo &> /dev/null; then
        SUDO="sudo"
    else
        echo "ERRO: Este script requer privilégios de superusuário (root ou sudo)."
        exit 1
    fi
fi

# Atualiza lista de pacotes
echo "Atualizando repositórios apt..."
$SUDO apt-get update

# Instala pacotes essenciais do sistema operacional
echo "Instalando pacotes de sistema (Python, ALSA, BlueZ, NetworkManager)..."
$SUDO env DEBIAN_FRONTEND=noninteractive apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    python3-dev \
    build-essential \
    git \
    libasound2-dev \
    alsa-utils \
    mpg123 \
    bluez \
    bluez-tools \
    network-manager \
    libdbus-1-dev \
    libglib2.0-dev \
    curl \
    unzip

# Adiciona o usuário atual aos grupos de hardware necessários
CURRENT_USER="${SUDO_USER:-$USER}"
if [ -n "$CURRENT_USER" ] && [ "$CURRENT_USER" != "root" ]; then
    echo "Configurando permissões do usuário '$CURRENT_USER' para audio, bluetooth e netdev..."
    $SUDO usermod -aG audio,bluetooth,netdev "$CURRENT_USER"
fi

# Garante que o serviço de Bluetooth está habilitado e rodando
if command -v systemctl &> /dev/null; then
    echo "Habilitando serviço bluetooth..."
    $SUDO systemctl enable --now bluetooth || true
fi

# Executa o setup do ambiente Python (instala requirements.txt, incluindo openwakeword, webrtcvad-wheels, vosk, edge-tts e Babel)
echo "Executando setup do ambiente Python..."
bash ./setup.sh

# Download idempotente dos modelos Vosk (pt-br, en-us, es-es)
download_vosk_model() {
    local lang_dir="$1"
    local model_name="$2"
    local model_url="$3"
    local target_base="src/assets/models/vosk/${lang_dir}"
    local target_dir="${target_base}/${model_name}"

    if [ -d "$target_dir" ]; then
        echo "Modelo Vosk '${model_name}' já presente em ${target_dir}. Pulando..."
        return 0
    fi

    mkdir -p "$target_base"
    local tmp_zip="/tmp/${model_name}.zip"
    echo "Baixando modelo Vosk '${model_name}' para ${target_base}..."
    curl -fsSL "$model_url" -o "$tmp_zip"
    unzip -q -o "$tmp_zip" -d "$target_base"
    rm -f "$tmp_zip"
}

download_vosk_model "pt-br" "vosk-model-small-pt-0.3" "https://alphacephei.com/vosk/models/vosk-model-small-pt-0.3.zip"
download_vosk_model "en-us" "vosk-model-small-en-us-0.15" "https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip"
download_vosk_model "es-es" "vosk-model-small-es-0.42" "https://alphacephei.com/vosk/models/vosk-model-small-es-0.42.zip"

echo "========================================================"
echo "=== [Didi Agent] Full Setup concluído com sucesso!   ==="
echo "========================================================"
echo "NOTA: Caso seja a primeira vez configurando os grupos de usuário,"
echo "faça logout e login novamente (ou execute 'newgrp audio' / reinicie a placa)."
```

---

## 4. Integração com o Ciclo de Vida do Projeto

1. **Rastreabilidade:** A criação desses scripts automatiza as instruções manuais descritas no `README.md` de instalação.
2. **Ambiente Virtual Padronizado:** Ambos os scripts reforçam a conformidade com a Regra 4 de `AGENTS.md` e a Seção 1 de `TECH.md`, garantindo que todas as dependências fiquem estritamente encapsuladas em `.venv/`.
3. **Idempotência:** Ambos os scripts podem ser executados múltiplas vezes sem quebrar o ambiente existente nem duplicar arquivos.
