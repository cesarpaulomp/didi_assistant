# Especificação Técnica: Telas de Configuração e Parametrização do Assistente

- **ID do Documento:** `0002-device-configuration`
- **Versão:** `1.0.6`
- **Data da Versão:** 2026-11-30
- **Status:** Especificação de Implementação
- **Componentes Relacionados:** `didi_app/app/src/main/java/com/unip/didi/app/ui/navigation/`, `didi_app/app/src/main/java/com/unip/didi/app/ui/screens/settings/`, `didi_app/app/src/main/java/com/unip/didi/app/wifi/`, `didi_app/app/src/main/java/com/unip/didi/app/ble/`

---

## 1. Visão Geral e Contexto

Uma vez estabelecida a conexão BLE com o assistente Didi através da tela Home (`ScanDeviceScreen` no documento `0001-ble-scan-connect`), o usuário navega para a **`DeviceSettingsScreen`**. O app lê o estado atual e as opções disponíveis no hardware (`UC01` do `didi_agent`) e disponibiliza uma interface intuitiva para o usuário parametrizar o dispositivo.

A barra superior da tela inclui navegação de retorno (*Back Arrow* ou botão "Desconectar"), permitindo ao usuário voltar à tela Home de seleção de dispositivos de forma segura, encerrando ou pausando a sessão GATT atual.

Devido às restrições estritas de MTU da camada Bluetooth Low Energy (BLE) no protocolo ATT (onde o tamanho de atributo máximo é de 512 bytes), o serviço GATT é arquitetado em **características particionadas**:
1. **Settings Characteristic (`0000D1D2-0000-1000-8000-00805F9B34FB`):** Retorna os valores e seleções ativas do usuário e versão do agente (`version: "1.0"`).
2. **Hardware Devices Characteristic (`0000D1D3-0000-1000-8000-00805F9B34FB`):** Retorna exclusivamente a lista de componentes físicos detectados no Raspberry Pi (microfones e saídas de áudio ALSA) com garantia de teto em bytes UTF-8 (máximo 480 bytes).
3. **Audio Test Characteristic (`0000D1D4-0000-1000-8000-00805F9B34FB`):** Aceita comandos de escrita para reprodução do áudio de alerta (`src/assets/alert.mp3`) em uma saída específica ou no default P2 (`hw:0,0`), notificando o status via `NOTIFY`.
4. **Catálogos Estáticos Embarcados no App:** Listas de opções não relacionadas a hardware (como idiomas disponíveis e catálogo de vozes TTS) **não são transmitidas via BLE**. O aplicativo móvel determina e provê essas opções localmente baseado na versão do agente (`version`).

As configurações contemplam:
1. **Identificação do Dispositivo:** Personalização do nome da rede Bluetooth/Dispositivo (ex: *"Didi Sala"*, *"Didi Quarto"*).
2. **Conexão Wi-Fi Local:** Escaneamento de redes ao redor pelo próprio smartphone Android e inserção de senha.
3. **Credenciais de Inteligência:** Configuração segura da chave de API do Google Gemini.
4. **Voz e Idioma:** Seleção de idioma operacional e voz de síntese TTS (resolvidas localmente pelo app a partir da versão do agente).
5. **Hardware de Áudio:** Seleção do microfone (captura ALSA) e da saída de áudio (P2 3.5mm, HDMI ou USB) a partir das opções dinâmicas enviadas pelo hardware na característica dedicada. Se nenhuma saída estiver selecionada/configurada, o sistema adota **P2 (`hw:0,0`) como padrão determinístico**.
6. **Teste de Saída de Áudio:** Botão dedicado para acionar a reprodução do áudio de alerta diretamente na saída selecionada (ou no default P2), permitindo validar imediatamente a troca de saída antes de salvar.

---

## 2. Casos de Uso

### UC01: Carga e Exibição das Configurações Atuais (GET BLE Sequencial)
- **Ator Principal:** Usuário final (App Mobile).
- **Pré-condições:** 
  - Conexão BLE ativa com o assistente Didi com MTU negociado em 512 bytes.
