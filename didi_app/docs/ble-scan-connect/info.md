# Informações Gerais: Entrada do App, Descoberta e Conexão Bluetooth LE (BLE)

- **ID do Documento:** `ble-scan-connect/info`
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

## 2. Índice de Casos de Uso

- [`uc-000.md`](./uc-000.md): Inicialização do Aplicativo e Ponto de Entrada (Home / MainActivity)
- [`uc-001.md`](./uc-001.md): Solicitação e Validação de Permissões de Bluetooth e Localização
- [`uc-002.md`](./uc-002.md): Escaneamento e Descoberta de Assistentes Didi (Tela Home)
- [`uc-003.md`](./uc-003.md): Conexão GATT e Transição para Configurações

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
