# Especificação Técnica: Feature de Configurações (BLE & SQLite)

- **ID do Documento:** `0001-settings`
- **Versão:** `1.0.8`
- **Data da Versão:** 2026-12-02
- **Status:** Aprovado / Especificação de Implementação
- **Ambiente/Linguagem:** Python 3.11+
- **Componentes Relacionados:** `src/bluetooth/`, `src/database/`, `src/audio/`, `src/settings/`, `src/network/`, `src/assets/`

---

## 1. Visão Geral e Contexto

O **Didi** é um assistente de voz inteligente executado em um Raspberry Pi 3 desenvolvido em **Python**. O dispositivo opera no modo *headless*, ou seja, **não possui interface gráfica (desktop) nem interface web**. Toda interação com o usuário ocorre por dois canais estritos:
1. **Canal de Operação:** Comandos de voz iniciados pela *wake word* **"Didi"**.
2. **Canal de Configuração:** Conexão Bluetooth Low Energy (BLE) com um aplicativo móvel dedicado para configuração inicial e ajustes do sistema.

Para suportar ambientes onde o usuário possua múltiplos dispositivos Didi (ex: um na sala e outro no quarto), o sistema permite a personalização do **Nome do Dispositivo Bluetooth / Rede BLE** (*Device Name* / *Advertising Name*). Por padrão, o dispositivo adota o nome `Didi Assistant` (ou `Didi-<MAC_FINAL>`), mas pode ser renomeado pelo usuário a qualquer momento pelo aplicativo.

As configurações aplicadas devem ser persistidas localmente em um banco de dados **SQLite** para garantir que persistam após reinicializações.

### Particionamento de Características BLE e Limites Rigorosos do Protocolo ATT:
Conforme especificação Bluetooth Core v4.2/5.0+:
- O tamanho máximo de valor de atributo (`Attribute Value`) no protocolo ATT é de **512 bytes**.
- Em uma leitura simples (`Read Request` / `Read Response`), o valor máximo transmitido em uma única transação é **MTU − 1 bytes**. Com a negociação de MTU de 512 bytes no Android (`requestMtu(512)`), o payload máximo suportado em leitura direta sem recorrer a leitura longa (*Read Blob*) é de **511 bytes**.
- Em uma escrita sem resposta / escrita direta (`Write Request`), o limite direto é **MTU − 3 bytes** (**509 bytes**).
- Além disso, a pilha BLE do Android (`BluetoothGatt`) **não suporta requisições paralelas** (uma nova operação GATT só pode ser disparada após o callback da operação anterior ter retornado).

Para garantir compatibilidade universal, evitar fragmentação e garantir que cada pacote fique rigorosamente abaixo do teto de **511 bytes**, o serviço GATT do Didi adota uma arquitetura particionada em características dedicadas:
1. **`Settings Characteristic` (`0000D1D2-0000-1000-8000-00805F9B34FB`):**
   - **Propriedades:** `READ`, `WRITE`, `NOTIFY`.
   - **Responsabilidade:** Responsável pelos valores preenchidos/selecionados atualmente pelo usuário ou predefinidos no Raspberry Pi (identificação, versão de catálogo, estado Wi-Fi, Gemini, seleções ativas de idioma, voz e dispositivos de áudio). Também recebe o payload atômico de escrita (POST).
2. **`Hardware Devices Characteristic` (`0000D1D3-0000-1000-8000-00805F9B34FB`):**
   - **Propriedades:** `READ`.
   - **Responsabilidade:** Responsável exclusivamente por inspecionar e listar dinamicamente os componentes físicos de áudio detectados no Raspberry Pi (microfones ALSA `arecord` e saídas ALSA `aplay`).
