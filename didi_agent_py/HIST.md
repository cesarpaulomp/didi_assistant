# Histórico de Implementações — didi_agent_py

Tabela de rastreabilidade e controle de versão das implementações executadas por agentes autônomos.

| Documento / Caso de Uso | Versão Implementada | Data | Tipo | Observações |
| :--- | :--- | :--- | :--- | :--- |
| `docs/0001-settings.md` (`UC01`) | `1.0.0` | `2026-11-28` | Nova Implementação | Leitura de configurações e dispositivos |
| `docs/0001-settings.md` (`UC02`) | `1.0.0` | `2026-11-28` | Nova Implementação | Aplicação e persistência de configurações |
| `docs/0001-settings.md` (`UC01`) | `1.0.4` | `2026-11-29` | Update/Refatoracao | GET particionado: D2D2 (estado, version, audio.selectedInput/Output) e D2D3 (hardware, teto de 480 bytes UTF-8, truncated) |
| `docs/0001-settings.md` (`UC02`) | `1.0.4` | `2026-11-29` | Update/Refatoracao | POST com bloco unificado `audio.selectedInput`/`audio.selectedOutput`; chaves legadas `audioInput`/`audioOutput` nao sao mais aceitas |
| `docs/0001-settings.md` (`UC02`) | `1.0.4` | `2026-11-30` | Complemento | Aplicacao ALSA: dispositivos padrao gravados em `~/.asoundrc` (escrita atomica, IDs validados, lado nao escolhido vai para `default`) |
| `docs/0000-setup.md` (`UC01`) | `1.0.0` | `2026-11-28` | Nova Implementação | Setup rápido do ambiente Python (`setup.sh`) |
| `docs/0000-setup.md` (`UC02`) | `1.0.0` | `2026-11-28` | Nova Implementação | Setup completo de sistema (`full-setup.sh`) |
