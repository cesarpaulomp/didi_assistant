# Especificação Técnica: Feature de Configurações (BLE & SQLite)

- **ID do Documento:** `0001-settings`
- **Versão:** `1.0.0`
- **Data da Versão:** 2026-11-28
- **Status:** Aprovado / Especificação de Implementação
- **Ambiente/Linguagem:** Python 3.11+
- **Componentes Relacionados:** `src/bluetooth/`, `src/database/`, `src/audio/`, `src/settings/`, `src/network/`

---

## 1. Visão Geral e Contexto

O **Didi** é um assistente de voz inteligente executado em um Raspberry Pi 3 desenvolvido em **Python**. O dispositivo opera no modo *headless*, ou seja, **não possui interface gráfica (desktop) nem interface web**. Toda interação com o usuário ocorre por dois canais estritos:
1. **Canal de Operação:** Comandos de voz iniciados pela *wake word* **"Didi"**.
2. **Canal de Configuração:** Conexão Bluetooth Low Energy (BLE) com um aplicativo móvel dedicado para configuração inicial e ajustes do sistema.

Para suportar ambientes onde o usuário possua múltiplos dispositivos Didi (ex: um na sala e outro no quarto), o sistema permite a personalização do **Nome do Dispositivo Bluetooth / Rede BLE** (*Device Name* / *Advertising Name*). Por padrão, o dispositivo adota o nome `Didi Assistant` (ou `Didi-<MAC_FINAL>`), mas pode ser renomeado pelo usuário a qualquer momento pelo aplicativo.

As configurações aplicadas devem ser persistidas localmente em um banco de dados **SQLite** para garantir que persistam após reinicializações.

---

## 2. Casos de Uso

### UC01: Consulta de Configurações e Dispositivos Disponíveis (GET / Leitura BLE)
- **Ator Principal:** Usuário (via App Mobile).
- **Pré-condições:** 
  - Dispositivo Didi ligado e com serviço BLE ativo e anunciando (*advertising*).
  - App Mobile conectado ao GATT Server do Didi.
- **Fluxo Principal:**
  1. O app mobile solicita a leitura da característica GATT de configurações.
  2. O Didi consulta o banco SQLite para obter as configurações salvas atualmente (incluindo o nome configurado do Bluetooth/dispositivo).
  3. O Didi detecta dinamicamente no sistema operacional (via utilitários ALSA `arecord -l`, `aplay -l` ou biblioteca de áudio Python `sounddevice.query_devices()`):
     - Dispositivos de entrada de áudio (microfones) disponíveis.
     - Dispositivos de saída de áudio (P2/HDMI/USB) disponíveis.
  4. O Didi consulta a lista de idiomas suportados e as vozes TTS correspondentes.
  5. O Didi nunca expõe dados sensíveis (senhas ou chaves de API): retorna apenas booleanos indicando se a senha do Wi-Fi (`hasPassword`) e a chave do Gemini (`isConfigured`) já estão cadastradas.
  6. O Didi retorna o payload JSON consolidado com os valores atuais (incluindo `deviceName`) e as opções disponíveis.
  7. O app mobile exibe a tela de configurações preenchida para o usuário.

### UC02: Aplicação e Persistência de Configurações (POST / Escrita BLE)
- **Ator Principal:** Usuário (via App Mobile).
- **Pré-condições:** 
  - App Mobile conectado ao Didi via BLE.
  - O app mobile escaneou as redes Wi-Fi disponíveis no ambiente local do smartphone.