3. **`Audio Test Characteristic` (`0000D1D4-0000-1000-8000-00805F9B34FB`):**
   - **Propriedades:** `WRITE`, `NOTIFY`.
   - **Responsabilidade:** Recebe comandos para execução de teste de saída de áudio física, acionando a reprodução do arquivo de áudio de alerta (`src/assets/fx/alert.mp3`) no dispositivo de saída atualmente selecionado ou especificado no comando. Notifica o status (`playing`, `completed`, `error`).

### Padrão P2 3.5mm como Default de Saída de Áudio:
- Caso o usuário não tenha selecionado explicitamente nenhuma saída de áudio no setup inicial (ou o banco de dados SQLite retorne vazio/nulo para `audio_output_device`), o sistema adota automaticamente como padrão a **saída física analógica P2 (Jack 3.5mm onboard do Raspberry Pi)**, tipicamente identificada como `hw:0,0` (ou o dispositivo ALSA correspondente ao fone/headphone analógico onboard).
- Na leitura de configurações (`0000D1D2`), caso não haja valor persistido em `settings`, o campo `audio.selectedOutput` deve resolver para a saída analógica P2 detectada (ou `"hw:0,0"` como fallback determinístico).

### Sincronização de Catálogos (Idiomas e Vozes):
- **Fonte de Verdade Única:** O módulo Python `src/config/supported_options.py` do `didi_agent_py` é a **fonte primária de especificação** do catálogo suportado para cada versão (`1.0`).
- O aplicativo móvel embute um espelho dessa tabela de catálogo vinculado à versão (`AgentCatalogProvider.kt`).
- Quando novas vozes ou idiomas forem homologados no agente, a versão do agente é incrementada (ex: `1.1`), atualizando correspondentemente o catálogo do app.

---

## 2. Casos de Uso

### UC01: Consulta de Configurações e Dispositivos Disponíveis (GET / Leitura BLE Sequencial)
- **Ator Principal:** Usuário (via App Mobile).
- **Pré-condições:** 
  - Dispositivo Didi ligado e com serviço BLE ativo e anunciando (*advertising*).
  - App Mobile conectado ao GATT Server do Didi com MTU negociado em 512 bytes.
- **Fluxo Principal:**
  1. O app mobile solicita a leitura da **Settings Characteristic** (`0000D1D2-...`).
  2. O Didi consulta o banco SQLite e retorna o estado atual compacto:
     - `version`: Versão do agente/protocolo com valor fixo `"1.0"`.
     - `deviceName`: Nome configurado do assistente.
     - `wifi`: Objeto com `ssid` e booleano `hasPassword`.
     - `gemini`: Booleano `isConfigured`.
     - `language`: Objeto com o idioma selecionado (`selected`).
     - `tts`: Objeto com a voz selecionada (`selectedVoice`).
     - `audio`: Objeto com identificadores selecionados (`selectedInput`, `selectedOutput`).
     *(Estimativa baseada em medição de teste com SSID e nomes longos: ~306 bytes, limite ATT: 511 bytes)*.
  3. Após o término bem-sucedido da leitura anterior, o app mobile solicita sequencialmente a leitura da **Hardware Devices Characteristic** (`0000D1D3-...`).
  4. O Didi detecta dinamicamente no sistema operacional (via utilitários ALSA `arecord -l` e `aplay -l`) os dispositivos físicos de áudio, aplicando a **regra de teto estrito em bytes UTF-8** (máximo 480 bytes):
     - Sanitiza o nome de cada dispositivo limitando a 32 caracteres.
     - Serializa o JSON com `ensure_ascii=False` para evitar escape inflacionado de caracteres acentuados.
     - Mede o tamanho em bytes codificados em UTF-8 (`len(json_bytes)`).
     - Se exceder **480 bytes**, remove itens excedentes do fim das listas (priorizando a manutenção do dispositivo atualmente ativo em `settings`) e seta `"truncated": true`.
  5. O Didi nunca expõe dados sensíveis (senhas ou chaves de API): retorna apenas booleanos indicando se a senha do Wi-Fi (`hasPassword`) e a chave do Gemini (`isConfigured`) já estão cadastradas.
  6. O app mobile correlaciona os dois payloads lidos sequencialmente, resolve as opções de idiomas e vozes localmente com base na `version: "1.0"` e renderiza a tela de configurações completa.