- **Fluxo Principal:**
  1. Ao abrir a tela `DeviceSettingsScreen`, o app inicia a **leitura estritamente sequencial** (respeitando a regra do stack GATT Android de uma única operação pendente por vez):
     - **Passo 1 (Settings Characteristic `0000D1D2-...`):** O app dispara `readCharacteristic(settingsChar)`.
     - **Passo 2 (Hardware Devices Characteristic `0000D1D3-...`):** Somente após o callback `onCharacteristicRead` da primeira característica retornar sucesso, o app dispara a leitura `readCharacteristic(hardwareChar)`.
  2. O Didi responde na `0000D1D2-...` com:
     - `version`: Versão do agente / protocolo (`"1.0"`).
     - `deviceName`: Nome configurado do assistente (ex: `"Didi Sala"`).
     - `wifi`: Objeto com `ssid` e booleano `hasPassword`.
     - `gemini`: Booleano `isConfigured`.
     - `language`: Objeto com o idioma selecionado (`selected`).
     - `tts`: Objeto com a voz selecionada (`selectedVoice`).
     - `audio`: Objeto com as escolhas ativas (`selectedInput`, `selectedOutput`). **Se `selectedOutput` for nulo ou ausente, o app apresenta e opera com o default P2 (`hw:0,0`) como saída padrão.**
     *(Estimativa baseada em simulação com dados extensos: ~306 bytes, limite estrito do protocolo ATT: 511 bytes)*.
  3. O Didi responde na `0000D1D3-...` com:
     - `audioInputs`: Lista de microfones detectados no hardware ALSA (`id` e `name`).
     - `audioOutputs`: Lista de saídas de áudio detectadas no hardware ALSA (`id` e `name`).
     - `truncated`: Booleano indicando se houve truncamento/omissão para respeitar o teto em bytes.
     *(Teto máximo garantido por algoritmo em bytes UTF-8: 480 bytes, margem segura abaixo do limite ATT de 511 bytes)*.
  4. O app avalia o campo `version`:
     - O app compara numericamente as versões (`major.minor`). Se `major == 1`, consulta o catálogo local `AgentCatalogProvider.getLanguages("1.0")` e `AgentCatalogProvider.getVoices("1.0")`.
  5. O app consolida os dados via `SettingsMapper.toState(...)` para popular de forma reativa o `DeviceSettingsState`.
  6. Indicadores de segurança são apresentados:
     - Se `wifi.hasPassword` for `true`, o campo de senha do Wi-Fi exibe o placeholder `"•••••••• (Salva)"`.
     - Se `gemini.isConfigured` for `true`, o campo da chave de API exibe o placeholder `"Chave configurada (deixe em branco para manter)"`.
- **Fluxos Alternativos / Exceções:**
  - **Falha de Leitura ou Timeout:** Exibe tela de erro com opção "Recarregar Configurações". Se persistir, sugere reconectar ao Bluetooth.
  - **Versão Incompatível:** Caso o agente retorne uma versão desconhecida ou com `major > 1` (ex: `"2.0"` em um app que conhece até a família `"1.x"`), o app exibe um diálogo de aviso de incompatibilidade de versão e **bloqueia o botão de salvar**, evitando que opções divergentes corrompam o dispositivo.

### UC02: Escaneamento e Seleção de Wi-Fi Local pelo Smartphone
- **Ator Principal:** Usuário final (App Mobile).
- **Pré-condições:** 
  - Wi-Fi do smartphone ligado e permissão de localização/Wi-Fi concedida.
- **Fluxo Principal:**
  1. O usuário clica na seção de Wi-Fi ou no botão "Selecionar Rede Wi-Fi".
  2. O app obtém a lista de pontos de acesso escaneados no ambiente.
  3. As redes são processadas via `WifiSorter`:
     - Desduplicação por SSID (`WifiSorter.distinctBySsid`), eliminando repetidoras de mesmo nome.
     - Ordenação decrescente por força de sinal RSSI (`WifiSorter.sort`), priorizando as redes mais estáveis no topo da lista.
  4. Uma folha inferior (*BottomSheet*) lista as redes disponíveis já ordenadas.
  5. O usuário seleciona a rede desejada. O campo de SSID é preenchido automaticamente com o valor selecionado.
  6. O usuário digita a senha da rede (com opção de alternar visibilidade de caracteres).
- **Fluxos Alternativos:**
  - **Rede Oculta / Manual:** O usuário pode optar por digitar manualmente o SSID.

### UC03: Alteração do Nome do Dispositivo / Bluetooth
- **Ator Principal:** Usuário final (App Mobile).
- **Pré-condições:** 
  - Tela de configurações carregada.
