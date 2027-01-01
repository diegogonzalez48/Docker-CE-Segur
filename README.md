# Docker CE segur 🐳🔒

**🌐 Web: <https://diegogonzalez48.github.io/Docker-CE-Segur/>**

Apunts per aprendre **Docker CE** pas a pas, d'una manera fàcil i amb exemples que funcionen, amb la
**ciberseguretat** present des de la primera lliçó. Tot sobre sistemes LTS: **Ubuntu 26.04 LTS** i
**AlmaLinux 10**, amb Docker Engine 29 i Docker Compose v5. Material de suport per al CFGS ASIX, perfil de
ciberseguretat (0374, C037, C038 i 0378).

| Bloc | Lliçons |
| --- | --- |
| 1 · Primeres passes | [L0 Què és Docker](docs/l00-que-es.md) · [L1 Instal·lació segura](docs/l01-installacio.md) · [L2 Primers contenidors](docs/l02-primers-contenidors.md) |
| 2 · Construir | [L3 Imatges](docs/l03-imatges.md) · [L4 Dockerfile](docs/l04-dockerfile.md) · [L5 Dades](docs/l05-dades.md) · [L6 Xarxes](docs/l06-xarxes.md) · [L7 Compose](docs/l07-compose.md) |
| 3 · Ciberseguretat | [L8 Contenidors blindats](docs/l08-contenidors-segurs.md) · [L9 Dimoni segur i rootless](docs/l09-dimoni-segur.md) · [L10 Cadena de subministrament](docs/l10-cadena-subministrament.md) · [L11 Auditoria](docs/l11-auditoria.md) |
| 4 · Practica | [Reptes](docs/reptes.md) · [Full de referència](docs/xuleta.md) · [Bibliografia oficial](docs/bibliografia.md) |

## Exemples

La carpeta [`exemples/`](exemples/) conté fitxers llestos per executar: una web sense root, una aplicació Python
amb bones pràctiques, un `compose.yaml` amb proxy, app i PostgreSQL en xarxes separades, un `daemon.json` de
referència i l'script `comprova-contenidor.sh` (semàfor de seguretat). El workflow *Prova els exemples* els
construeix, els engega amb totes les opcions de seguretat i els audita a cada canvi i cada mes.

## Web

El web es genera amb [Zensical](https://zensical.org/) (successor de Material for MkDocs, que llegeix el mateix
`mkdocs.yml`) i es publica a GitHub Pages automàticament amb cada `push` a `main`.

Per activar-ho la primera vegada: **Settings → Pages → Build and deployment → Source: GitHub Actions**.

## Treballar en local

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install --require-hashes -r requirements.txt
zensical serve          # http://127.0.0.1:8000
```

Les pàgines són fitxers Markdown a `docs/`; el menú es defineix a `mkdocs.yml`.

## Manteniment

El web és estàtic: el risc és a la cadena de construcció (Python, Zensical i les actions), no al servidor.
Aquest repositori comparteix la plantilla de manteniment amb MP07, MP08, MP14, C037, C038, 0374, 0371 i 0378.

| Component | Versió fixada | Fi de suport |
| --- | --- | --- |
| Zensical (generador) | 0.1.8 (beta, MIT) | sense data; manté `mkdocs.yml` |
| Python (CI) | 3.14 | 31/10/2030 |
| Runner de GitHub Actions | `ubuntu-26.04` | 29/05/2031 |
| Actions (checkout, setup-python, pages) | fixades per SHA | Node 24: 30/04/2028 |
| Imatges dels exemples | Nginx 1.30 estable, Python 3.14, PostgreSQL 18, Alpine 3.25 | Nginx 1.30: ~abril 2027; Alpine 3.25: 1/11/2028 |

**Automàtic**

- Dependabot obre cada dilluns una PR agrupada si hi ha versions noves (amb 7 dies d'espera), també per a les
  imatges dels exemples dins de la mateixa branca.
- El workflow *Auditoria de seguretat* passa `pip-audit` (PyPI i OSV) a cada *push*, PR i l'1 de cada mes, i revisa els enllaços externs.
- El workflow *Prova els exemples* construeix i engega els exemples l'1 de cada mes.
- Cal tenir actives les alertes de Dependabot i el *secret scanning* amb *push protection* a *Settings → Advanced Security*.

**Revisions manuals**: cada setembre, fusionar les PR pendents, revisar aquesta taula i les versions citades als
apunts (Docker Engine, Compose, CIS Docker Benchmark); quan surti Nginx 1.32 estable (previst cap a l'abril de
2027), canviar `1.30` per `1.32` als exemples i als apunts; abans de l'octubre de 2030, passar a Python 3.15;
abans del maig de 2031, canviar el runner a la següent LTS d'Ubuntu.

### Actualitzar les dependències a mà

```bash
pip install pip-tools
pip-compile --generate-hashes --strip-extras --allow-unsafe -o requirements.txt requirements.in
pip-compile --generate-hashes --strip-extras --allow-unsafe -o .github/audit/requirements.txt .github/audit/requirements.in
```

Autor: Diego González Domínguez.

Els dibuixos són a `docs/assets/images/` i es generen amb `python3 eines/dibuixos/genera.py` (només biblioteca estàndard). No es retoquen a mà.

Contingut: [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ca).
