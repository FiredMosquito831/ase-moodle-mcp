# Autentificare

Pachetul are nevoie de un **token Moodle** (un șir de 32 de caractere). Tokenul e legat de contul tău, nu de folder sau de calculator. Cine îl are poate face lucruri în contul tău, deci se tratează ca o parolă.

Login-ul pe online.ase.ro se face prin **Google** (SSO), o singură dată. Pachetul nu cere și nu salvează niciodată parola Google.

## Cum obții tokenul

### Metoda browser (implicită)

```powershell
ase-moodle login
```

Pașii:

1. Se deschide Edge (sau Chrome, sau Chromium pe Linux) cu un profil dedicat, în `~/.ase-moodle/browser-profile`.
2. Pachetul deschide `launch.php` (fluxul SSO al aplicației Moodle Mobile). Dacă nu ești logat, pagina de login apare și pachetul apasă singur butonul **„Log in with Google”**.
3. În fereastra Google introduci utilizatorul, parola și codul unic. Pachetul nu atinge aceste câmpuri.
4. Moodle redirecționează către `moodlemobile://token=...`, iar pachetul prinde URL-ul și extrage tokenul.
5. Tokenul e verificat cu un apel real și salvat.

Rulările următoare sunt automate, cât timp sesiunea ASE din profilul browserului e valabilă. Nu mai e nevoie de login.

Dacă Playwright nu e instalat, `auto` trece pe metoda `manual` (vezi mai jos; are nevoie de un token obținut de tine).

Dacă nu ai Edge sau Chrome (și mereu pe Linux și macOS), login-ul cere Chromium. Când lipsește, `ase-moodle login` afișează comanda de instalare cu Python-ul mediului în care rulează pachetul (de exemplu `"C:\...\python.exe" -m playwright install chromium`). Rulează exact acea comandă.

### Metoda manual

```powershell
ase-moodle login --method manual
```

Deschide pagina de login, apoi așteaptă în clipboard un token de 32 de caractere. Pe online.ase.ro pagina **Chei de securitate arată doar cheia RSS**, nu și tokenul mobil (Moodle 5.3), deci metoda e utilă doar dacă ai tokenul din alt loc: de exemplu dintr-o aplicație Moodle configurată deja pe acest site, sau de la administratorul platformei.

### Token direct

```powershell
ase-moodle login --token TOKEN
echo TOKEN | ase-moodle login --token-stdin
```

Util pentru scripturi sau dacă ai deja tokenul. Tokenul apare în istoricul shell-ului în cazul `--token`. Preferă `--token-stdin` sau metoda browser.

## Unde se salvează

| Ce | Windows | Linux |
|---|---|---|
| Tokenul | Windows Credential Manager (serviciul `ase-moodle`) | Secret Service (dacă e disponibil), altfel `~/.ase-moodle/config.json` cu `chmod 600` |
| URL-ul Moodle și eticheta sursei | `%USERPROFILE%\.ase-moodle\config.json` | `~/.ase-moodle/config.json` |
| Sesiunea ASE (profilul browserului) | `%USERPROFILE%\.ase-moodle\browser-profile` (ACL doar pentru tine) | `~/.ase-moodle/browser-profile` (`chmod 700`) |

Tokenul nu se afișează niciodată. `auth-status` și `doctor` spun doar de unde a fost citit (`keyring`, `env`, `dotenv`, `file`).

**Migrare:** dacă aveai tokenul în clar în `config.json` (versiuni vechi), la prima citire e mutat automat în Credential Manager, iar fișierul rămâne fără token.

## Parola ASE

Pachetul **nu salvează parola ASE**, nici în Credential Manager, nici în `.env`, nici în fișiere. Te loghezi tu în browser. Sesiunea rămâne în profilul browserului, iar dacă expiră, fereastra se redeschide și te loghezi din nou .

Dacă ai scris parola într-un loc nesigur (chat, fișier, screenshot), schimb-o. Vezi [SECURITATE-PE-INTELES.md](SECURITATE-PE-INTELES.md).

## Verificare

```powershell
ase-moodle auth-status
```

Răspuns valid: `{"logged_in": true, "user": "...", "base_url": "https://online.ase.ro"}`.

## Deconectare și revocare

```powershell
ase-moodle logout                      # șterge tokenul din Credential Manager și config
ase-moodle logout --forget-browser     # și sesiunea ASE din profilul browserului
```

Tokenul mobil creat prin `launch.php` **nu apare** în pagina Chei de securitate pe Moodle 5.3, deci nu poate fi revocat de acolo. Dacă bănuiești că a fost expus:

1. Rulează `ase-moodle logout --forget-browser` (șterge copia locală și sesiunea din profil).
2. Schimbă parola contului Google (închide sesiunile deschise).
3. Cere administratorilor platformei să șteargă tokenul mobil al contului tău (`external_tokens`, serviciul `moodle_mobile_app`).

Schimbarea parolei ASE nu invalidează singură tokenul Moodle.

## Ordinea de citire a tokenului

1. `ASE_MOODLE_TOKEN` din mediu.
2. `ASE_MOODLE_TOKEN` din fișierul `.env` (vezi [CONFIGURATION.md](CONFIGURATION.md)).
3. Credential Manager (sau Secret Service pe Linux).
4. Rezerva din `config.json` (doar dacă keyring nu e disponibil).

## Probleme

Vezi [TROUBLESHOOTING.md](TROUBLESHOOTING.md): login expirat, browser lipsă, clipboard gol, token invalid.
