# L4 · El Dockerfile

!!! abstract "En 1 minut"
    Un **Dockerfile** és la recepta d'una imatge: parteix d'una imatge base (`FROM`), hi copia coses (`COPY`), hi
    executa ordres (`RUN`) i diu què s'ha d'engegar (`CMD`). Les quatre regles d'or de seguretat:
    **base petita i fixada · usuari sense root · cap secret dins · només el que cal**.

## Les instruccions que faràs servir sempre

| Instrucció | Per a què | Exemple |
| --- | --- | --- |
| `FROM` | Imatge de partida | `FROM python:3.14-slim` |
| `WORKDIR` | Directori de treball (el crea si no existeix) | `WORKDIR /app` |
| `COPY` | Copia fitxers del teu projecte a la imatge | `COPY app.py .` |
| `RUN` | Executa una ordre **mentre es construeix** | `RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates` |
| `ENV` | Variable d'entorn (no hi posis secrets!) | `ENV PORT=8000` |
| `USER` | Usuari amb què s'executarà tot el que ve després | `USER app:app` |
| `EXPOSE` | Documenta el port (no el publica) | `EXPOSE 8000` |
| `HEALTHCHECK` | Com saber si l'aplicació està bé | `HEALTHCHECK CMD wget -q -O /dev/null http://127.0.0.1:8080/` |
| `CMD` | Ordre per defecte en engegar el contenidor | `CMD ["python", "app.py"]` |
| `LABEL` | Metadades (autor, versió, origen) | `LABEL org.opencontainers.image.source=…` |

!!! tip "`COPY` sí, `ADD` no"
    `ADD` també descomprimeix fitxers i baixa URL: massa màgia i un risc (pots baixar coses sense verificar-les).
    Fes servir `COPY`, i si has de baixar alguna cosa, fes-ho amb `RUN` i comprova'n el resum `sha256`.

## Prova-ho 🟢 · Exemple 01: una web sense root

