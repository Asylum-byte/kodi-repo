# Asylum-byte Kodi-Repo (inoffiziell)

Inoffizielles Kodi-Repo mit einem Fix für TMDb Helper 6.22.9 (endloses Laden bei Suche und Filmauswahl).

**Quelle für Kodi:** `https://asylum-byte.github.io/kodi-repo/`

<!-- versionen -->
| Addon | Version | Entwickler |
| --- | --- | --- |
| Asylum-byte Repo (inoffiziell) | 1.0.0 | Asylum-byte |
| TMDb Helper | 6.22.9+fix.1 | jurialmunkey |
| Claude Diagnose | 2.1.0 | Asylum-byte |
| InfoTagger | 0.1.0 | jurialmunkey |
| jurialmunkey common | 0.2.41 | jurialmunkey |
<!-- /versionen -->

- **TMDb Helper:** geändert, [Quellcode](https://github.com/Asylum-byte/plugin.video.themoviedb.helper/tree/community-6.22.9)
- **Claude Diagnose:** eigenes Addon, Testversion. Braucht einen eigenen, kostenpflichtigen API-Schlüssel von Anthropic
- **script.module.jurialmunkey und script.module.infotagger:** unverändert von [jurialmunkey](https://github.com/jurialmunkey)
- **Versionen mit `+fix`:** inoffiziell geändert. Was geändert wurde, steht in der ZIP in `FORK_NOTICE.md`

TMDb Helper und die beiden Module sind von jurialmunkey und stehen unter GPL-3.0-or-later. Er unterstützt diese Version nicht. Bitte Probleme damit nicht bei ihm melden.

## Neue Version veröffentlichen

ZIP in `packages/` hochladen. Eine GitHub Action baut das Repo neu und entfernt die alte Version.
