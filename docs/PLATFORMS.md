# Platforme: Claude Code, Codex, opencode, Antigravity

Fiecare platformă are un adaptor izolat, cu comenzile și evidența proprii. Modelul și regulile comune sunt în [HARNESSES.md](HARNESSES.md). Aici e ce face fiecare și unde ajung fișierele.

`ase-moodle install` configurează pluginul sau serverul MCP în fiecare CLI, folosind mecanismul lui nativ. Aici e ce face fiecare și unde ajung fișierele.

## Scopuri

| Scop | Unde e disponibil | Opțiune |
|---|---|---|
| `global` (implicit) | în toate folderele, pentru contul tău | `--scope global` |
| `local` / `project` | doar în folderul proiectului (`project` e alias) | `--scope local --project-dir DIR` (recomandat) |

**Mod (`--mode`):** `auto` (implicit) folosește pluginul acolo unde există (Claude Code, Codex, Antigravity) și doar serverul MCP pe opencode/opencode2. `plugin` forțează pluginul; `mcp` adaugă doar serverul MCP, fără skill-uri. `uninstall` curăță ambele mecanisme, oricum ai instalat.

**Skill-uri (`--preset` / `--skills`):** șapte skill-uri sunt incluse: `ase-moodle`, `materials-sync`, `study-pack`, `homework-submit`, `study-method`, `student-profile` și `humanizer` (MIT, vendored). Preseturi: `full` (implicit, toate), `core`, `study`, `skills-only` (fără MCP), `humanizer-only`. Pentru altă combinație: `--skills materials-sync,study-pack --no-mcp`; se creează un bundle local în `~/.ase-moodle/state/bundles/`.

Folderul proiectului este `--project-dir`. Dacă nu-l dai, este folderul de unde rulezi comanda. Exemplu: rulezi `ase-moodle install claude --scope project` din `D:\Projects2\Facultate`, iar configurarea ajunge în `D:\Projects2\Facultate\.claude\settings.json`, nu într-un subfolder.

