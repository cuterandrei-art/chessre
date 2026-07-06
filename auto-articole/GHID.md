# Ghid pas cu pas (pentru oricine)

Acest ghid te invata sa folosesti programul **fara sa stii sa programezi**.
Dupa instalare, faci totul dintr-o pagina web — inclusiv de pe telefon.

---

## Ce iti trebuie (o singura data)

1. **Un calculator** cu Python 3.10+ (Windows, Mac sau Linux).
   - Verifici scriind in Terminal: `python3 --version`
   - Daca nu ai, descarca de la https://www.python.org/downloads/
2. **O cheie Anthropic** (ca sa scrie articolele):
   - Intra pe https://console.anthropic.com/ → *API Keys* → *Create key*
   - Copiaza cheia (incepe cu `sk-ant-...`). O lipesti la instalare.
3. *(Optional, doar pentru Instagram)* un cont Instagram **Business/Creator** si
   o cheie gratuita de la https://imgbb.com/ (pentru gazduirea imaginilor).

---

## Cum il deschid (un singur fisier)

In folderul `auto-articole` ai **un fisier de pornire**. Il deschizi si gata:

- **Windows:** dublu-click pe **`START-Windows.bat`**
- **Mac:** dublu-click pe **`START-Mac.command`** (in Finder)
- **Linux:** dublu-click pe **`START-Linux.sh`** (sau in Terminal: `bash START-Linux.sh`)

**Prima data** se instaleaza singur (1-2 minute). Dupa aceea porneste in cateva
secunde si se **deschide singur in browser** la `http://localhost:8000`.

De fiecare data cand vrei sa-l folosesti, deschizi **acelasi fisier**.

> **Prima data, in browser:** apasa **⚙ Setari** (sus), lipeste **cheia Anthropic**
> in casuta si apasa **Salveaza**. Gata — nu atingi niciun fisier. Tot de acolo pui
> si cheile de Instagram/imgbb, cand vrei sa postezi.

> **Mac — daca zice „nu poate fi deschis":** click-dreapta pe fisier → *Open* →
> *Open* (o singura data, ca sa-l accepte).

> **Pe telefon:** deschizi `http://IP-UL-CALCULATORULUI:8000` (telefonul pe acelasi
> WiFi; IP-ul il vezi in setarile de retea ale calculatorului).

---

## Pasul 3 — Folosire zilnica (doar clickuri)

In pagina:

1. **➕ Articol nou** → apesi **Genereaza**.
   (Poti scrie un subiect, sau lasi gol si alege singur.)
   Pagina se reincarca singura cat se scrie articolul (~1 minut).
2. Apesi pe titlul articolului ca sa-l **citesti** intreg + imaginea.
3. *(Optional)* **✎ Editeaza** — schimbi titlul, textul, hashtag-urile sau textul
   de pe imagine, apoi **💾 Salveaza**. Imaginea se reface automat. (Dupa editare,
   articolul revine la „draft" si trebuie aprobat din nou.)
4. Daca e bun → **✔ Aproba**. Daca nu → **✖ Respinge**.
5. Dupa aprobare apare butonul **▲ Publica**.

Atat. Nu atingi niciodata linia de comanda dupa pornire.

**Vrei sa gaseasca singur subiectul?** Apasa **🔎 Gaseste subiect de actualitate +
scrie**. AI-ul cauta pe web cele mai importante stiri din ariile tale, alege una si
scrie articolul. Tu doar il aprobi.

---

## Mod complet automat (gaseste + scrie + posteaza singur)

Daca vrei ca totul sa se intample fara tine (subiect + articol + postare), ai
comanda `auto`:

```bash
autoart auto            # gaseste subiect, scrie -> ramane draft (tu aprobi)
autoart auto --publish  # gaseste subiect, scrie SI posteaza automat
```

Pentru postare complet automata, pune in `config.yaml`:
```yaml
autopilot:
  auto_publish: true
```
si programeaza-l (cron sau workflow-ul `.github/workflows/autopilot.yml`).

> ⚠️ **Atentie:** postarea fara aprobare inseamna ca o eroare factuala ajunge
> direct la public. Pentru politica, recomandarea e sa lasi `auto_publish: false`
> si sa aprobi tu (dureaza 10 secunde de pe telefon). Alege modul automat complet
> doar dupa ce ai testat destul si ai incredere in rezultate.

---

## Pasul 4 — Ca sa poti PUBLICA (o singura data)

Publicarea are nevoie de cateva chei. Le pui tot din **⚙ Setari** (in browser),
la fel de simplu ca pe cea de la Anthropic — nu atingi niciun fisier.

### Instagram
- **Instagram — token de acces** si **ID cont Business** — din contul tau de
  dezvoltator Facebook/Instagram (cont Business/Creator legat de o Pagina).
- **imgbb — cheie** — gratuita de la https://imgbb.com/ (pentru imagini).

### Patreon
- Patreon **nu permite postare automata** (nu au buton API pentru asta).
- Programul iti face un fisier gata de lipit in folderul `out/`. Il deschizi,
  copiezi tot, si il lipesti in editorul de postari Patreon. Un singur copy-paste.

> Fara aceste chei, tot poti **genera si aproba** articole — doar publicarea
> automata pe Instagram e blocata pana le pui.

---

## Intrebari frecvente

**Trebuie sa stiu sa programez?** Nu. Doua comenzi la instalare, apoi doar butoane.

**Costa?** Generarea foloseste API-ul Anthropic (platesti per articol, cativa
centi). imgbb si Instagram sunt gratuite.

**De ce cere aprobare?** E politica/actualitate — o eroare factuala nu trebuie sa
ajunga automat la public. Tu confirmi inainte.

**Cum inchid programul?** In Terminal apesi `Ctrl + C`.

**Vreau sa se genereze singur zilnic.** Se poate cu un „cron" — vezi README,
sectiunea *Automatizare*. Tot tu aprobi de pe telefon.

**Ceva nu merge.** Uita-te la mesajul rosu din pagina (spune exact ce lipseste,
de obicei o cheie neintrodusa — o adaugi din ⚙ Setari).

**Unde imi pun cheile?** In pagina **⚙ Setari** din panou. Nu trebuie sa deschizi
niciun fisier si sa scrii cod.