- **Fluxo Principal:**
  1. O usuário preenche as configurações no aplicativo:
     - Nome personalizado do dispositivo / Bluetooth (ex: `"Didi Sala"`, `"Didi Quarto"`).
     - SSID e senha da rede Wi-Fi selecionada.
     - Chave de API do Google Gemini.
     - Seleção de idioma (ex: `pt-BR`, `en-US`).
     - Seleção de voz do TTS.
     - Seleção do microfone (dispositivo de captura).
     - Seleção da saída de áudio (dispositivo de reprodução).
  2. O app mobile envia todas as seleções de uma só vez (payload atômico) para a característica GATT de escrita.
  3. O Didi valida o formato e a integridade de cada campo recebido (`ValidationError`):
     - **`deviceName`:** String não-vazia (1 a 26 caracteres após `.strip()`), aceitando apenas caracteres alfanuméricos, espaços, hífens e underscores (`^[A-Za-z0-9 _-]+$`).
     - **`language`:** Valida se o código pertence à lista de idiomas suportados (`is_supported_language`).
     - **`tts.selectedVoice`:** Valida se a voz pertence à lista suportada (`is_supported_voice`).
     - **`audioInput.selectedDevice`:** Valida se o dispositivo informado existe na lista de microfones detectados pelo ALSA/sistema.
     - **`audioOutput.selectedDevice`:** Valida se o dispositivo informado existe na lista de saídas detectadas pelo ALSA/sistema.
     - **`wifi.ssid`:** String não-vazia.
     - **`wifi.password` e `gemini.apiKey`:** Strings válidas (quando fornecidas).
  4. O Didi persiste as configurações no banco SQLite (tabela `settings`) através de transação atômica (`repository.set_many`), preservando credenciais já cadastradas caso campos opcionais venham vazios ou omitidos.
  5. O Didi aplica as configurações a nível de sistema operacional e de runtime:
     - Atualiza o nome de anúncio BLE (*Advertising Name* / *Local Name*) no BlueZ/runtime para novos anúncios e conexões (reiniciando anúncio via `bluez-peripheral` ou D-Bus).
     - Configura e conecta à rede Wi-Fi via utilitários do sistema (`nmcli dev wifi connect <SSID> password <PASSWORD>` assíncrono). Caso a senha não tenha sido enviada no payload, recupera a senha persistida no SQLite.
     - Atualiza os dispositivos padrão de áudio no ALSA/runtime.
     - Atualiza as credenciais do cliente Gemini e a voz do motor TTS.
  6. O Didi emite notificação BLE com o payload JSON estruturado de status:
     - Sucesso: `{"status":"success"}`
     - Erro de validação ou de sistema: `{"status":"error","message":"<descrição do erro>"}`
  7. O app mobile exibe confirmação ao usuário.
- **Fluxos Alternativos / Exceções:**
  - **Payload Inválido ou Parâmetros Incompatíveis:** O Didi aborta a gravação, notifica `{"status":"error","message":"..."}` e retorna status de erro no handshake GATT.

---

## 3. Modelo de Persistência (SQLite em Python)

O armazenamento persistente utiliza SQLite (`sqlite3` da biblioteca padrão do Python ou `aiosqlite`), gerenciado no módulo `src/database/`.

### Schema Sugerido

