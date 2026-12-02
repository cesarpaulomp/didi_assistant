# Histórico de Implementações — didi_agent_py

Tabela de rastreabilidade e controle de versão das implementações executadas por agentes autônomos.

| Documento / Caso de Uso | Versão Implementada | Data | Tipo | Observações |
| :--- | :--- | :--- | :--- | :--- |
| `docs/0001-settings.md` (`UC01`) | `1.0.0` | `2026-11-28` | Nova Implementação | Leitura de configurações e dispositivos |
| `docs/0001-settings.md` (`UC02`) | `1.0.0` | `2026-11-28` | Nova Implementação | Aplicação e persistência de configurações |
| `docs/0001-settings.md` (`UC01`) | `1.0.4` | `2026-11-29` | Update/Refatoracao | GET particionado: D2D2 (estado, version, audio.selectedInput/Output) e D2D3 (hardware, teto de 480 bytes UTF-8, truncated) |
| `docs/0001-settings.md` (`UC02`) | `1.0.4` | `2026-11-29` | Update/Refatoracao | POST com bloco unificado `audio.selectedInput`/`audio.selectedOutput`; chaves legadas `audioInput`/`audioOutput` nao sao mais aceitas |
| `docs/0001-settings.md` (`UC02`) | `1.0.4` | `2026-11-30` | Complemento | Aplicacao ALSA: dispositivos padrao gravados em `~/.asoundrc` (escrita atomica, IDs validados, lado nao escolhido vai para `default`) |
| `docs/0001-settings.md` (`UC03`) | `1.0.5` | `2026-11-30` | Nova Implementacao | `Audio Test Characteristic` (D2D4, WRITE+NOTIFY): `play_test_sound`, `stop_test_sound`, saida padrao (P2 `hw:0,0` ou selecionada); reproducao assincrona de `src/assets/alert.mp3`; notifica `playing`, `completed`, `error`; `mpg123` no full-setup |
| `docs/0001-settings.md` (`UC02`) | `1.0.6` | `2026-11-30` | Correcao | Escritas BLE passam a rodar no loop do servidor (nao em thread separada). Corrige `attached to a different loop` ao alterar o nome. Ver `TECH.md` 1.2 |
| `docs/0001-settings.md` (`UC02`) | `1.0.6` | `2026-11-30` | Correcao | Alteracao de `deviceName` nao reinicia mais o GATT/anuncio; atualiza so o alias BlueZ. Evita queda do link e timeout de confirmacao no app |
| `docs/0001-settings.md` (`UC02`) | `1.0.7` | `2026-11-30` | Correcao | Nome do dispositivo volta a ser anunciado: `LocalName` no anuncio LE, re-registrado ao trocar o nome (alias + anuncio; GATT intacto). Requer teste no Pi (bluetoothctl e nRF Connect). Se o BlueZ rejeitar com "Local name already included", reverter este passo |
| `docs/0001-settings.md` (`UC03`) | `1.0.8` | `2026-12-02` | Atualizacao | `alert.mp3` passa a ficar em `src/assets/fx/alert.mp3`; `AlertSoundPlayer` atualizado e coberto por teste de caminho |
| `docs/0000-setup.md` (`UC01`) | `1.0.0` | `2026-11-28` | Nova Implementação | Setup rápido do ambiente Python (`setup.sh`) |
| `docs/0000-setup.md` (`UC02`) | `1.0.0` | `2026-11-28` | Nova Implementação | Setup completo de sistema (`full-setup.sh`) |
| `docs/0001-settings.md` (`UC01`) | `1.0.5` | `2026-11-30` | Update/Refatoração | Default de saída P2 (`hw:0,0`): se `audio_output_device` não persistido, resolve para saída analógica onboard |
| `docs/0001-settings.md` (`UC02`) | `1.0.5` | `2026-11-30` | Update/Refatoração | Nova Característica GATT `0000D1D4` (Audio Test): aceita `play_test_sound`/`stop_test_sound` e notifica `playing`/`completed`/`error` |
| `docs/0001-settings.md` (`UC03`) | `1.0.5` | `2026-11-30` | Nova Especificação | Teste de saída de áudio via BLE: reprodução de `src/assets/alert.mp3` via `0000D1D4`, fallback P2 default |
