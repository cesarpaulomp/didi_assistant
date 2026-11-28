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
# shellcheck source=/dev/null
source .venv/bin/activate

# Atualiza ferramentas fundamentais do pip
echo "Atualizando pip, setuptools e wheel..."
pip install --upgrade pip setuptools wheel

# Instala as dependências declaradas
if [ -f "requirements.txt" ]; then
    echo "Instalando dependências de requirements.txt (incluindo pré-releases)..."
    pip install --pre -r requirements.txt
else
    echo "AVISO: requirements.txt não encontrado na raiz do projeto."
fi

echo "=== [Didi Agent] Setup Python concluído com sucesso! ==="
echo "Para ativar o ambiente manualmente: source .venv/bin/activate"