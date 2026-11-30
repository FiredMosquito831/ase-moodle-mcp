---
description: Sincronizează materialele Moodle în structura de foldere, add-only, cu verificare SHA-256
argument-hint: [materie sau --year N --sem N]
---

Folosește skill-ul `materials-sync` din serverul/pluginul `ase-moodle`.

1. Verifică autentificarea cu `auth_status` (CLI: `ase-moodle auth-status`); dacă lipsește, `moodle_login`.
2. Descarcă în scratch cu `download_materials` (CLI: `ase-moodle download ... --out <scratch>`), nu direct în folderul final.
3. Compară după nume **și** dimensiune; verifică SHA-256 după fiecare copiere.
4. Copiază doar fișierele noi (`add-only`). Conflictele rămân neatinse și se raportează.
5. Arhievează metadatele înlocuite în `_vechi/<data>/` înainte de scriere.
6. Raportează `CONFIRMAT / NEVERIFICAT / NEFĂCUT`, numerele și hash-urile. Nu șterge nimic.