- **Fluxo Principal:**
  1. O usuário visualiza o campo de texto "Nome do Dispositivo" pré-preenchido com o valor atual (ex: `"Didi Sala"` ou `"Didi Assistant"`).
  2. O usuário altera o texto para identificar o cômodo ou preferência (ex: `"Didi Escritório"`).
  3. O app valida o valor informado com `DeviceNameValidator.isValid(name)`:
     - Remove espaços no início e fim (`name.trim()`).
     - Exige comprimento estrito entre **3 e 24 caracteres** para garantir conformidade com o limite do pacote de anúncio BLE.
     - Nomes fora dessa faixa são rejeitados ou sinalizados com erro antes do envio.

### UC04: Salvamento Atômico das Configurações (POST BLE)
- **Ator Principal:** Usuário final (App Mobile).
- **Pré-condições:** 
  - Campos obrigatórios preenchidos ou mantidos.
- **Fluxo Principal:**
  1. O usuário clica no botão "Salvar Configurações".
  2. O app valida localmente se há inconsistências (incluindo `DeviceNameValidator`).
  3. O app aciona `SettingsPayloadBuilder.build(state)` para construir o payload atômico JSON serializado:
     - Inclui `deviceName` apenas se não estiver em branco (com `.trim()`).
     - Monta o bloco `wifi` com `ssid` e `password` apenas se fornecidos.
     - Monta o bloco `gemini` com `apiKey` apenas se fornecido.
     - Monta `language` e `tts.selectedVoice`.
     - Monta o objeto unificado `audio` com `selectedInput` e `selectedOutput` (espelhando a mesma chave do GET).
     - Preserva credenciais e valores no SQLite do assistente ao omitir campos vazios.
  4. O app escreve o payload na característica GATT `0000D1D2-0000-1000-8000-00805F9B34FB` (respeitando o limite de escrita direta do ATT de **509 bytes** para MTU 512 − 3; payload estimado: ~352 bytes).
  5. O app se inscreve para receber a notificação BLE de confirmação (`{"status":"success"}`).
  6. Ao receber confirmação de sucesso:
     - O app exibe mensagem de sucesso (*Snackbar* / Dialog de confirmação).
     - Se o nome do Bluetooth foi alterado, notifica o usuário de que o anúncio agora usa o novo nome.
- **Fluxos Alternativos / Exceções:**
  - **Erro retornado pelo Didi:** O Didi notifica `{"status":"error","message":"..."}` (ex: falha ao conectar no Wi-Fi). O app exibe a mensagem de erro específica permitindo correção imediata.
  - **Desconexão durante a escrita:** O app informa a perda de sinal e oferece reenvio automático assim que reconectar.

### UC05: Teste de Saída de Áudio (Botão "Testar Áudio" na Tela de Configuração)
- **Ator Principal:** Usuário final (App Mobile).
- **Pré-condições:**
  - Conexão BLE ativa com o assistente Didi.
  - Característica `0000D1D4-0000-1000-8000-00805F9B34FB` (Audio Test Characteristic) disponível no GATT Server do Didi.
  - O usuário está na `DeviceSettingsScreen` com o Card de Hardware de Áudio visível.
- **Fluxo Principal:**
  1. No **Card 5 (Hardware de Áudio)**, após o Dropdown de saída de áudio, o app exibe o botão **"🔊 Testar Saída de Áudio"**.
  2. O usuário seleciona uma saída de áudio no Dropdown e clica no botão de teste.
  3. O app subscreve notificações da característica `0000D1D4-...` via `setCharacteristicNotification`.
  4. O app envia um GATT Write Request para a característica `0000D1D4-0000-1000-8000-00805F9B34FB` com o payload:
     ```json
     {
       "action": "play_test_sound",
       "outputDevice": "hw:0,0"
     }
     ```
     *(`outputDevice` é preenchido com a saída selecionada atualmente no Dropdown, ou `"hw:0,0"` se nenhuma estiver selecionada).*
  5. O app entra em estado de aguardo (`isTestingAudio = true`), exibindo indicador de progresso no botão ("Tocando…").
  6. Ao receber notificação `{"status": "playing", ...}`, o app exibe feedback visual de áudio em andamento (ícone animado / botão desabilitado).
  7. Ao receber notificação `{"status": "completed", ...}`, o app retorna o botão ao estado normal e exibe Snackbar: *"✓ Áudio tocado com sucesso em [nome do dispositivo]"*.