Fitxers a [`exemples/01-hola-web`](https://github.com/diegogonzalez48/Docker-CE-Segur/tree/main/exemples/01-hola-web):

```dockerfile title="Dockerfile"
# (1)!
FROM nginxinc/nginx-unprivileged:1.30-alpine

LABEL org.opencontainers.image.title="hola-web" \
      org.opencontainers.image.source="https://github.com/diegogonzalez48/Docker-CE-Segur"

# (2)!
COPY index.html /usr/share/nginx/html/index.html

# (3)!
USER 101

EXPOSE 8080

# (4)!
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD wget -q -O /dev/null http://127.0.0.1:8080/ || exit 1
```

1. Base oficial d'Nginx que ja s'executa com a usuari `nginx` (101) i escolta al port 8080 (els ports
   inferiors a 1024 necessiten privilegis).
2. Només copiem un fitxer. Queda propietat de root: l'usuari `nginx` el pot llegir però **no modificar**.
3. Ho deixem explícit encara que la base ja ho faci: si algú canvia la base, no passarem a root sense voler.
4. Docker marcarà el contenidor com a `healthy` o `unhealthy`.

```bash
git clone https://github.com/diegogonzalez48/Docker-CE-Segur.git
cd Docker-CE-Segur/exemples/01-hola-web
docker build -t hola-web:1.0 .
docker run -d --name hola -p 127.0.0.1:8081:8080 hola-web:1.0
curl http://127.0.0.1:8081
docker ps                       # al cap de poc, STATUS diu (healthy)
docker exec hola id             # uid=101(nginx)
```

## Prova-ho 🟢 · Exemple 02: una aplicació Python ben feta

```dockerfile title="exemples/02-app-python/Dockerfile"
FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

# (1)!
RUN groupadd --system --gid 10001 app \
 && useradd --system --uid 10001 --gid app --no-create-home --shell /usr/sbin/nologin app

WORKDIR /app
# (2)!
COPY app.py .
# (3)!
USER app:app
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/salut', timeout=3)"]

# (4)!
CMD ["python", "app.py"]
```

1. Un usuari de sistema amb **UID fix** (10001): així els permisos dels volums són previsibles.
2. El codi és de root: l'aplicació no es pot reescriure a si mateixa si algú la compromet.
3. Tot el que s'executa d'aquí endavant, incloent-hi el contenidor, va sense root.
4. Forma *exec* (JSON): Python és el procés 1 i rep el senyal de `docker stop` per acabar net.

I el fitxer **`.dockerignore`**, que evita enviar al constructor el que no ha d'entrar a la imatge:

```text title="exemples/02-app-python/.dockerignore"
.git
.env
*.env
secrets/
*.key
*.pem
__pycache__/
.venv/
```

```bash
cd ../02-app-python
docker build -t app:1.0 .
docker run --rm -d --name app -p 127.0.0.1:8000:8000 app:1.0
curl http://127.0.0.1:8000/          # {"missatge": "...", "uid": 10001}
docker rm -f app
```

## Com treballa la memòria cau de capes

Cada instrucció crea una **capa**. Si una capa no canvia, Docker la reutilitza i la construcció vola. Per això
l'ordre importa:

```dockerfile
# ✔ Bé: les dependències (canvien poc) abans que el codi (canvia sovint)
COPY requirements.txt .
RUN pip install --no-cache-dir --require-hashes -r requirements.txt
COPY . .
```

## Construcció en dues etapes (*multi-stage*)

Compiles en una imatge gran amb totes les eines i **copies només el resultat** a una imatge mínima:

```dockerfile
# Etapa 1: compilar (té el compilador de Go, ~300 MB)
FROM golang:1.27-alpine AS build
WORKDIR /src
COPY main.go .
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /hola main.go

# Etapa 2: executar (imatge buida + el binari, pocs MB)
FROM scratch
COPY --from=build /hola /hola
USER 65532:65532
ENTRYPOINT ["/hola"]
```

La imatge final no té shell, ni gestor de paquets, ni compilador: un atacant que hi entri no té res per treballar.

## Secrets durant la construcció

!!! danger "🔒 Seguretat: un secret dins d'una imatge hi és per sempre"
    Encara que en una capa posterior facis `RUN rm clau.txt`, la clau continua a la capa anterior i qualsevol que
    tingui la imatge la pot extreure amb `docker save`. Mai facis:

    ```dockerfile
    ENV API_TOKEN=abc123          # es veu amb docker inspect
    COPY .env /app/.env           # queda dins la imatge
    ARG PASSWORD                  # queda a l'historial de la imatge
    ```

    Si en necessites un **per construir** (per exemple, un testimoni per baixar d'un repositori privat), fes
    servir un secret de BuildKit, que no es desa a cap capa:

    ```dockerfile
    RUN --mount=type=secret,id=token \
        TOKEN="$(cat /run/secrets/token)" && ./descarrega.sh
    ```

    ```bash
    docker build --secret id=token,src=$HOME/.token -t app:1.0 .
    ```

## Llista de comprovació del Dockerfile segur

- [ ] `FROM` amb imatge oficial/verificada, variant petita i versió concreta (a producció, amb digest).
- [ ] `USER` amb un usuari sense privilegis (UID ≥ 10000 és una convenció habitual).
- [ ] Cap secret a `ENV`, `ARG`, `COPY` ni a l'historial; `.dockerignore` present.
- [ ] `apt-get install --no-install-recommends` i neteja de memòria cau al mateix `RUN`.
- [ ] `COPY` en lloc d'`ADD`.
- [ ] `CMD`/`ENTRYPOINT` en forma JSON.
- [ ] `HEALTHCHECK` definit.
- [ ] Construcció *multi-stage* si cal compilar.
- [ ] Construeix amb `--pull` per tenir sempre la base amb els darrers pedaços.

Pots comprovar molts d'aquests punts automàticament amb `docker build --check .` (avisos de bones pràctiques de
BuildKit) i amb [Hadolint](https://github.com/hadolint/hadolint).

## Errors típics

| Missatge | Causa | Solució |
| --- | --- | --- |
| `permission denied` en escriure dins del contenidor | Amb `USER` sense root no pots escriure a directoris de root | Escriu a `/tmp` o a un volum amb el propietari correcte |
| `COPY failed: file not found in build context` | El fitxer és fora de la carpeta de construcció o al `.dockerignore` | Revisa el camí i el `.dockerignore` |
| La imatge pesa centenars de MB | Base completa o eines de compilació a la imatge final | Variant `-slim` o *multi-stage* |
| `docker stop` triga 10 s | `CMD` en forma *shell*: el procés no rep `SIGTERM` | Forma JSON: `CMD ["python", "app.py"]` |

## Comprova què has après

??? question "Per què el codi copiat ha de ser propietat de root si l'app s'executa amb un altre usuari?"
    Perquè l'aplicació (i un atacant que la controli) el pugui llegir però no modificar-lo.

??? question "Si esborres un fitxer secret en un `RUN` posterior, desapareix de la imatge?"
    No. Continua a la capa on es va copiar. Cal fer servir `RUN --mount=type=secret` o no copiar-lo mai.

??? question "Què aporta una construcció *multi-stage*?"
    Una imatge final petita, sense eines de compilació ni fitxers intermedis: menys mida i menys superfície
    d'atac.

## Per saber-ne més

- Docker Docs – [Dockerfile reference](https://docs.docker.com/reference/dockerfile/)
- Docker Docs – [Building best practices](https://docs.docker.com/build/building/best-practices/)
- Docker Docs – [Multi-stage builds](https://docs.docker.com/build/building/multi-stage/)
- Docker Docs – [Build secrets](https://docs.docker.com/build/building/secrets/)
- Docker Docs – [Build checks](https://docs.docker.com/build/checks/)
