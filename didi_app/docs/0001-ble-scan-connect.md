# Especificação Técnica: Entrada do App, Descoberta e Conexão Bluetooth LE (BLE)

- **ID do Documento:** `0001-ble-scan-connect`
- **Versão:** `1.0.4`
- **Data da Versão:** 2026-11-30
- **Status:** Especificação de Implementação
- **Componentes Relacionados:** `didi_app/app/src/main/java/com/unip/didi/app/MainActivity.kt`, `didi_app/app/src/main/java/com/unip/didi/app/ui/navigation/`, `didi_app/app/src/main/java/com/unip/didi/app/ui/screens/scan/`, `didi_app/app/src/main/java/com/unip/didi/app/ble/`

---

## 1. Visão Geral e Contexto

O **Didi App** atua como cliente móvel BLE (*Central / GATT Client*) responsável pela descoberta, conexão e autenticação de link com o assistente IoT **Didi Agent** (*Peripheral / GATT Server* executado em Raspberry Pi 3).

A tela de entrada principal (**Home**) do aplicativo deve iniciar diretamente no fluxo de busca de assistentes próximos (`ScanDeviceScreen`), substituindo qualquer tela inicial vazia de exemplo (*Hello World*).

Como o usuário pode possuir mais de um dispositivo em sua residência (ex: *"Didi Sala"*, *"Didi Quarto"* ou os nomes padrão `"Didi Assistant"` / `"Didi-<MAC>"`), a tela Home de escaneamento exibe a lista dos assistentes compatíveis detectados em tempo real, permitindo selecionar o dispositivo desejado para conexão e parametrização.

---

## 2. Casos de Uso

### UC00: Inicialização do Aplicativo e Ponto de Entrada (Home / MainActivity)
- **Ator Principal:** Usuário final (App Mobile).
- **Pré-condições:** 
  - Usuário abre o aplicativo Didi.
- **Fluxo Principal:**
  1. O aplicativo inicia em `MainActivity`.
  2. Em vez de exibir componentes de teste/placeholder (*Hello World*), a `MainActivity` carrega a navegação raiz do Didi (`DidiNavHost` ou `ScanDeviceScreen` como destino inicial).
  3. O app avalia o estado das permissões de Bluetooth e localização.
  4. Se houver permissões pendentes, apresenta a tela explicativa/diálogo de permissões (UC01).
  5. Se as permissões já estiverem concedidas, a tela Home inicia automaticamente o escaneamento BLE (UC02) exibindo os assistentes disponíveis no raio de alcance.

### UC01: Solicitação e Validação de Permissões de Bluetooth e Localização
- **Ator Principal:** Usuário final (App Mobile).
- **Pré-condições:** 
  - App aberto no smartphone Android.
- **Fluxo Principal:**
  1. O app verifica o estado do Bluetooth e as permissões de tempo de execução:
     - No Android 12+ (API 31+): `BLUETOOTH_SCAN` e `BLUETOOTH_CONNECT`.
     - No Android 11 ou inferior (API ≤ 30): `ACCESS_FINE_LOCATION` e ativação do GPS.
  2. Caso o Bluetooth do smartphone esteja desligado, o app exibe solicitação nativa de ativação (`Enable Bluetooth Intent`).
  3. Caso as permissões não tenham sido concedidas, o app apresenta a tela explicativa (*Permission Rationale*) e solicita autorização ao sistema operacional.
  4. Com as permissões concedidas e Bluetooth ligado, o app transita automaticamente para a tela Home de escaneamento de dispositivos (UC02).
- **Fluxos Alternativos / Exceções:**
  - **Permissão Negada:** O app exibe mensagem clara com botão "Conceder Permissões" ou "Abrir Configurações do App" caso o usuário tenha marcado "Não perguntar novamente".
  - **Bluetooth Não Suportado:** O app notifica que o hardware não possui suporte a BLE e encerra a operação.

### UC02: Escaneamento e Descoberta de Assistentes Didi (Tela Home)
- **Ator Principal:** Usuário final (App Mobile).
- **Pré-condições:** 
  - Permissões concedidas e Bluetooth ativado.
  - Assistentes Didi ligados no raio de alcance BLE.
