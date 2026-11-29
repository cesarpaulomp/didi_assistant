# Projeto Didi App — Aplicativo Android de Configuração e Controle

- **Projeto:** `didi_app`
- **Versão:** `1.0.1`
- **Data da Versão:** 2026-11-29
- **Status:** Aprovado

---

## 1. Visão Geral e Objetivo
O **`didi_app`** é o aplicativo móvel nativo para Android (Kotlin + Jetpack Compose) responsável pelo pareamento inicial, configuração de rede e parametrização do assistente de voz IoT **`didi_agent`** (Raspberry Pi 3).

Como o `didi_agent` não possui interface visual nem monitor (headless), o `didi_app` é a interface visual primária de configuração do usuário via **Bluetooth Low Energy (BLE)**.

---

## 2. Responsabilidades Principais
1. **Descoberta e Pareamento BLE:** Escanear e conectar-se ao serviço GATT do Didi (UUID `0000D1D1-0000-1000-8000-00805F9B34FB`).
2. **Descoberta de Wi-Fi:** O próprio smartphone escaneia as redes Wi-Fi disponíveis e permite ao usuário selecionar o SSID e digitar a senha para enviar ao assistente.
3. **Leitura Particionada de Configurações (GET):** Obter do Didi o estado atual via leituras sequenciais particionadas abaixo do teto ATT (511 bytes):
   - *Settings Characteristic (`0000D1D2`)* para estado ativo e versão.
   - *Hardware Devices Characteristic (`0000D1D3`)* para microfones e saídas de áudio ALSA.
4. **Resolução Local de Catálogos:** Determinar idiomas e vozes estáticas localmente via catálogo do app correspondente à versão reportada.
5. **Envio Atômico de Configurações (POST):** Enviar todas as opções selecionadas pelo usuário de uma só vez (abaixo do teto ATT de 509 bytes) para serem persistidas no SQLite do Didi.

---

## 3. Stack Tecnológica
- **Linguagem:** Kotlin.
- **UI:** Jetpack Compose + Material Design 3.
- **Comunicação:** Android BLE (GATT Client) com Coroutines e StateFlow.
- **Testes:** JUnit 5, MockK, Coroutines Test (com meta obrigatória de 100% de cobertura).
