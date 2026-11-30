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
| `docs/0001-ble-scan-connect.md` (`UC03`) | `1.0.4` | `2026-11-30` | Update/Refatoracao | `Audio Test Characteristic` (D2D4) torna-se obrigatoria na validacao de servicos |
| `docs/0001-ble-scan-connect.md` (`UC01`) | `1.0.3` | `2026-11-29` | Update/Refatoracao | Gate de permissoes: justificativa, pedido de permissao, "Abrir Configuracoes do App" (negada permanentemente), ativacao de Bluetooth e GPS (API <= 30), BLE nao suportado; scan inicia automaticamente ao liberar |
| `docs/0002-device-configuration.md` (`UC01`) | `1.0.5` | `2026-11-29` | Update/Refatoracao | GET particionado: leitura sequencial de D2D2 (estado) e D2D3 (hardware), catalogo local por versao, bloqueio por versao incompativel, seletores de idioma/voz/audio |
| `docs/0002-device-configuration.md` (`UC05`) | `1.0.6` | `2026-11-30` | Nova Implementacao | Botao "Testar Saida de Audio" na secao de hardware; escreve `play_test_sound` em D2D4 com `outputDevice` (ou `hw:0,0`); se inscreve para `playing`/`completed`/`error`; `isTestingAudio`; timeout de 5s; erro e desconexao abortam |
| `docs/0002-device-configuration.md` (`UC04`) | `1.0.5` | `2026-11-30` | Complemento | Reenvio automatico do POST apos reconexao ao mesmo assistente (payload pendente guardado na navegacao); testes Robolectric para `WifiScanner` e `BleScanner` |
| `docs/0002-device-configuration.md` (`UC04`) | `1.0.5` | `2026-11-29` | Update/Refatoracao | POST com bloco unificado `audio.selectedInput`/`audio.selectedOutput` (chaves legadas removidas) |
| `docs/0002-device-configuration.md` (`UC04`) | `1.0.2` | `2026-11-28` | Nova Implementacao (correcao: a entrada de 2026-11-23 nao correspondia ao codigo) |
| `docs/0001-ble-scan-connect.md` (`UC03`) | `1.0.4` | `2026-11-30` | Update/Refatoração | Validação de conexão agora inclui `0000D1D4` (Audio Test Characteristic) como obrigatória |
| `docs/0002-device-configuration.md` (`UC01`) | `1.0.6` | `2026-11-30` | Update/Refatoração | P2 default: `selectedAudioOutput null` → pré-seleciona `hw:0,0`; UX: Dropdown de saída exibe P2 como padrão |
| `docs/0002-device-configuration.md` (`UC05`) | `1.0.6` | `2026-11-30` | Nova Especificação | Botão "Testar Saída de Áudio" no Card 5: dispara `play_test_sound` em `0000D1D4`, exibe estado `isTestingAudio`, Snackbar de resultado |
