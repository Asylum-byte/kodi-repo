# Asylum-byte Kodi-Repo (inoffiziell)

Inoffizielles Kodi-Repo mit einem Fix für TMDb Helper 6.22.9 (endloses Laden bei Suche und Filmauswahl).

**Quelle für Kodi:** `https://asylum-byte.github.io/kodi-repo/`

| Addon | Version | Herkunft |
| --- | --- | --- |
| TMDb Helper | 6.22.9+fix.1 | geändert, [Quellcode](https://github.com/Asylum-byte/plugin.video.themoviedb.helper/tree/community-6.22.9) |
| Claude Diagnose | 1.0.1 | eigenes Addon, Testversion. Braucht einen eigenen, kostenpflichtigen API-Schlüssel von Anthropic |
| script.module.jurialmunkey | 0.2.41 | unverändert von [jurialmunkey](https://github.com/jurialmunkey/script.module.jurialmunkey) |
| script.module.infotagger | 0.1.0 | unverändert von [jurialmunkey](https://github.com/jurialmunkey/script.module.infotagger) |

TMDb Helper und die beiden Module sind von jurialmunkey und stehen unter GPL-3.0-or-later. Er unterstützt diese Version nicht. Bitte Probleme damit nicht bei ihm melden.

## Neue Version veröffentlichen

1. ZIP in `packages/` legen und die alte löschen
2. `python3 tools/build_repo.py` ausführen
3. Änderungen hochladen
