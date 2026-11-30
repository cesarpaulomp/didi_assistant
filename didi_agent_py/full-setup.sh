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
    libglib2.0-dev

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

# Executa o setup do ambiente Python
echo "Executando setup do ambiente Python..."
bash ./setup.sh

echo "========================================================"
echo "=== [Didi Agent] Full Setup concluído com sucesso!   ==="
echo "========================================================"
echo "NOTA: Caso seja a primeira vez configurando os grupos de usuário,"
echo "faça logout e login novamente (ou execute 'newgrp audio' / reinicie a placa)."