- **Tratamento de Versão Incompatível:**
  - O app realiza a comparação semântica numérica (`major.minor`). Se a versão do agente possuir `major > 1` (ou não for reconhecida pelo app), o app **deve alertar o usuário** sobre a incompatibilidade e **bloquear a operação de salvamento**, prevenindo corrupção de parâmetros.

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
     - Seleção de voz do TTS (ex: `pt-BR-Wavenet-A`).
     - Seleção de microfone e saída de áudio no formato unificado (`audio.selectedInput` e `audio.selectedOutput`).
  2. O app mobile envia todas as seleções de uma só vez (payload atômico em JSON de ~352 bytes, inferior ao teto de 509 bytes) para a característica GATT de escrita `0000D1D2-...`.
  3. O Didi valida o formato e a integridade de cada campo recebido (`ValidationError`):
     - **`deviceName`:** String não-vazia (1 a 26 caracteres após `.strip()`), aceitando apenas caracteres alfanuméricos, espaços, hífens e underscores (`^[A-Za-z0-9 _-]+$`).
     - **`language`:** Valida se o código pertence à lista de idiomas suportados (`is_supported_language`).
     - **`tts.selectedVoice`:** Valida se a voz pertence à lista suportada (`is_supported_voice`).
     - **`audio.selectedInput`:** Valida se o dispositivo informado existe na lista de microfones detectados pelo ALSA/sistema (`audioInputs`).
     - **`audio.selectedOutput`:** Valida se o dispositivo informado existe na lista de saídas detectadas pelo ALSA/sistema (`audioOutputs`).
     - **`wifi.ssid`:** String não-vazia.
     - **`wifi.password` e `gemini.apiKey`:** Strings válidas (quando fornecidas).
  4. O Didi persiste as configurações no banco SQLite (tabela `settings`) através de transação atômica (`repository.set_many`), preservando credenciais já cadastradas caso campos opcionais venham vazios ou omitidos.
  5. O Didi aplica as configurações a nível de sistema operacional e de runtime:
     - **Regra:** ao alterar o nome, o agent atualiza o alias do adaptador BlueZ (`set_alias`) e registra de novo somente o anuncio LE com o `LocalName` novo. O servico GATT nao e reiniciado, para nao derrubar uma conexao ativa. O nome visto por scanners LE vem do anuncio, nao do alias. Atualiza o nome de anúncio BLE (*Advertising Name* / *Local Name*) no BlueZ/runtime para novos anúncios e conexões.
     - Configura e conecta à rede Wi-Fi via utilitários do sistema (`nmcli dev wifi connect <SSID> password <PASSWORD>` assíncrono).
     - Atualiza os dispositivos padrão de áudio no ALSA/runtime.
     - Atualiza as credenciais do cliente Gemini e a voz do motor TTS.
  6. O Didi emite notificação BLE com o payload JSON estruturado de status:
     - Sucesso: `{"status":"success"}`
     - Erro de validação ou de sistema: `{"status":"error","message":"<descrição do erro>"}`
  7. O app mobile exibe confirmação ao usuário.
- **Fluxos Alternativos / Exceções:**
  - **Payload Inválido ou Parâmetros Incompatíveis:** O Didi aborta a gravação, notifica `{"status":"error","message":"..."}` e retorna status de erro no handshake GATT.

### UC03: Teste de Saída de Áudio via BLE (Reprodução de Áudio de Alerta)
- **Ator Principal:** Usuário (via App Mobile).
- **Pré-condições:**
  - Dispositivo Didi conectado via BLE ao aplicativo móvel.
  - Arquivo de áudio presente em `src/assets/fx/alert.mp3`.
  - Dispositivo de saída de áudio alvo disponível no sistema (ou a saída padrão P2 `hw:0,0`).