- **Fluxo Principal:**
  1. O usuário visualiza a tela Home (`ScanDeviceScreen`).
  2. O app inicia o scan BLE utilizando filtro por nome/anúncio do Didi (`ScanFilter.isDidiDevice`: dispositivo com nome não-vazio iniciando com prefixo `"Didi"`, ignorando maiúsculas/minúsculas) ou Service UUID (`0000D1D1-0000-1000-8000-00805F9B34FB`).
  3. Durante o scan, os dispositivos detectados são desduplicados pelo endereço MAC (`ScanFilter.deduplicate`), garantindo que o mesmo assistente não apareça repetido na lista.
  4. O indicador de nível de sinal RSSI categoriza a proximidade em faixas visuais (`RssiIndicator`):
     - `RSSI >= -60 dBm`: "Ótimo"
     - `-75 dBm <= RSSI < -60 dBm`: "Bom"
     - `RSSI < -75 dBm`: "Fraco"
  5. A lista de dispositivos encontrados é exibida dinamicamente em cartões, contendo:
     - Nome anunciado do dispositivo (ex: `"Didi Sala"`, `"Didi Quarto"` ou `"Didi Assistant"`).
     - Endereço MAC (ou identificador mascarado).
     - Indicador de força de sinal (texto/nível RSSI).
  6. Um indicador de carregamento (`CircularProgressIndicator`) sinaliza que a busca está em andamento.
  7. O scan é finalizado automaticamente por timeout de 15 segundos (`delay(15_000)` via Coroutine no `ScanViewModel`) para preservar bateria do smartphone. O usuário pode tocar em "Buscar" a qualquer momento para reiniciar.
- **Fluxos Alternativos:**
  - **Nenhum Dispositivo Encontrado:** Exibe mensagem "Nenhum assistente encontrado" com botão para buscar novamente.

### UC03: Conexão GATT e Transição para Configurações
- **Ator Principal:** Usuário final (App Mobile).
- **Pré-condições:** 
  - Pelo menos um dispositivo Didi selecionado na lista Home.
- **Fluxo Principal:**
  1. O usuário toca no cartão do assistente desejado (ex: *"Didi Sala"*).
  2. O app interrompe o escaneamento ativo para liberar o rádio Bluetooth.
  3. O app exibe estado de conexão (`ConnectingDialog` ou indicador de progresso no próprio item).
  4. O app estabelece conexão GATT com `BluetoothDevice.connectGatt(..., autoConnect = false)`.
  5. Após conectar com sucesso, solicita a descoberta de serviços (`discoverServices()`).
  6. O app negocia MTU estendido (`requestMtu(512)`) para permitir tráfego de payloads JSON completos sem truncamento.
  7. O app valida a presença do serviço `0000D1D1-0000-1000-8000-00805F9B34FB` e das características obrigatórias:
     - Settings Characteristic: `0000D1D2-0000-1000-8000-00805F9B34FB` (leitura/escrita de configurações).
     - Hardware Devices Characteristic: `0000D1D3-0000-1000-8000-00805F9B34FB` (leitura de dispositivos físicos ALSA).
     - Audio Test Characteristic: `0000D1D4-0000-1000-8000-00805F9B34FB` (escrita de comando de teste de áudio + notificação de status).
  8. O app navega da tela Home (`ScanDeviceScreen`) para a tela de configurações (`DeviceSettingsScreen`).
- **Fluxos Alternativos / Tratamento de Erros:**
  - **Falha na Conexão / Timeout:** Após 10 segundos sem handshake GATT, a conexão é cancelada, o socket liberado e o usuário notificado com opção "Tentar Novamente".
  - **Serviço GATT Incompatível:** Caso o dispositivo conectado não ofereça os UUIDs esperados, a conexão é fechada com mensagem de erro descritiva.

---

## 3. Componentes de UI e Fluxo de Telas (Jetpack Compose)

### 3.1. Arquitetura de Navegação da Aplicação

