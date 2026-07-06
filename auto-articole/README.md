# auto-articole

Program automat care **scrie articole de politica si relatii internationale**
(in romana si engleza) cu Claude si le pregateste pentru publicare pe **Patreon**
si **Instagram** — cu un pas obligatoriu de **aprobare umana** inainte de postare.

> Fluxul e intentionat: `generare → revizuire → aprobare → publicare`.
> Pentru continut politic, aprobarea umana e plasa de siguranta impotriva
> erorilor factuale care ar ajunge direct la public.

## 🚀 Cel mai usor mod (fara programare)

Nu stii sa programezi? Vezi **[GHID.md](GHID.md)**. Un singur fisier de pornire —
la prima rulare instaleaza singur, apoi doar porneste:

- **Windows:** dublu-click pe `START-Windows.bat`
- **Mac:** dublu-click pe `START-Mac.command`
- **Linux:** `bash START-Linux.sh`

Panoul se **deschide singur in browser**. Cheile le pui direct din pagina
**⚙ Setari** (fara sa atingi niciun fisier). Apoi faci totul din pagina web (si de
pe telefon): **Genereaza**, **citesti**, **✎ editezi**, **Aprobi**, **Publici**.

## Ce face

- **Gaseste singur subiecte de actualitate** (cauta pe web temele importante).
- Genereaza un articol complet (titlu, corp, rezumat, hashtag-uri, surse) pe un
  subiect de actualitate, in limbile configurate.
- Cauta pe web inainte de a scrie, ca sa ancoreze textul in actualitate.
- Evita repetarea subiectelor recente (istoric automat).
- Creeaza automat un **card de imagine** pentru Instagram.
- **Panou web** ca sa aprobi/publici de pe telefon.
- **Gazduire automata** a imaginilor (imgbb / S3) pentru Instagram.
- **Generare in lot** pe program (cron / GitHub Actions).

## Instalare

```bash
cd auto-articole
python -m venv .venv && source .venv/bin/activate
pip install -e ".[web]"          # instaleaza pachetul + dashboard
# (sau, minimal:  pip install -r requirements.txt)
cp .env.example .env             # completeaza cheile
cp config.example.yaml config.yaml
```

Ai nevoie de `ANTHROPIC_API_KEY` (de la console.anthropic.com) pentru generare.
Cheile de publicare (Instagram / hosting) sunt necesare doar la pasul `publish`.

## Utilizare

Dupa `pip install -e .`, ai comenzile `autoart` si `autoart-web`:

```bash
autoart generate                       # subiect aleator din config
autoart generate --topic "Alegeri Moldova"
autoart auto                           # AI-ul GASESTE singur subiectul + scrie
autoart auto --publish                 # gaseste, scrie SI posteaza automat
autoart batch                          # genereaza in lot (pentru cron)
autoart list                           # vezi draft-urile
autoart show <id>                      # citeste articolul complet
autoart approve <id>                   # il aprobi
autoart publish <id>                   # il publici (doar daca e aprobat)

autoart-web                            # porneste panoul de aprobare (mobil)
```

(Fara instalare editabila: `PYTHONPATH=src python -m autoart.cli <comanda>`.)

## Panoul de aprobare (mobil)

`autoart-web` porneste un mic server web (implicit pe `:8000`). De pe telefon vezi
lista de draft-uri, citesti articolul + imaginea si apesi **Aproba / Respinge /
Publica**. Seteaza `DASHBOARD_PASSWORD` in `.env` pentru o parola simpla daca il
expui in retea.

## Publicarea

### Instagram (functional prin Graph API)
Ai nevoie de: cont Instagram **Business/Creator** legat de o Pagina Facebook, un
token cu `instagram_content_publish`, si `IG_BUSINESS_ACCOUNT_ID`.

Instagram cere ca imaginea sa fie la un **URL public**. Programul o urca automat
in functie de `image_host.provider` din `config.yaml`:
- `imgbb` — gazduire **gratuita**, ai nevoie doar de `IMGBB_API_KEY` in `.env`;
- `s3` — bucket S3 public (`pip install -e ".[s3]"` + credentiale AWS + `S3_BUCKET`);
- `local` — o urci tu manual si pui adresa in `PUBLIC_IMAGE_BASE_URL`.

### Patreon (export, nu API)
Patreon **nu are un endpoint public stabil pentru crearea de postari**. Publisher-ul
genereaza un **export markdown gata de lipit** in `out/`, pe care il pui in editorul
Patreon cu un copy-paste. Cand Patreon deschide un endpoint de creare, se completeaza
doar functia respectiva din `publishers/patreon.py`.

## Mod complet automat (autopilot)

`autoart auto` face lantul: **gaseste subiect de actualitate → scrie → (optional)
posteaza**. Fara `--publish` ramane draft (tu aprobi). Cu `--publish` posteaza
automat, dar doar daca ai pus in `config.yaml`:

```yaml
autopilot:
  auto_publish: true   # posteaza fara aprobare umana (risc — vezi mai jos)
```

Pentru rulare programata exista `.github/workflows/autopilot.yml` (declansare
manuala sau cron). ⚠️ Postarea fara ochi uman inseamna ca o eroare factuala ajunge
direct la public — pentru politica, recomandarea e sa lasi `auto_publish: false`.

## Automatizare pe program

Tipar sigur: un cron genereaza draft-uri, tu le aprobi de pe telefon.

**Cron local:**
```cron
0 8 * * *  cd /cale/auto-articole && .venv/bin/autoart batch
```

**GitHub Actions:** `.github/workflows/daily-generate.yml` ruleaza `autoart batch`
zilnic si comite draft-urile. Adauga secretul `ANTHROPIC_API_KEY` in repo. (Devine
activ cand `auto-articole/` e propriul repo.) `.github/workflows/ci.yml` ruleaza
testele la fiecare push.

## Structura

```
src/autoart/
  config.py         config.yaml + .env
  models.py         Article, Draft, statusuri
  storage.py        persistenta draft-urilor (JSON in data/)
  history.py        istoric subiecte (evita repetitia)
  generator.py      generarea cu Claude (streaming + web search)
  imagegen.py       cardul de imagine (Pillow)
  imagehost.py      urcare imagine la URL public (imgbb/s3/local)
  service.py        operatii de nivel inalt (create/publish)
  scheduler.py      generare in lot pentru cron
  review.py         aprobare / respingere
  cli.py            comenzile din linia de comanda
  web/              panoul de aprobare (Flask)
  publishers/       instagram.py, patreon.py
tests/              teste care nu ating API-ul
```

## Note de responsabilitate

- **Verifica faptele** inainte sa aprobi — modelul poate gresi cifre/atribuiri.
- Respecta **Termenii** Instagram si Patreon (rate limits, dezvaluirea continutului
  AI acolo unde platformele o cer — vezi `disclosure` in config).
- Pastreaza echilibrul editorial pe subiecte disputate.

## Teste

```bash
make test        # sau: PYTHONPATH=src python -m pytest -q
```
