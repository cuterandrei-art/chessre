# auto-articole

Program automat care **scrie articole de politica si relatii internationale**
(in romana si engleza) cu Claude si le pregateste pentru publicare pe **Patreon**
si **Instagram** — cu un pas obligatoriu de **aprobare umana** inainte de postare.

> Fluxul e intentionat: `generare → revizuire → aprobare → publicare`.
> Pentru continut politic, aprobarea umana e plasa de siguranta impotriva
> erorilor factuale care ar ajunge direct la public.

## Ce face

- Genereaza un articol complet (titlu, corp, rezumat, hashtag-uri, surse) pe un
  subiect de actualitate, in limbile configurate.
- Optional cauta pe web inainte de a scrie, ca sa ancoreze textul in actualitate.
- Creeaza automat un **card de imagine** pentru Instagram (local, cu Pillow).
- Salveaza fiecare articol ca **draft** si il publica doar dupa aprobare.

## Instalare

```bash
cd auto-articole
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # completeaza cheile
cp config.example.yaml config.yaml   # ajusteaza temele/limbile
```

Ai nevoie de o cheie `ANTHROPIC_API_KEY` (de la console.anthropic.com) ca sa
generezi articole. Cheile de publicare (Instagram/Patreon) sunt necesare doar la
pasul de `publish`.

## Utilizare

```bash
# din folderul auto-articole, cu src in PYTHONPATH:
export PYTHONPATH=src

python -m autoart.cli generate                 # subiect aleator din config
python -m autoart.cli generate --topic "Alegerile din Republica Moldova"

python -m autoart.cli list                     # vezi toate draft-urile
python -m autoart.cli show <id>                # citeste articolul complet
python -m autoart.cli approve <id>             # il aprobi
python -m autoart.cli publish <id>             # il publici (doar daca e aprobat)
```

## Cum functioneaza publicarea

### Instagram (functional prin Graph API)
Foloseste **Instagram Graph API**, deci ai nevoie de:
- un cont Instagram **Business** sau **Creator**, legat de o Pagina de Facebook;
- un token de acces cu `instagram_content_publish`;
- ID-ul contului IG Business.

Instagram **nu accepta upload de fisier** — imaginea trebuie sa fie la un **URL
public** (https). Genereaza cardul local, urca-l undeva public (S3, GitHub Pages,
un server static) si seteaza `PUBLIC_IMAGE_BASE_URL` in `.env`. Publisher-ul
construieste apoi URL-ul din numele fisierului.

### Patreon (export, nu API)
Patreon **nu are un endpoint public stabil pentru crearea de postari** (API-ul
lor v2 e in principal read-only). De aceea publisher-ul de Patreon genereaza un
**export markdown gata de lipit** in `out/`, pe care il pui in editorul Patreon
cu un copy-paste. Daca ai `PATREON_ACCESS_TOKEN`, tokenul e validat pentru
citire. Cand Patreon deschide un endpoint de creare, se completeaza doar functia
`_try_api_post` din `publishers/patreon.py`, fara alte modificari.

## Structura

```
src/autoart/
  config.py         incarcare config.yaml + .env
  models.py         Article, Draft, statusuri
  storage.py        persistenta draft-urilor (JSON in data/)
  generator.py      generarea cu Claude (streaming + web search)
  imagegen.py       cardul de imagine (Pillow)
  review.py         aprobare / respingere
  cli.py            comenzile din linia de comanda
  publishers/       instagram.py, patreon.py
tests/              teste care nu ating API-ul
```

## Automatizare pe program (optional)

Fluxul cere aprobare, deci "complet automat" nu e recomandat pentru politica.
Un tipar sigur: un cron care ruleaza `generate` zilnic (produce draft-uri), iar
tu aprobi si publici de pe telefon. Exemplu de cron care genereaza dimineata:

```cron
0 8 * * *  cd /cale/auto-articole && PYTHONPATH=src .venv/bin/python -m autoart.cli generate
```

## Note de responsabilitate

- **Verifica faptele** inainte sa aprobi — modelul poate gresi cifre/atribuiri.
- Respecta **Termenii** Instagram si Patreon (rate limits, dezvaluirea ca e
  continut asistat de AI acolo unde platformele o cer).
- Pastreaza echilibrul editorial pe subiecte disputate.

## Teste

```bash
PYTHONPATH=src python -m pytest -q
```
