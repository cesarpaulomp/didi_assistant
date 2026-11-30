# Historico de Implementacoes (HIST.md)

Este arquivo registra o historico e a rastreabilidade das implementacoes de casos de uso realizadas pelos agentes autonomos no projeto didi_app.

| Documento / Caso de Uso | Versao Implementada | Data | Tipo |
| :--- | :--- | :--- | :--- |
| `docs/0001-ble-scan-connect.md` (`UC01`) | `1.0.0` | `2026-11-23` | Nova Implementacao |
| `docs/0001-ble-scan-connect.md` (`UC02`) | `1.0.0` | `2026-11-23` | Nova Implementacao |
| `docs/0001-ble-scan-connect.md` (`UC03`) | `1.0.0` | `2026-11-23` | Nova Implementacao |
| `docs/0002-device-configuration.md` (`UC01`) | `1.0.0` | `2026-11-23` | Nova Implementacao |
| `docs/0002-device-configuration.md` (`UC02`) | `1.0.0` | `2026-11-23` | Nova Implementacao |
| `docs/0002-device-configuration.md` (`UC03`) | `1.0.0` | `2026-11-23` | Nova Implementacao |
| `docs/0002-device-configuration.md` (`UC04`) | `1.0.0` | `2026-11-23` | Nova Implementacao |
| `docs/0001-ble-scan-connect.md` (`UC00`) | `1.0.1` | `2026-11-23` | Update/Refatoracao |
| `docs/0001-ble-scan-connect.md` (`UC01`) | `1.0.1` | `2026-11-23` | Update/Refatoracao |
| `docs/0001-ble-scan-connect.md` (`UC02`) | `1.0.1` | `2026-11-23` | Update/Refatoracao |
| `docs/0001-ble-scan-connect.md` (`UC03`) | `1.0.1` | `2026-11-23` | Update/Refatoracao |
| `docs/0002-device-configuration.md` (`UC01`) | `1.0.1` | `2026-11-23` | Update/Refatoracao |
| `docs/0002-device-configuration.md` (`UC02`) | `1.0.1` | `2026-11-23` | Update/Refatoracao |
| `docs/0002-device-configuration.md` (`UC03`) | `1.0.1` | `2026-11-23` | Update/Refatoracao |
| `docs/0002-device-configuration.md` (`UC04`) | `1.0.1` | `2026-11-23` | Update/Refatoracao |
| `docs/0001-ble-scan-connect.md` (`UC00`) | `1.0.2` | `2026-11-23` | Update/Refatoracao |
| `docs/0001-ble-scan-connect.md` (`UC01`) | `1.0.2` | `2026-11-23` | Update/Refatoracao |
| `docs/0001-ble-scan-connect.md` (`UC02`) | `1.0.2` | `2026-11-23` | Update/Refatoracao |
| `docs/0001-ble-scan-connect.md` (`UC03`) | `1.0.2` | `2026-11-23` | Update/Refatoracao |
| `docs/0002-device-configuration.md` (`UC01`) | `1.0.2` | `2026-11-23` | Update/Refatoracao |
| `docs/0002-device-configuration.md` (`UC02`) | `1.0.2` | `2026-11-23` | Update/Refatoracao |
| `docs/0002-device-configuration.md` (`UC03`) | `1.0.2` | `2026-11-23` | Update/Refatoracao |
| `docs/0002-device-configuration.md` (`UC04`) | `1.0.2` | `2026-11-23` | Update/Refatoracao |
| `docs/0001-ble-scan-connect.md` (`UC03`) | `1.0.2` | `2026-11-28` | Nova Implementacao (correcao: a entrada de 2026-11-23 nao correspondia ao codigo) |
| `docs/0002-device-configuration.md` (`UC01`) | `1.0.2` | `2026-11-28` | Nova Implementacao (correcao: a entrada de 2026-11-23 nao correspondia ao codigo) |
| `docs/0002-device-configuration.md` (`UC02`) | `1.0.2` | `2026-11-28` | Nova Implementacao (correcao: a entrada de 2026-11-23 nao correspondia ao codigo) |
| `docs/0002-device-configuration.md` (`UC03`) | `1.0.2` | `2026-11-28` | Nova Implementacao (correcao: a entrada de 2026-11-23 nao correspondia ao codigo) |
| `docs/0001-ble-scan-connect.md` (`UC01`) | `1.0.3` | `2026-11-29` | Update/Refatoracao | Gate de permissoes: justificativa, pedido de permissao, "Abrir Configuracoes do App" (negada permanentemente), ativacao de Bluetooth e GPS (API <= 30), BLE nao suportado; scan inicia automaticamente ao liberar |
| `docs/0002-device-configuration.md` (`UC01`) | `1.0.5` | `2026-11-29` | Update/Refatoracao | GET particionado: leitura sequencial de D2D2 (estado) e D2D3 (hardware), catalogo local por versao, bloqueio por versao incompativel, seletores de idioma/voz/audio |
| `docs/0002-device-configuration.md` (`UC04`) | `1.0.5` | `2026-11-30` | Complemento | Reenvio automatico do POST apos reconexao ao mesmo assistente (payload pendente guardado na navegacao); testes Robolectric para `WifiScanner` e `BleScanner` |
| `docs/0002-device-configuration.md` (`UC04`) | `1.0.5` | `2026-11-29` | Update/Refatoracao | POST com bloco unificado `audio.selectedInput`/`audio.selectedOutput` (chaves legadas removidas) |
| `docs/0002-device-configuration.md` (`UC04`) | `1.0.2` | `2026-11-28` | Nova Implementacao (correcao: a entrada de 2026-11-23 nao correspondia ao codigo) |
