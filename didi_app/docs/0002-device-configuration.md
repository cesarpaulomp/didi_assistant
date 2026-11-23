# Especificação Técnica: Telas de Configuração e Parametrização do Assistente

- **ID do Documento:** `0002-device-configuration`
- **Versão:** `1.0.2`
- **Data da Versão:** 2026-11-23
- **Status:** Especificação de Implementação
- **Componentes Relacionados:** `didi_app/app/src/main/java/com/unip/didi/app/ui/navigation/`, `didi_app/app/src/main/java/com/unip/didi/app/ui/screens/settings/`, `didi_app/app/src/main/java/com/unip/didi/app/wifi/`, `didi_app/app/src/main/java/com/unip/didi/app/ble/`

---

## 1. Visão Geral e Contexto

Uma vez estabelecida a conexão BLE com o assistente Didi através da tela Home (`ScanDeviceScreen` no documento `0001-ble-scan-connect`), o usuário navega para a **`DeviceSettingsScreen`**. O app lê o estado atual e as opções disponíveis no hardware (`UC01` do `didi_agent`) e disponibiliza uma interface intuitiva para o usuário parametrizar o dispositivo.

A barra superior da tela inclui navegação de retorno (*Back Arrow* ou botão "Desconectar"), permitindo ao usuário voltar à tela Home de seleção de dispositivos de forma segura, encerrando ou pausando a sessão GATT atual.

As configurações contemplam:
1. **Identificação do Dispositivo:** Personalização do nome da rede Bluetooth/Dispositivo (ex: *"Didi Sala"*, *"Didi Quarto"*).
2. **Conexão Wi-Fi Local:** Escaneamento de redes ao redor pelo próprio smartphone Android e inserção de senha.
3. **Credenciais de Inteligência:** Configuração segura da chave de API do Google Gemini.
4. **Voz e Idioma:** Seleção de idioma operacional e voz de síntese TTS.
5. **Hardware de Áudio:** Seleção do microfone (captura ALSA) e da saída de áudio (P2 3.5mm, HDMI ou USB).

---

## 2. Casos de Uso

### UC01: Carga e Exibição das Configurações Atuais (GET BLE)
- **Ator Principal:** Usuário final (App Mobile).
- **Pré-condições:** 
  - Conexão BLE ativa com o assistente Didi.
- **Fluxo Principal:**
  1. Ao abrir a tela `DeviceSettingsScreen`, o app envia o comando de leitura (`readCharacteristic`) para a característica `0000D1D2-0000-1000-8000-00805F9B34FB`.
  2. O Didi responde com o payload JSON estruturado contendo:
     - `deviceName`: Nome configurado do assistente (ex: `"Didi Sala"`).
     - `wifi`: Objeto com `ssid` e booleano `hasPassword`.
     - `gemini`: Booleano `isConfigured`.
     - `language`: Idioma selecionado e lista de idiomas disponíveis (`available`).
     - `tts`: Voz selecionada e lista de vozes disponíveis (`availableVoices`).
     - `audioInput`: Microfone selecionado e lista de microfones detectados (`availableDevices`).
     - `audioOutput`: Saída selecionada e lista de saídas detectadas (`availableDevices`).
  3. O app utiliza `SettingsMapper.toState(payload)` para popular os campos e seletores da interface de forma reativa no `DeviceSettingsState`.
  4. Indicadores de segurança são apresentados:
     - Se `wifi.hasPassword` for `true`, o campo de senha do Wi-Fi exibe o placeholder `"•••••••• (Salva)"`.
     - Se `gemini.isConfigured` for `true`, o campo da chave de API exibe o placeholder `"Chave configurada (deixe em branco para manter)"`.
- **Fluxos Alternativos / Exceções:**
  - **Falha de Leitura ou Timeout:** Exibe tela de erro com opção "Recarregar Configurações". Se persistir, sugere reconectar ao Bluetooth.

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
     - Monta os blocos de `language`, `tts.selectedVoice`, `audioInput.selectedDevice` e `audioOutput.selectedDevice`.
     - Preserva credenciais e valores no SQLite do assistente ao omitir campos vazios.
  4. O app escreve o payload na característica GATT `0000D1D2-0000-1000-8000-00805F9B34FB`.
  5. O app se inscreve para receber a notificação BLE de confirmação (`{"status":"success"}`).
  6. Ao receber confirmação de sucesso:
     - O app exibe mensagem de sucesso (*Snackbar* / Dialog de confirmação).
     - Se o nome do Bluetooth foi alterado, notifica o usuário de que o anúncio agora usa o novo nome.
- **Fluxos Alternativos / Exceções:**
  - **Erro retornado pelo Didi:** O Didi notifica `{"status":"error","message":"..."}` (ex: falha ao conectar no Wi-Fi). O app exibe a mensagem de erro específica permitindo correção imediata.
  - **Desconexão durante a escrita:** O app informa a perda de sinal e oferece reenvio automático assim que reconectar.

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
   - Dropdown Menu com saídas de áudio detectadas (`audioOutput`).

6. **Barra de Ação Inferior (BottomBar):**
   - Botão elevado "Salvar Configurações", com indicador de carregamento (*CircularProgressIndicator*) durante a escrita.

### 3.2. Modelo de Estado (`SettingsUiState`)

```kotlin
data class DeviceSettingsState(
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
    val selectedAudioOutput: String? = null,
    val availableAudioOutputs: List<AudioDeviceDto> = emptyList(),
    val errorMessage: String? = null,
    val saveSuccess: Boolean = false
)
```

---

## 4. Integração BLE e Contratos com didi_agent

### 4.1. Payload Consumido (Leitura - GET)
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
      { "code": "en-US", "name": "English (US)" }
    ]
  },
  "tts": {
    "selectedVoice": "pt-BR-Wavenet-A",
    "availableVoices": [
      { "id": "pt-BR-Wavenet-A", "name": "Voz Feminina Padrão" }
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
      { "id": "hw:0,0", "name": "Headphones (Saída P2 3.5mm)" }
    ]
  }
}
```

### 4.2. Payload Enviado (Escrita Atômica - POST)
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

> **Regra de Preservação:** Se `wifi.password` ou `gemini.apiKey` estiverem vazios no formulário (usuário não digitou novo valor), esses campos **são omitidos** do JSON enviado, garantindo que o assistente mantenha os valores seguros já armazenados no SQLite.

---

## 5. Permissões e Requisitos Android

- `ACCESS_FINE_LOCATION` ou `NEARBY_WIFI_DEVICES` (Android 13+) para escanear redes Wi-Fi disponíveis.
- `CHANGE_WIFI_STATE` e `ACCESS_WIFI_STATE` no `AndroidManifest.xml`.