**Subfoldere:** scope-ul de proiect nu se aplică în subfoldere. Pornește clientul din folderul exact unde ai instalat. Dacă vrei serverul în toate subfolderele, folosește scope global (`ase-moodle install` fără `--scope`). Detalii pe client: [MCP.md](MCP.md#conectarea-clienților).

Schimbarea de scop curăță celălalt scop. Motivul: două servere cu același nume se dublează. Dacă instalezi pe proiect, scot instalarea globală a acelui CLI, și invers.

| Platformă | Global | Project |
|---|---|---|
| Claude Code | plugin + marketplace, scope `user` | plugin + marketplace, scope `local` (în `.claude/settings.json` din folder) |
| Codex | plugin + marketplace (în `~/.codex`) | doar serverul MCP, în `.codex/config.toml` din folder |
| opencode | `~/.config/opencode/opencode.json` (`mcp.<nume>`) + skill-uri în `~/.config/opencode/skills/` | `opencode.json` + `.opencode/skills/` în folder |
| opencode2 | `~/.config/opencode/opencode.json` (`mcp.servers.<nume>`) + aceleași skill-uri | `opencode.json` + `.opencode/skills/` în folder |
| Antigravity | doar global (`agy`) | nu are: comanda e sărită cu un mesaj |

## Claude Code

**Ce instalează:** marketplace-ul `ase-moodle-marketplace` și pluginul `ase-moodle` (cu serverul MCP, skill-ul și comenzile `/ase-login`, `/ase-deadlines`, `/ase-download`).

**Instalare:**

```powershell
ase-moodle install claude                              # global, preset full (toate skill-urile)
ase-moodle install claude --scope local                 # recomandat: doar folderul curent
ase-moodle install claude --mode mcp --scope global     # doar serverul MCP, fără skill-uri
ase-moodle install claude --preset study --scope local  # fără humanizer

npx -y ase-moodle-mcp install claude --scope local      # direct, fără instalare globală
```

Manual, în Claude Code:

```text
/plugin marketplace add FiredMosquito831/ase-moodle-mcp
/plugin install ase-moodle@ase-moodle-marketplace
```

**Verificare:** `claude plugin list` arată `ase-moodle@ase-moodle-marketplace` (mod plugin). `claude mcp list` arată serverul `plugin:ase-moodle:ase-moodle` sau `ase-moodle` (mod `mcp`) cu statusul `Connected`.

**După instalare sau update:** repornește Claude Code. Configurarea nouă intră în vigoare abia la repornire.

**Dezinstalare:** `ase-moodle uninstall claude` (scoate pluginul **și** serverul adăugat direct). Sau `npx -y ase-moodle-mcp uninstall claude --scope project`.

## Codex

**Ce instalează:**
- global: marketplace-ul și pluginul, în `~/.codex`. Pluginul aduce serverul MCP și skill-ul.
- project: doar serverul MCP, în `.codex/config.toml` din folder. Pluginul nu se instalează pe proiect, pentru că Codex ține marketplace-urile global.

**Instalare:**

```powershell
ase-moodle install codex                               # global, plugin (mod auto)
ase-moodle install codex --scope project               # doar folderul curent, MCP în .codex/config.toml
ase-moodle install codex --mode mcp                     # doar `codex mcp add ase-moodle`, global

npx -y ase-moodle-mcp install codex --scope project
```

Manual:

```text
codex plugin marketplace add FiredMosquito831/ase-moodle-mcp
codex plugin add ase-moodle@ase-moodle-marketplace
```

**Important pentru proiect:** Codex cere să marchezi folderul ca proiect de încredere, prima dată când îl deschizi. Fără asta, `.codex/config.toml` nu se încarcă.

**Verificare:** `codex plugin list` arată `ase-moodle@ase-moodle-marketplace  installed, enabled` (global). Pentru proiect, verifică că `.codex/config.toml` conține `[mcp_servers.ase-moodle]`.

**Dezinstalare:** `ase-moodle uninstall codex` (plugin, server MCP global și blocul din proiect). Sau `npx -y ase-moodle-mcp uninstall codex --scope all`.

## opencode

**Ce instalează:**
- global: `mcp.ase-moodle` și `instructions` (calea către skill) în `~/.config/opencode/opencode.json`. Skill-ul e copiat în `~/.config/opencode/ase-moodle/SKILL.md`.
- project: `mcp.ase-moodle` în `opencode.json` din folder. Fără `instructions`, pentru că serverul MCP își trimite singur descrierea.

Fișierul existent e păstrat: instalatorul adaugă doar cheia `ase-moodle` și face copie `.bak` înainte de scriere. Dacă fișierul nu e JSON valid, instalatorul se oprește și nu-l modifică.

**Instalare:**

```powershell
ase-moodle install opencode                            # global
ase-moodle install opencode --scope local               # doar folderul curent
npx -y ase-moodle-mcp install opencode --scope local
```

`--mode plugin` e refuzat: OpenCode 1 nu are pluginuri pentru acest server.

Skill-urile selectate se copiază în `~/.config/opencode/skills/<nume>/SKILL.md` (global) sau `<proiect>/.opencode/skills/<nume>/SKILL.md` (local), iar configul primește o intrare în `skills`. Instalatorul nu șterge alte skill-uri.

**Verificare:** `opencode mcp list` arată `ase-moodle connected`; skill-urile apar în folderul `skills/`.

**Notă:** `opencode.json` de proiect conține calea Python a calculatorului unde ai instalat. Dacă comiți fișierul, alt calculator nu-l va putea porni. Adaugă-l în `.gitignore` dacă nu vrei să-l distribui.

**Dezinstalare:** `ase-moodle uninstall opencode` (sau `npx -y ase-moodle-mcp uninstall opencode`).

## OpenCode 2 (`opencode2`)

**Ce instalează:** serverul MCP în `mcp.servers.ase-moodle` din `~/.config/opencode/opencode.json` (global) sau din `<proiect>/opencode.json` (proiect). Nu atinge `mcp.ase-moodle` folosit de OpenCode 1, deci ambele versiuni pot rămâne instalate simultan în același fișier.

**Instalare:**

```powershell
ase-moodle install opencode2                           # global
ase-moodle install opencode2 --scope local              # doar folderul curent
npx -y ase-moodle-mcp install opencode2 --scope local
```

Ca și la OpenCode 1, fișierul existent e păstrat, se face copie `.bak`, iar JSON-ul invalid nu e modificat.

**Verificare:** `opencode2 debug config` arată cheia `mcp.servers.ase-moodle`; `opencode2 mcp list` arată serverul (după repornire).

**Dezinstalare:** `ase-moodle uninstall opencode2` — scoate doar `mcp.servers.ase-moodle`; celelalte servere și intrarea OpenCode 1 rămân.

## Google Antigravity (`agy`)

**Ce instalează:** serverul MCP (`agy mcp add ase-moodle`) și pluginul cu skill-ul (`agy plugin install`).

**Doar global.** Antigravity nu are instalare pe proiect. Cu `--scope project`, comanda o sare și întoarce un mesaj explicit.

```powershell
ase-moodle install antigravity                         # MCP + toate skill-urile
ase-moodle install antigravity --preset core            # MCP + skill-ul de bază
ase-moodle install antigravity --mode mcp               # doar `agy mcp add`
npx -y ase-moodle-mcp install antigravity
```

**Sursa pluginului:** dacă marketplace-ul e un clone local, pluginul vine din el. Dacă e `owner/repo`, instalatorul clonează repo-ul în `~/.ase-moodle/repo` (și face `git pull` la fiecare rulare).

**Verificare:** `agy mcp list` arată `ase-moodle` cu statusul `enabled`. `agy plugin list` arată importul pluginului.

**Dezinstalare:** `ase-moodle uninstall antigravity` (serverul MCP și pluginul). Sau `npx -y ase-moodle-mcp uninstall antigravity`.

## Fișiere atinse

| Platformă | Global | Project |
|---|---|---|
| Claude Code | gestionat de `claude plugin` (scope `user`) | `<proiect>/.claude/settings.json` (gestionat de `claude plugin`) |
| Codex | gestionat de `codex plugin` (în `~/.codex`) și `~/.codex/config.toml` (curățat) | `<proiect>/.codex/config.toml` |
| opencode | `~/.config/opencode/opencode.json` (`mcp.<nume>`, + `.bak`), `~/.config/opencode/ase-moodle/SKILL.md` | `<proiect>/opencode.json` (+ `.bak`) |
| opencode2 | `~/.config/opencode/opencode.json` (`mcp.servers.<nume>`, + `.bak`) | `<proiect>/opencode.json` (+ `.bak`) |
| Antigravity | gestionat de `agy` | — |
| Toate | token în Credential Manager sau în `~/.ase-moodle/config.json` | — |

Instalatorul nu modifică alte servere MCP din aceste fișiere.

## Linux și macOS

Calea de configurare pentru opencode (`~/.config/opencode`) și Codex (`~/.codex`) e aceeași pe Linux. Logica de instalare din pachet e testată pe Linux (suita de teste rulează în WSL Ubuntu 24.04 și în CI).

Nu am verificat încă pe Linux comenzile reale ale CLI-urilor (`claude`, `codex`, `opencode`, `agy`). Dacă ai un calculator Linux cu ele instalate, rulează `ase-moodle doctor` și spune-mi ce iese.

macOS nu e testat.

## Repornire și update

- Claude Code: repornește după `install` sau `update`.
- Codex, opencode, Antigravity: repornește clientul dacă nu vezi serverul.
- Procesele MCP vechi rămân pornite până le închizi. `ase-moodle doctor` le numără.

## Verificare generală

```powershell
ase-moodle doctor
```

Pentru fiecare platformă vezi `instalat`, `skipped` (nu e instalat sau CLI-ul lipsește) sau `error`.