```sql
CREATE TABLE IF NOT EXISTS settings (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### Chaves de Configuração Padrão
| Chave | Descrição | Exemplo de Valor |
| :--- | :--- | :--- |
| `device_name` | Nome amigável e de anúncio Bluetooth do dispositivo | `"Didi Sala"` (Default: `"Didi Assistant"`) |
| `wifi_ssid` | Nome da rede Wi-Fi conectada | `"MinhaCasa_5G"` |
| `wifi_password` | Senha da rede Wi-Fi | `"senha_secreta_123"` |
| `gemini_api_key` | Chave de acesso à API Google Gemini | `"AIzaSy..."` |
| `tts_voice` | Identificador da voz para síntese TTS | `"pt-BR-Wavenet-A"` ou `"pt_BR-faber-medium"` |
| `language` | Código do idioma de operação (IETF BCP 47) | `"pt-BR"` ou `"en-US"` |
| `audio_input_device` | Identificador de hardware do microfone (ALSA) | `"hw:1,0"` ou `"plughw:CARD=Device,DEV=0"` |
| `audio_output_device`| Identificador de hardware da saída de áudio | `"hw:0,0"` (P2) ou `"hw:2,0"` (USB) |

---

## 4. Protocolo e Especificação BLE (GATT)

A comunicação Bluetooth Low Energy deve ser implementada em `src/bluetooth/` utilizando biblioteca compatível com Linux/BlueZ em Python (ex: `bluez-peripheral`, `dbus-fast` ou `bleak`).

### Serviço e Características GATT
- **Service UUID:** `0000D1D1-0000-1000-8000-00805F9B34FB` (UUID Customizado do Didi)
- **Settings Characteristic UUID:** `0000D1D2-0000-1000-8000-00805F9B34FB`
  - **Propriedades:** `READ`, `WRITE`, `NOTIFY`

> **Nota sobre o Nome de Anúncio (*Advertising Name*):** Ao iniciar o GATT Server ou após atualização do valor `device_name`, o anúncio BLE deve utilizar o valor configurado (limitado pelo MTU/payload do pacote de advertising, recomendando-se até 20-26 caracteres legíveis).

> **Nota para grandes payloads:** Como payloads JSON completos podem ultrapassar o MTU padrão do BLE (normalmente entre 23 e 512 bytes), a camada BLE deve suportar fragmentação de pacotes ou negociação de MTU estendido (*Exchange MTU*).

---

## 5. Payloads de Comunicação

### 5.1. Método de Leitura (GET)

Ao ler a característica, o Didi retorna o estado atual e as opções disponíveis.

#### Regras de Proteção de Credenciais:
- **`wifi.hasPassword`**: O Didi **nunca retorna a senha do Wi-Fi**. Retorna apenas um booleano: `true` se já houver uma senha cadastrada no banco de dados, ou `false` se não houver. O SSID é retornado normalmente caso exista.
- **`gemini.isConfigured`**: Da mesma forma, a chave de API do Gemini **nunca é retornada** (nem completa, nem mascarada com asteriscos). Retorna apenas o booleano: `true` se uma chave já estiver salva e ativa, ou `false` caso contrário.

#### Exemplo de Resposta JSON:
```json
{
  "deviceName": "Didi Sala",
  "wifi": {
    "ssid": "MinhaCasa_5G",
    "hasPassword": true
  },
  "gemini": {
    "isConfigured": true
  },
  "language": {
    "selected": "pt-BR",
    "available": [
      { "code": "pt-BR", "name": "Português (Brasil)" },
      { "code": "en-US", "name": "English (US)" },
      { "code": "es-ES", "name": "Español" }
    ]
  },
  "tts": {
    "selectedVoice": "pt-BR-Wavenet-A",
    "availableVoices": [
      { "id": "pt-BR-Wavenet-A", "name": "Voz Feminina Padrão" },
      { "id": "pt-BR-Wavenet-B", "name": "Voz Masculina Padrão" },
      { "id": "pt-BR-Neural2-A", "name": "Neural Natural Feminina" }
    ]
  },
  "audioInput": {
    "selectedDevice": "hw:1,0",
    "availableDevices": [
      { "id": "hw:1,0", "name": "USB PnP Sound Device (Microphone)" }
    ]
  },
  "audioOutput": {
    "selectedDevice": "hw:0,0",
    "availableDevices": [
      { "id": "hw:0,0", "name": "Headphones (Saída P2 3.5mm)" },
      { "id": "hw:0,1", "name": "HDMI Audio" },
      { "id": "hw:1,0", "name": "USB Audio Output" }
    ]
  }
}
```

---

### 5.2. Método de Escrita (POST)

O aplicativo móvel envia todas as seleções de uma vez em um único objeto JSON.

#### Responsabilidade do Wi-Fi:
O aplicativo mobile é o responsável por escanear as redes Wi-Fi disponíveis ao redor e permitir que o usuário selecione o SSID e digite a senha. O Didi apenas recebe esses dados no payload.

#### Exemplo de Envio JSON:
```json
{
  "deviceName": "Didi Sala",
  "wifi": {
    "ssid": "MinhaCasa_5G",
    "password": "senhaRealDoWifi123"
  },
  "gemini": {
    "apiKey": "AIzaSyD-NOVA_CHAVE_AQUI"
  },
  "language": "pt-BR",
  "tts": {
    "selectedVoice": "pt-BR-Wavenet-A"
  },
  "audioInput": {
    "selectedDevice": "hw:1,0"
  },
  "audioOutput": {
    "selectedDevice": "hw:0,0"
  }
}
```

> **Atenção:** Caso o app mobile envie campos opcionais ou vazios (`wifi.password: ""` ou omitido, `gemini.apiKey: ""` ou omitido, `deviceName: ""` ou omitido), o sistema **mantém e preserva** os valores já existentes no banco de dados, evitando a perda de configurações já existentes.

---

## 6. Integração com o Sistema Operacional (Raspberry Pi OS)

Para manter o baixo consumo de memória (1 GB RAM):
- **Nome Bluetooth / Advertising:** Quando `device_name` for atualizado, o módulo `src/bluetooth/` atualiza o nome local no adapter BlueZ via D-Bus ou reiniciando o anúncio BLE com o novo nome.
- **Detecção de Áudio:** Executar parsing da saída dos utilitários nativos do ALSA (`arecord -l` para microfones e `aplay -l` para saídas) via `subprocess.run` ou `asyncio.create_subprocess_exec`, convertendo para a estrutura de dados Python / JSON.
- **Configuração de Rede:** Aplicar credenciais de Wi-Fi via utilitário de terminal (`nmcli dev wifi connect <SSID> password <PASSWORD>` ou atualizando o `wpa_supplicant.conf` via `wpa_cli`), validando o sucesso da conexão antes de confirmar ao usuário.