- **Fluxos Alternativos / Exceções:**
  - **Erro do Agente (`status: "error"`):** O app exibe Snackbar de erro com a mensagem retornada: *"⚠ Erro ao tocar áudio: [mensagem]"* e reabilita o botão.
  - **Timeout (sem notificação em ~5s):** O app cancela o estado de aguardo e exibe Snackbar: *"Sem resposta do dispositivo. Verifique a conexão BLE."*
  - **Desconexão BLE durante o teste:** O app aborta o estado de aguardo e exibe estado de reconexão padrão.

---

## 3. Componentes de UI e Fluxo de Telas (Jetpack Compose)

### 3.1. Telas e Seções
A tela principal `DeviceSettingsScreen` é organizada em seções com cartões Material 3 agrupados:

1. **Card 1: Identificação do Dispositivo**
   - `OutlinedTextField` para o Nome do Bluetooth/Dispositivo (`deviceName`).
   - Texto de apoio (*supportingText*): "Nome com o qual o assistente será visto pelo Bluetooth".

2. **Card 2: Conectividade Wi-Fi**
   - Campo de SSID com botão de busca/dropdown de redes locais.
   - Campo de Senha com alternância de visibilidade (ícone de olho) e indicação de senha salva.

3. **Card 3: Inteligência Artificial (Google Gemini)**
   - Campo para `apiKey` com alternância de visibilidade e link auxiliar "Obter chave no Google AI Studio".
   - Status visual: Chip verde "Configurado" ou Chip laranja "Pendente".

4. **Card 4: Preferências de Voz e Idioma**
   - Dropdown Menu para seleção de Idioma (`language`).
   - Dropdown Menu para seleção da Voz TTS (`tts_voice`), com amostra de nome amigável.

5. **Card 5: Hardware de Áudio (ALSA)**
   - Dropdown Menu com microfones detectados (`audioInput`).
   - Dropdown Menu com saídas de áudio detectadas (`audioOutput`). Se nenhuma estiver selecionada/persistida, pré-seleciona e exibe `hw:0,0` (P2 — Saída Analógica) como default.
   - Botão **"🔊 Testar Saída de Áudio"** logo abaixo do Dropdown de saída:
     - Estado **normal:** Botão outlined habilitado com ícone de alto-falante.
     - Estado **em teste** (`isTestingAudio = true`): Botão desabilitado com `CircularProgressIndicator` e label "Tocando…".
     - Após conclusão: retorna ao estado normal; Snackbar de confirmação ou erro.

6. **Barra de Ação Inferior (BottomBar):**
   - Botão elevado "Salvar Configurações", com indicador de carregamento (*CircularProgressIndicator*) durante a escrita.

### 3.2. Modelo de Estado (`SettingsUiState`)

```kotlin
data class DeviceSettingsState(
    val agentVersion: String = "1.0",
    val isLoading: Boolean = false,
    val isSaving: Boolean = false,
    val deviceName: String = "",
    val wifiSsid: String = "",
    val wifiPassword: String = "",
    val wifiHasPassword: Boolean = false,
    val geminiApiKey: String = "",
    val geminiIsConfigured: Boolean = false,
    val selectedLanguage: String = "pt-BR",
    val availableLanguages: List<LanguageOptionDto> = emptyList(),
    val selectedVoice: String = "",
    val availableVoices: List<VoiceOptionDto> = emptyList(),
    val selectedAudioInput: String? = null,
    val availableAudioInputs: List<AudioDeviceDto> = emptyList(),
    val selectedAudioOutput: String? = null,          // null → resolvido como "hw:0,0" (P2 default)
    val availableAudioOutputs: List<AudioDeviceDto> = emptyList(),
    val isTestingAudio: Boolean = false,              // true enquanto aguarda resposta do UC05
    val audioTestResult: AudioTestResult? = null,     // resultado mais recente do teste de áudio
    val errorMessage: String? = null,
    val saveSuccess: Boolean = false
)

/** Resultado do último teste de saída de áudio (UC05). */
sealed class AudioTestResult {
    data class Success(val outputDevice: String) : AudioTestResult()
    data class Failure(val message: String) : AudioTestResult()
}
```

---

## 4. Integração BLE e Contratos com didi_agent

O serviço GATT do Didi opera sob o Service UUID `0000D1D1-0000-1000-8000-00805F9B34FB` e divide a leitura de dados em características dedicadas com leituras estritamente sequenciais no cliente BLE:

### 4.1. Característica 1: Settings Characteristic (`0000D1D2-0000-1000-8000-00805F9B34FB`)