- **Fluxo Principal:**
  1. O usuário clica no botão "Testar Saída de Áudio" na interface do aplicativo mobile.
  2. O app mobile envia um comando JSON de escrita via GATT Write Request para a característica **Audio Test Characteristic** (`0000D1D4-0000-1000-8000-00805F9B34FB`):
     ```json
     {
       "action": "play_test_sound",
       "outputDevice": "hw:0,0"
     }
     ```
     *(Nota: Se `outputDevice` for omitido ou nulo, o agente utiliza a saída configurada ativa; caso nenhuma esteja configurada, adota a saída P2 padrão `hw:0,0`).*
  3. O módulo de áudio do Didi (`src/audio/`) decodifica e reproduz de forma assíncrona o arquivo `src/assets/fx/alert.mp3` direcionado ao dispositivo de áudio especificado (usando utilitários ALSA como `mpg123 -a <device>`, `ffplay`, `paplay` ou player ALSA nativo sem bloquear o loop assíncrono).
  4. O Didi emite notificação BLE na característica `0000D1D4-...` informando o status da execução:
     - Início da reprodução: `{"status": "playing", "outputDevice": "hw:0,0"}`
     - Conclusão com sucesso: `{"status": "completed", "outputDevice": "hw:0,0"}`
  5. O app mobile recebe as notificações e exibe feedback visual para o usuário (ex: animação de som tocando e retorno ao estado normal após conclusão).
- **Fluxos Alternativos / Exceções:**
  - **Dispositivo de Saída Ocupado ou Inexistente:** Caso o comando falhe ao abrir a interface ALSA selecionada, o Didi emite notificação: `{"status": "error", "message": "Falha ao inicializar dispositivo de áudio hw:..."}` e o app exibe snackbar de erro.
  - **Arquivo `alert.mp3` Não Encontrado:** O Didi notifica erro imediato: `{"status": "error", "message": "Arquivo de áudio alert.mp3 não encontrado"}`.
  - **Cancelamento / Interrupção:** Caso chegue uma nova requisição com `action: "stop_test_sound"`, qualquer reprodução corrente é interrompida imediatamente.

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

#### Característica 1: Settings Characteristic
- **UUID:** `0000D1D2-0000-1000-8000-00805F9B34FB`
- **Propriedades:** `READ`, `WRITE`, `NOTIFY`
- **Finalidade:** Leitura dos valores configurados atuais no SQLite e recepção da escrita atômica com confirmação via NOTIFY.

#### Característica 2: Hardware Devices Characteristic
- **UUID:** `0000D1D3-0000-1000-8000-00805F9B34FB`
- **Propriedades:** `READ`
- **Finalidade:** Leitura dinâmica dos dispositivos físicos de hardware detectados no Raspberry Pi (microfones e saídas de som ALSA).

#### Característica 3: Audio Test Characteristic
- **UUID:** `0000D1D4-0000-1000-8000-00805F9B34FB`
- **Propriedades:** `WRITE`, `NOTIFY`
- **Finalidade:** Recepção de comandos de teste de áudio (tocar arquivo `src/assets/fx/alert.mp3`) na saída especificada ou default (P2 `hw:0,0`), notificando estados de execução (`playing`, `completed`, `error`).

> **Nota sobre o Nome de Anúncio (*Advertising Name*):** Ao iniciar o GATT Server ou após atualização do valor `device_name`, o anúncio BLE deve utilizar o valor configurado (limitado pelo MTU/payload do pacote de advertising, recomendando-se até 20-26 caracteres legíveis).

---

## 5. Payloads de Comunicação

### 5.1. Métodos de Leitura (GET Sequencial)

A leitura é dividida nas duas características GATT, com limites de pacote estritamente validados contra a restrição de **511 bytes** (MTU 512 − 1) do ATT:

