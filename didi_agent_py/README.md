# Didi Agent (Python) — Assistente de Voz DIY (IoT)

Agente de voz inteligente, autônomo e extensível construído em **Python 3.11+**, projetado para rodar em modo *headless* em um **Raspberry Pi 3** (1 GB RAM).

Possui configuração via **Bluetooth Low Energy (BLE)** integrado ao aplicativo móvel (`didi_app`), operação contínua por voz (*wake word* "Didi"), processamento de linguagem natural com **Google Gemini** e arquitetura de plugins baseada no **Model Context Protocol (MCP)**.

---

## 📋 Pré-requisitos de Hardware

1. **Raspberry Pi 3 Model B / B+** (ou superior) com cartão MicroSD (mínimo 16 GB Classe 10).
2. **Microfone USB** (ou placa de som USB compatível com ALSA).
3. **Alto-falante / Caixa de som** conectada via conector P2 (3.5mm) ou USB.
4. **Fonte de alimentação de qualidade** (5V / 2.5A a 3A estável para evitar *under-voltage*).

---

## 🚀 Guia de Instalação Passo a Passo no Raspberry Pi

### Passo 1: Preparação do Sistema Operacional (Cartão SD)

1. Baixe e instale o [Raspberry Pi Imager](https://www.raspberrypi.com/software/).
2. Insira o cartão MicroSD no computador e abra o Raspberry Pi Imager.
3. Escolha o dispositivo: **Raspberry Pi 3**.
4. Escolha o Sistema Operacional: **Raspberry Pi OS Lite (64-bit ou 32-bit, Debian Bookworm)**.
   > **Importante:** Escolha a versão **Lite** (sem interface desktop) para economizar os preciosos 1 GB de memória RAM.
5. Nas configurações avançadas (ícone de engrenagem ou `Ctrl + Shift + X`):
   - Defina o nome do host (ex: `didi-pi`).
   - Crie o usuário padrão (ex: usuário `pi` e defina uma senha forte).
   - Habilite o serviço **SSH** (com autenticação por senha ou chave pública).
   - Opcional: pré-configure o Wi-Fi inicial ou conecte via cabo Ethernet para o primeiro acesso.
6. Grave a imagem no cartão SD e, ao concluir, insira o cartão na Raspberry Pi e ligue-a.

---

### Passo 2: Primeiro Acesso via SSH e Atualização do Sistema

No terminal do seu computador (Linux, macOS ou PowerShell no Windows):

```bash
# Conecte-se via SSH (substitua pelo IP ou hostname configurado)
ssh pi@didi-pi.local
```

Atualize os repositórios e pacotes do sistema:

```bash
sudo apt update && sudo apt upgrade -y
```

---

### Passo 3: Instalação das Dependências de Sistema (Linux / ALSA / BlueZ)

Instale os pacotes de áudio, Bluetooth, NetworkManager e utilitários de compilação necessários:

```bash
sudo apt install -y \
  python3 \
  python3-pip \
  python3-venv \
  python3-dev \
  build-essential \
  git \
  libasound2-dev \
  alsa-utils \
  bluez \
  bluez-tools \
  network-manager \
  libdbus-1-dev \
  libglib2.0-dev
```

---

### Passo 4: Permissões de Usuário (Áudio, Bluetooth e Rede)

Adicione o usuário `pi` aos grupos necessários para permitir controle de áudio e Bluetooth sem precisar rodar a aplicação como `root`:

```bash
sudo usermod -aG audio,bluetooth,netdev pi
```

*(Opcional / Recomendado)*: Para permitir que o BlueZ forneça capacidades completas de GATT Server sem privilégios elevados, verifique se o serviço Bluetooth está ativo:

```bash
sudo systemctl enable --now bluetooth
```

---

### Passo 5: Clonar o Repositório e Configurar o Ambiente Virtual Python

```bash
# Navegue até a pasta de projetos
cd ~
git clone https://github.com/seu-usuario/didi_assistant.git
cd didi_assistant/didi_agent_py

# Criar ambiente virtual isolado usando Python 3.11 nativo
python3 -m venv .venv

# Ativar o ambiente virtual
source .venv/bin/activate

# Atualizar pip e ferramentas de empacotamento
pip install --upgrade pip setuptools wheel
```

---

### Passo 6: Instalar as Dependências do Projeto

Instale os pacotes Python do projeto:

```bash
pip install -r requirements.txt
```

*(Ou via Poetry / pip install editable caso utilize `pyproject.toml`)*:
```bash
pip install -e .
```

Principais bibliotecas instaladas:
* **`google-genai`**: SDK oficial para IA do Gemini.
* **`sounddevice` / `pyaudio`**: Captura e reprodução de áudio.
* **`bluez-peripheral` / `bleak` / `dbus-fast`**: Servidor GATT BLE.
* **`mcp`**: SDK oficial do Model Context Protocol para plugins.
* **`pytest` / `pytest-cov`**: Suíte de testes unitários.

---

### Passo 7: Testar Dispositivos de Áudio (Microfone e Alto-falante)

Verifique se a placa detectou o microfone e alto-falante:

```bash
# Listar microfones detectados
arecord -l

# Listar saídas de som detectadas
aplay -l

# Testar gravação rápida de 3 segundos
arecord -D plughw:1,0 -f cd -d 3 teste.wav

# Testar reprodução no fone/caixa P2 ou USB
aplay -D plughw:0,0 teste.wav
```

---

### Passo 8: Execução Manual para Teste

Execute o agente manualmente para verificar a inicialização:

```bash
# Com o ambiente virtual ativado (.venv):
python src/main.py
```

O agente iniciará o banco de dados SQLite local (`didi.db`) e ativará o serviço de *advertising* BLE com o nome padrão `Didi Assistant`.

---

### Passo 9: Configuração como Serviço de Sistema (Systemd — Inicialização Automática)

Para que o **Didi Agent** inicie automaticamente sempre que a Raspberry Pi for ligada na tomada e reinicie em caso de falha:

1. Crie o arquivo de serviço do Systemd:

```bash
sudo nano /etc/systemd/system/didi.service
```

2. Cole o conteúdo abaixo (ajuste o caminho se o usuário ou diretório forem diferentes):

```ini
[Unit]
Description=Didi Voice Assistant Agent (Python)
After=network.target sound.target bluetooth.target
Wants=bluetooth.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/didi_assistant/didi_agent_py
ExecStart=/home/pi/didi_assistant/didi_agent_py/.venv/bin/python src/main.py
Restart=always
RestartSec=5
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
```

3. Recarregue os daemons do Systemd, ative e inicie o serviço:

```bash
# Recarrega arquivos de serviço
sudo systemctl daemon-reload

# Habilita inicialização automática no boot
sudo systemctl enable didi.service

# Inicia o serviço imediatamente
sudo systemctl start didi.service
```

4. Verifique o status e os logs em tempo real:

```bash
# Checar status atual
sudo systemctl status didi.service

# Acompanhar logs ao vivo
journalctl -u didi.service -f
```

---

## 🧪 Executando os Testes Unitários

Conforme exigido pelas diretrizes técnicas (`TECH.md`), todas as alterações devem possuir 100% de cobertura de código:

```bash
source .venv/bin/activate
pytest --cov=src --cov-report=term-missing --cov-fail-under=100
```

---

## 📚 Documentação Técnica Adicional

- [PRD.md](file:///c:/Projects/unip/didi_assistant/didi_agent_py/docs/PRD.md): Visão geral do produto e arquitetura.
- [TECH.md](file:///c:/Projects/unip/didi_assistant/didi_agent_py/docs/TECH.md): Regras de desenvolvimento e padrões de engenharia.
- [settings/info.md](file:///c:/Projects/unip/didi_assistant/didi_agent_py/docs/settings/info.md): Especificação completa do protocolo BLE, persistência SQLite e índice de casos de uso de configurações.
- [AGENTS.md](file:///c:/Projects/unip/didi_assistant/didi_agent_py/AGENTS.md): Regras operacionais para agentes autônomos de IA.