```
MainActivity (Ponto de Entrada)
   │
   ▼
DidiApp (Compose Content)
   │
   ├──▶ PermissionGateScreen (se permissões pendentes)
   │
   ├──▶ ScanDeviceScreen (Home - Destino Inicial)
   │       │
   │       └── [Seleciona Dispositivo Didi]
   │               │
   │               ▼ (Conexão BLE bem-sucedida)
   └──▶ DeviceSettingsScreen (Configurações)
```

### 3.2. Telas Envolvidas
1. **`ScanDeviceScreen` (Home):** Ponto de entrada padrão com barra de topo "Didi Assistant", botão de refresh e lista de cartões com os assistentes descobertos.
2. **`PermissionGateScreen`:** Exibida caso falte permissão de Bluetooth ou localização.
3. **`ConnectingDialog`:** Diálogo modal bloqueante durante o handshake de conexão.

### 3.3. Estados da UI (`ScanUiState`)

```kotlin
sealed interface ScanUiState {
    object Idle : ScanUiState
    object RequestingPermissions : ScanUiState
    data class Scanning(
        val devices: List<DiscoveredDevice>,
        val isScanning: Boolean
    ) : ScanUiState
    data class Connecting(
        val targetDevice: DiscoveredDevice
    ) : ScanUiState
    data class Connected(
        val device: DiscoveredDevice
    ) : ScanUiState
    data class Error(
        val message: String,
        val canRetry: Boolean = true
    ) : ScanUiState
}

data class DiscoveredDevice(
    val name: String,
    val address: String,
    val rssi: Int
)
```

### 3.4. Mockup e Layout da Tela Home (`ScanDeviceScreen`)
- **TopAppBar:** Título "Assistentes Disponíveis", botão de ação "Buscar Novamente" (ícone de refresh com rotação quando ativo).
- **Corpo:**
  - `LazyColumn` com cartões Material 3 (`ElevatedCard`).
  - Cada item exibe:
    - Ícone de Smart Speaker / Bluetooth.
    - Nome do Assistente em destaque (`MaterialTheme.typography.titleMedium`).
    - Nível de sinal RSSI (gráfico de barras ou ícone com níveis: Ótimo, Bom, Fraco).
    - Botão "Conectar".
  - Animação de entrada fluida (`AnimatedVisibility`) ao detectar novos dispositivos.

---

## 4. Integração BLE e Contratos com didi_agent

- **Filtro de Descoberta:**
  - Service UUID do Didi: `0000D1D1-0000-1000-8000-00805F9B34FB`
  - Característica de Configurações (Settings): `0000D1D2-0000-1000-8000-00805F9B34FB`
  - Característica de Dispositivos (Hardware Devices): `0000D1D3-0000-1000-8000-00805F9B34FB`
  - Característica de Teste de Áudio (Audio Test): `0000D1D4-0000-1000-8000-00805F9B34FB`
- **Exchange MTU:**
  - O app deve invocar `gatt.requestMtu(512)` no callback `onConnectionStateChange` logo após o estado mudar para `BluetoothProfile.STATE_CONNECTED`.
  - Só deve chamar `discoverServices()` após confirmação no callback `onMtuChanged` ou timeout seguro.
  - Com MTU negociado em 512, o limite de payload em leitura simples direta no ATT é de **511 bytes** (MTU − 1), e em escrita direta é de **509 bytes** (MTU − 3). O app executa leituras sequenciais (uma operação GATT por vez) para as características `0000D1D2` e `0000D1D3`.

---

## 5. Permissões e Requisitos de Sistema Android

No arquivo `AndroidManifest.xml`:

```xml
<!-- Para Android 12+ (API 31+) -->
<uses-permission android:name="android.permission.BLUETOOTH_SCAN"
    android:usesPermissionFlags="neverForLocation" />
<uses-permission android:name="android.permission.BLUETOOTH_CONNECT" />

<!-- Para Android 11 e anteriores (API <= 30) -->
<uses-permission android:name="android.permission.BLUETOOTH" android:maxSdkVersion="30" />
<uses-permission android:name="android.permission.BLUETOOTH_ADMIN" android:maxSdkVersion="30" />
<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" android:maxSdkVersion="30" />

<!-- Declaração de Hardware -->
<uses-feature android:name="android.hardware.bluetooth_le" android:required="true" />
```

