---
description: Afișează sau actualizează profilul local al studentului (preferințe, fără secrete)
argument-hint: [show|set]
---

Folosește skill-ul `student-profile`.

Profilul global e `~/.ase-moodle/profile.json`; cel de proiect e `<proiect>/.ase-moodle/profile.json` și îl suprascrie pe cel global. Citește înainte de sarcini de materiale sau teme.

La `set`: arată exact modificarea JSON propusă și scrie doar după acord. Nu stoca tokenuri, parole, emailuri private, note sau ID-uri de trimiteri. Scriere atomică, cu `.bak`.
