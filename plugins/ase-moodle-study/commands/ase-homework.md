---
description: Rezolvă o temă sau un quiz, verificaă faptele, aplică humanizerul și arată rezultatul înainte de trimitere
argument-hint: [assign_id sau quiz_id]
---

Folosește skill-urile `homework-submit` și `humanizer` din serverul/pluginul `ase-moodle`.

1. `assignment_status` / `quiz_attempts` pentru stare și termen. Verifică `drafts_enabled`.
2. Rezolvă complet, cu citări; verifică faptele și valorile înainte de stil.
3. Dacă se cere stil, rulează `humanizer`, arhivează versiunea veche, apoi re-verifică faptele.
4. Arată utilizatorului conținutul exact și ID-ul temei/attempt-ului. Așteaptă aprobare explicită.
5. Trimite doar cu `confirm=true` / `--yes`. Raportează statusul returnat de Moodle.

Nu trimite nimic fără aprobare.