#### A) Leitura de Configurações Atuais (`0000D1D2-0000-1000-8000-00805F9B34FB`):
Retorna a versão do agente, nome do dispositivo, status Wi-Fi/Gemini e as seleções ativas.
- **Tamanho Estimado (medição de simulação com dados extensos):** **~306 bytes**.
- **Teto Estimado:** < **380 bytes** (muito abaixo do teto de 511 bytes).

```json
{
  "version": "1.0",
  "deviceName": "Didi Sala",
  "wifi": {
    "ssid": "MinhaCasa_5G",
    "hasPassword": true
  },
  "gemini": {
    "isConfigured": true
  },
  "language": {
    "selected": "pt-BR"
  },
  "tts": {
    "selectedVoice": "pt-BR-Wavenet-A"
  },
  "audio": {
    "selectedInput": "hw:1,0",
    "selectedOutput": "hw:0,0"
  }
}
```

#### B) Leitura de Dispositivos de Hardware (`0000D1D3-0000-1000-8000-00805F9B34FB`):
Retorna dinamicamente os componentes físicos detectados no sistema operacional (ALSA):
- **Tamanho Estimado (simulação com periféricos típicos do Raspberry Pi):** **~302 bytes**.
- **Teto Máximo Garantido por Algoritmo de Truncamento:** **480 bytes** em UTF-8 (margem de segurança de 31 bytes abaixo do limite ATT de **511 bytes**).

#### Regras de Teto e Truncamento de Hardware (`0000D1D3-...`):
Como caracteres acentuados ocupam múltiplos bytes em UTF-8 (ou 6 bytes caso escapados em ASCII), limites baseados puramente em contagem de caracteres não impedem o estouro do MTU. O serviço aplica a seguinte regra de serialização e poda baseada em **bytes reais**:

1. **Serialização UTF-8:** A serialização JSON utiliza `ensure_ascii=False`, codificando diretamente em UTF-8.
2. **Cap Inicial de Caracteres:** O campo `name` de cada dispositivo é sanitizado e limitado a no máximo 32 caracteres.
3. **Algoritmo de Verificação de Bytes (Teto de 480 bytes):**
   - O payload completo é gerado preliminarmente.
   - O agente afere o tamanho real: `len(json.dumps(data, ensure_ascii=False).encode('utf-8'))`.
   - Se `tamanho <= 480 bytes`: envia o payload diretamente com `"truncated": false`.
   - Se `tamanho > 480 bytes`: seta `"truncated": true` e antes do corte, move o item selecionado em `settings` de cada lista para o inicio; depois remove itens sucessivamente do fim das listas (primeiro de `audioOutputs`, depois de `audioInputs`), sem nunca remover o item selecionado até que o tamanho em bytes atinja `<= 480 bytes`.
4. **Garantia ATT:** O pacote final transmitido via BLE jamais excede 480 bytes, eliminando qualquer risco de truncamento ou perda de conexão.

```json
{
  "audioInputs": [
    { "id": "hw:1,0", "name": "USB PnP Sound Device (Microphone)" }
  ],
  "audioOutputs": [
    { "id": "hw:0,0", "name": "Headphones (Saída P2 3.5mm)" },
    { "id": "hw:0,1", "name": "HDMI Audio" },
    { "id": "hw:1,0", "name": "USB Audio Output" }
  ],
  "truncated": false
}
```

#### Regras de Proteção de Credenciais:
- **`wifi.hasPassword`**: O Didi **nunca retorna a senha do Wi-Fi**. Retorna apenas um booleano: `true` se já houver uma senha cadastrada no banco de dados, ou `false` se não houver. O SSID é retornado normalmente caso exista.
- **`gemini.isConfigured`**: Da mesma forma, a chave de API do Gemini **nunca é retornada** (nem completa, nem mascarada com asteriscos). Retorna apenas o booleano: `true` se uma chave já estiver salva e ativa, ou `false` caso contrário.

