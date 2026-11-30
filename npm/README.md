# ase-moodle-mcp

Server MCP, CLI și plugin pentru Moodle BL@ASE (online.ase.ro). Dă agenților AI (Claude Code, Codex, opencode, Google Antigravity) acces la cursuri, materiale, teme, forumuri, note, quizuri, notificări și termene.

**In English:** an MCP server, CLI and plugin for the BL@ASE Moodle account (online.ase.ro). This npm package is a launcher. The code is in the Python package `ase-moodle`, which the install script installs for you through pipx.

## Instalare

Ai nevoie de Node.js 18+ și Python 3.10+. Git e recomandat.

```bash
npm install -g ase-moodle-mcp
ase-moodle login
ase-moodle install
ase-moodle doctor
```

Instalarea pune și pachetul Python, prin pipx. La prima instalare durează câteva minute, iar npm nu afișează progresul. Ca să-l vezi, rulează `npm install -g --foreground-scripts ase-moodle-mcp`.

**Fără instalare globală:**

```bash
npx ase-moodle-mcp auth-status
```

Dacă pachetul Python nu s-a instalat, după ce rezolvi cauza rulează `npm rebuild -g ase-moodle-mcp`. Pașii complet: [INSTALL.md](https://github.com/FiredMosquito831/ase-moodle-mcp/blob/main/docs/INSTALL.md).

## Comenzi

| Comandă | Ce face |
|---|---|
| `ase-moodle login` | te loghezi în Moodle în browser, cu Google (o singură dată) |
| `ase-moodle auth-status` | verifică dacă ești logat |
| `ase-moodle install` | adaugă pluginul sau serverul MCP în toate CLI-urile |
| `ase-moodle uninstall` | scoate pluginul și/sau serverul MCP |
| `ase-moodle doctor` | verifică instalarea și arată ce lipsește |
| `ase-moodle courses --year 3 --sem 1 --tip CURS` | cursurile unui an și semestru, pe tip |
| `ase-moodle deadlines --days 14` | termenele din următoarele 14 zile |
| `ase-moodle download --year 1 --sem 1 --out <folder>` | materialele unui an și semestru |

### Binare pentru configurare

Pachetul adaugă patru binare scurte, ca să nu scrii comanda completă:

| Binar | Echivalent |
|---|---|
| `ase-moodle-install <target> ...` | `ase-moodle install <target> ...` |
| `ase-moodle-uninstall <target> ...` | `ase-moodle uninstall <target> ...` |
| `ase-moodle-update <target> ...` | `ase-moodle update <target> ...` |
| `ase-moodle-doctor` | `ase-moodle doctor` |

Targete: `claude`, `codex`, `opencode`, `opencode2`, `antigravity`, `all`.

### Skill-uri, preseturi și scope

**Selectare unu câte unu:** `--items mcp,ase-moodle,materials-sync,humanizer`. `--items` înlocuiește presetul;fiecare nume e un element distinct (serverul MCP sau un skill).

Toate cele șapte skill-uri sunt incluse implicit (`--preset full`): `ase-moodle`, `materials-sync`, `study-pack`, `homework-submit`, `study-method`, `student-profile`, `humanizer`. Preseturi: `core`, `study`, `skills-only` (fără MCP), `humanizer-only`. Combinații arbitrare: `--skills materials-sync,study-pack --no-mcp`. Scope implicit: `global`; recomandat: `--scope local` (alias: `project`). Profilul studentului: `npx -y ase-moodle-mcp profile show`.

### Instalare directă prin npx (fără `npm install -g`)

```bash
# Claude Code: plugin în folderul proiectului
npx -y ase-moodle-mcp install claude --scope project

# Claude Code: doar serverul MCP, global
npx -y ase-moodle-mcp install claude --mode mcp --scope global

# Codex: server MCP în .codex/config.toml din folder
npx -y ase-moodle-mcp install codex --scope project

# opencode 1 și opencode 2 (același fișier opencode.json, chei diferite)
npx -y ase-moodle-mcp install opencode --scope project
npx -y ase-moodle-mcp install opencode2 --scope global

# Antigravity (doar global)
npx -y ase-moodle-mcp install antigravity --mode mcp

# Toate, verificare, înlăturare
npx -y ase-moodle-mcp install all --scope project
npx -y ase-moodle-mcp doctor
npx -y ase-moodle-mcp uninstall all --scope all
```

**Scope:** `global` (implicit) sau `project` (cu `--project-dir DIR`). **Mod:** `auto` (implicit: plugin acolo unde există, MCP pe opencode/opencode2), `plugin` sau `mcp` (doar serverul). `uninstall` curăță ambele mecanisme, indiferent cum ai instalat. `opencode2` scrie `mcp.servers.ase-moodle`; `opencode` scrie `mcp.ase-moodle`, deci nu se suprascriu.

Detalii complete per platformă: [PLATFORMS.md](https://github.com/FiredMosquito831/ase-moodle-mcp/blob/main/docs/PLATFORMS.md).

Dacă pachetul Python lipsește, launcherul îl instalează automat (prin pipx sau `pip --user`). Setează `ASE_MOODLE_NO_AUTO_INSTALL=1` ca să primești eroare în schimb.

Lista completă, cu toate opțiunile: [USAGE.md](https://github.com/FiredMosquito831/ase-moodle-mcp/blob/main/docs/USAGE.md).

Pachetul are două binare:

- `ase-moodle` rulează CLI-ul.
- `ase-moodle-mcp` fără argumente pornește serverul MCP, pe care îl pornesc clienții. Cu argumente rulează CLI-ul, la fel ca `ase-moodle`.

`npx ase-moodle-mcp <comandă>` rulează CLI-ul fără instalare globală.

## Configurare MCP

În orice client care citește `mcpServers`:

```json
{
  "mcpServers": {
    "ase-moodle": {
      "command": "ase-moodle-mcp"
    }
  }
}
```

Cu `ase-moodle install` configurația se scrie singură pentru fiecare client. Detalii: [MCP.md](https://github.com/FiredMosquito831/ase-moodle-mcp/blob/main/docs/MCP.md).

## Dezinstalare

```bash
ase-moodle uninstall                  # scoate pluginul din toate CLI-urile
ase-moodle logout --forget-browser    # șterge tokenul și sesiunea din browser
npm uninstall -g ase-moodle-mcp       # scoate launcherul
pipx uninstall ase-moodle             # scoate pachetul Python
```

`npm uninstall` șterge doar launcherul. Pachetul Python îl șterge pipx (sau `python -m pip uninstall ase-moodle`, dacă l-ai instalat cu pip). Pașii complet: [INSTALL.md, Dezinstalare](https://github.com/FiredMosquito831/ase-moodle-mcp/blob/main/docs/INSTALL.md#dezinstalare).

## Actualizare

```bash
npm install -g ase-moodle-mcp@latest
pipx install --force git+https://github.com/FiredMosquito831/ase-moodle-mcp.git
ase-moodle update
```

Scriptul npm nu actualizează pachetul Python dacă e deja instalat, deci îl actualizezi separat, ca mai sus.

## Probleme

Erori frecvente și soluții: [TROUBLESHOOTING.md](https://github.com/FiredMosquito831/ase-moodle-mcp/blob/main/docs/TROUBLESHOOTING.md).

## Site, cod și licență

- Site: https://ase-moodle-mcp.danubelabs.net/
- Cod: https://github.com/FiredMosquito831/ase-moodle-mcp
- Cod sub Apache License 2.0. Autor: FiredMosquito831.
- Derivat din [ase-moodle-mcp](https://github.com/FiredMosquito831/ase-moodle-mcp), © FiredMosquito831; vezi [NOTICE](https://github.com/FiredMosquito831/ase-moodle-mcp/blob/main/NOTICE).