- **Propriedades:** `READ`, `WRITE`, `NOTIFY`
- **Tamanho Estimado (GET):** **~306 bytes** (Limite ATT: **511 bytes**).
- **Tamanho Estimado (POST):** **~352 bytes** (Limite ATT Write: **509 bytes**).

#### Payload Consumido na Leitura (GET):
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

> **Regra P2 Default:** Se `audio.selectedOutput` retornar `null` ou ausente, o app opera com `"hw:0,0"` (saída analógica P2 3.5mm onboard) como padrão determinístico, apresentando-o pré-selecionado no Dropdown de saída de áudio.

### 4.2. Característica 2: Hardware Devices Characteristic (`0000D1D3-0000-1000-8000-00805F9B34FB`)

- **Propriedades:** `READ`
- **Tamanho Estimado no Pi 3:** **~302 bytes** (Teto máximo garantido por algoritmo UTF-8: **480 bytes**, abaixo do limite ATT de **511 bytes**).
- **Regras de Teto em Bytes:** Serialização UTF-8 direta com `ensure_ascii=False`, corte dinâmico de itens para garantir que o payload jamais ultrapasse 480 bytes, com indicação `truncated: boolean`.

#### Payload Consumido na Leitura (GET):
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

### 4.3. Característica 3: Audio Test Characteristic (`0000D1D4-0000-1000-8000-00805F9B34FB`)

- **Propriedades:** `WRITE`, `NOTIFY`
- **Finalidade:** Disparar a reprodução do arquivo de alerta `src/assets/alert.mp3` em uma saída de áudio específica para validação antes de salvar a configuração.

#### Payload Enviado (WRITE — Disparar Teste):
```json
{
  "action": "play_test_sound",
  "outputDevice": "hw:0,0"
}
```
*Se `outputDevice` for omitido ou nulo, o agente usa a saída configurada ativa ou `hw:0,0` como fallback.*

#### Notificações Recebidas (NOTIFY):
| `status`    | Significado                                               |
|:------------|:----------------------------------------------------------|
| `playing`   | Reprodução iniciada — app exibe feedback visual           |
| `completed` | Reprodução concluída — app mostra Snackbar de sucesso     |
| `error`     | Falha — `message` contém a descrição do erro             |

#### Payload Enviado (WRITE — Interromper Teste, opcional):
```json
{
  "action": "stop_test_sound"
}
```

### 4.4. Mapeamento de Catálogo no App por Versão do Agente (`AgentCatalogProvider`)

Com base no campo `version` retornado pelo assistente (`"1.0"`), o app móvel carrega as opções não relacionadas a hardware disponíveis:
- A fonte de verdade das opções suportadas na versão `1.0` é o arquivo `didi_agent_py/src/config/supported_options.py`. O app Android mantém um espelho sincronizado desse catálogo.

- **Versão "1.0":**
  - **Idiomas (`availableLanguages`):**
    - `pt-BR`: `"Português (Brasil)"`
    - `en-US`: `"English (US)"`
    - `es-ES`: `"Español"`
  - **Vozes TTS (`availableVoices`):**
    - `pt-BR-Wavenet-A`: `"Voz Feminina Padrão"`
    - `pt-BR-Wavenet-B`: `"Voz Masculina Padrão"`
    - `pt-BR-Neural2-A`: `"Neural Natural Feminina"`

> **Regra de Incompatibilidade de Versão:** A comparação de versão é semântica/numérica (`major.minor`). Se o assistente retornar uma versão incompatível (ex: `major > 1`), o aplicativo exibe mensagem de incompatibilidade e **bloqueia o salvamento**, protegendo as configurações do assistente.

### 4.5. Payload Enviado (Escrita Atômica - POST na Característica `0000D1D2-...`)

O formato do bloco de áudio no POST é 100% simétrico e idêntico ao GET:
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

> **Regra de Preservação:** Se `wifi.password` ou `gemini.apiKey` estiverem vazios no formulário (usuário não digitou novo valor), esses campos **são omitidos** do JSON enviado, garantindo que o assistente mantenha os valores seguros já armazenados no SQLite.

---

## 5. Permissões e Requisitos Android

- `ACCESS_FINE_LOCATION` ou `NEARBY_WIFI_DEVICES` (Android 13+) para escanear redes Wi-Fi disponíveis.
- `CHANGE_WIFI_STATE` e `ACCESS_WIFI_STATE` no `AndroidManifest.xml`.