---

### 5.2. Método de Escrita (POST na Característica `0000D1D2-...`)

O aplicativo móvel envia todas as seleções de uma vez em um único objeto JSON via GATT Write Request (limite estrito ATT Write de **509 bytes** para MTU 512 − 3).
- **Tamanho Estimado (simulação com dados extensos de credenciais):** **~352 bytes** (com margem de 157 bytes livres).

#### Alinhamento Estrito de Formato (Chaves Idênticas ao GET):
O bloco de áudio no POST utiliza exatamente a mesma convenção do GET:
- `audio.selectedInput`: ID do microfone selecionado (ex: `"hw:1,0"`).
- `audio.selectedOutput`: ID da saída de som selecionada (ex: `"hw:0,0"`).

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
  "audio": {
    "selectedInput": "hw:1,0",
    "selectedOutput": "hw:0,0"
  }
}
```

> **Atenção:** Caso o app mobile envie campos opcionais ou vazios (`wifi.password: ""` ou omitido, `gemini.apiKey: ""` ou omitido, `deviceName: ""` ou omitido), o sistema **mantém e preserva** os valores já existentes no banco de dados, evitando a perda de configurações já existentes.

---

### 5.3. Método de Teste de Áudio (WRITE & NOTIFY na Característica `0000D1D4-...`)

O app mobile envia comando de escrita na característica `0000D1D4-0000-1000-8000-00805F9B34FB` para reprodução do áudio de teste de saída:

#### Comando de Reprodução:
```json
{
  "action": "play_test_sound",
  "outputDevice": "hw:0,0"
}
```
*Se `outputDevice` for omitido, vazio ou nulo, o agente utiliza a saída configurada em `settings`; caso nenhuma esteja configurada, adota o default P2 (`hw:0,0`).*

#### Notificações Emitidas pelo Agente:
1. **Início da Reprodução:**
   ```json
   {
     "status": "playing",
     "outputDevice": "hw:0,0"
   }
   ```
2. **Conclusão com Sucesso:**
   ```json
   {
     "status": "completed",
     "outputDevice": "hw:0,0"
   }
   ```
3. **Falha / Erro:**
   ```json
   {
     "status": "error",
     "message": "Falha ao inicializar dispositivo de áudio hw:0,0"
   }
   ```

#### Comando de Interrupção (Opcional):
```json
{
  "action": "stop_test_sound"
}
```

---

## 6. Integração com o Sistema Operacional (Raspberry Pi OS)

Para manter o baixo consumo de memória (1 GB RAM):
- **Nome Bluetooth / Advertising:** Quando `device_name` for atualizado, o módulo `src/bluetooth/` atualiza o nome local no adapter BlueZ via D-Bus ou reiniciando o anúncio BLE com o novo nome.
- **Detecção de Áudio:** Executar parsing da saída dos utilitários nativos do ALSA (`arecord -l` para microfones e `aplay -l` para saídas) via `subprocess.run` ou `asyncio.create_subprocess_exec`, convertendo para a estrutura de dados Python / JSON.
- **Reprodução de Alerta (`alert.mp3`):** Para o teste de áudio (`UC03`), reproduzir de modo assíncrono o arquivo `src/assets/fx/alert.mp3` via utilitário de áudio de baixo consumo (`mpg123 -a <device>`, `ffplay -nodisp -autoexit`, ou decodificador ALSA) direcionado ao dispositivo de áudio selecionado (ou `hw:0,0` / default P2).
- **Configuração de Rede:** Aplicar credenciais de Wi-Fi via utilitário de terminal (`nmcli dev wifi connect <SSID> password <PASSWORD>` ou atualizando o `wpa_supplicant.conf` via `wpa_cli`), validando o sucesso da conexão antes de confirmar ao usuário.
