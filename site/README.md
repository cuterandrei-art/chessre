# Specialiști în Sănătate Mentală — site ONG

Site static (HTML/CSS/JS, fără dependențe de build) pentru un ONG dedicat
sănătății mentale și promovării bunelor practici.

## Structură

```
site/
├── index.html      # pagina principală (o singură pagină, cu secțiuni)
├── styles.css      # stiluri, paleta violet din siglă
├── script.js       # meniu mobil, contoare animate, reveal, validare formular
├── assets/
│   └── logo.jpg    # sigla organizației
└── README.md
```

## Rulare locală

Nu necesită build. Deschide `index.html` în browser sau pornește un server static:

```bash
cd site
python3 -m http.server 8000
# apoi deschide http://localhost:8000
```

## Secțiuni

- **Bară de urgență** — numere de criză (112, TelVerde Antisuicid) vizibile permanent
- **Hero** — mesaj principal și apeluri la acțiune
- **Statistici** — indicatori de impact (contoare animate)
- **Despre noi** — misiune și viziune
- **Ce facem** — programele organizației
- **Bune practici** — principiile de lucru
- **Resurse** — ajutor rapid, informare, găsirea unui specialist
- **Echipă** — membrii organizației
- **Contact** — formular (demo front-end) și date de contact

## Personalizare

- **Texte / nume echipă / date de contact:** editează `index.html`.
- **Culori:** variabilele din `:root` în `styles.css`.
- **Formular:** momentan validează și afișează un mesaj de confirmare pe front-end.
  Pentru trimitere reală, conectează `script.js` la un serviciu (Formspree, un
  endpoint propriu etc.) sau înlocuiește cu un `action` de tip `mailto`.

> Notă: cifrele din secțiunea de statistici și membrii echipei sunt exemple
> (placeholder) — înlocuiește-le cu datele reale ale organizației.
