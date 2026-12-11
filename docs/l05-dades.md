# L5 · Dades: volums i muntatges

!!! abstract "En 1 minut"
    El sistema de fitxers d'un contenidor és **d'usar i llençar**: quan l'esborres, les dades se'n van. Per guardar
    dades hi ha tres opcions: **volums** (els gestiona Docker; la millor opció), **muntatges d'enllaç** (*bind
    mounts*, una carpeta de l'amfitrió) i **tmpfs** (a la memòria, per a dades temporals). Munta-ho tot de
    **només lectura** (`:ro`) sempre que puguis.

## Els tres tipus

```text
 Amfitrió                                          Contenidor
 /var/lib/docker/volumes/dades/_data  ── volum ──►  /var/lib/postgresql
 /home/alumne/web (carpeta teva)      ── bind  ──►  /usr/share/nginx/html  (ro)
 (memòria RAM)                        ── tmpfs ──►  /tmp
```

| Tipus | Qui el gestiona | Ús típic | Sintaxi |
| --- | --- | --- | --- |
| **Volum** | Docker | Bases de dades, dades de l'aplicació | `-v dades:/ruta` o `--mount type=volume,src=dades,dst=/ruta` |
| **Bind mount** | Tu (una carpeta de l'amfitrió) | Configuració, codi en desenvolupament | `-v /ruta/amfitrio:/ruta:ro` |
| **tmpfs** | El nucli (RAM) | Fitxers temporals, memòria cau | `--tmpfs /tmp` |

## Prova-ho 🟢 · Les dades sobreviuen al contenidor

```bash
docker volume create notes
docker run --rm -v notes:/dades alpine:3.25 sh -c 'echo "Hola $(date)" >> /dades/notes.txt'
docker run --rm -v notes:/dades alpine:3.25 sh -c 'echo "Adeu $(date)" >> /dades/notes.txt'
docker run --rm -v notes:/dades:ro alpine:3.25 cat /dades/notes.txt      # les dues línies hi són
docker volume ls
docker volume inspect notes                                               # on és a l'amfitrió
```

Cada contenidor era nou i es va esborrar (`--rm`), però el volum `notes` conserva les dades.

## Prova-ho 🟢 · Una carpeta teva, en només lectura

```bash
mkdir -p ~/web && echo '<h1>La meva web</h1>' > ~/web/index.html
docker run -d --name web -p 127.0.0.1:8080:8080 \
  -v ~/web:/usr/share/nginx/html:ro \
  nginxinc/nginx-unprivileged:1.30-alpine
curl http://127.0.0.1:8080
echo '<h1>Canviada!</h1>' > ~/web/index.html && curl http://127.0.0.1:8080   # el canvi es veu a l'instant
docker exec web sh -c 'echo hack > /usr/share/nginx/html/index.html'        # Read-only file system ✔
docker rm -f web
```

=== "Ubuntu 26.04"

    Funciona tal com està.

=== "AlmaLinux 10"

    Si has activat SELinux per a Docker (`"selinux-enabled": true`, vegeu la [L9](l09-dimoni-segur.md)), el
    contenidor no pot llegir carpetes del teu directori personal. Afegeix l'opció `z` (carpeta compartida entre
    contenidors) o `Z` (només per a aquest contenidor), que hi posa l'etiqueta SELinux correcta:

    ```bash
    -v ~/web:/usr/share/nginx/html:ro,z
    ```

    **Mai** facis `:z` ni `:Z` sobre carpetes del sistema (`/home`, `/etc`, `/usr`): les reetiquetaria i podries
    deixar el sistema inservible.

!!! danger "🔒 Seguretat: què no has de muntar mai"
    | Muntatge | Per què és perillós |
    | --- | --- |
    | `-v /:/amfitrio` | Accés a tot el sistema de fitxers de l'amfitrió |
    | `-v /var/run/docker.sock:/var/run/docker.sock` | El contenidor controla Docker → és **root a l'amfitrió** |
    | `-v /etc:/etc` | Pot canviar usuaris, contrasenyes, `sudoers`… |
    | `-v /home/usuari:/dades` (escriptura) | Pot llegir claus SSH (`~/.ssh`) i plantar-ne de noves |

    Regla: munta **el mínim**, el més concret possible i **`:ro`** si el contenidor només ha de llegir.

## Còpies de seguretat d'un volum

Un volum és una carpeta: el pots empaquetar amb un contenidor d'usar i llençar.

```bash
# Còpia: el volum en només lectura i la carpeta actual per deixar-hi el .tar.gz
docker run --rm -v notes:/dades:ro -v "$PWD":/copia alpine:3.25 \
  tar czf /copia/notes-$(date +%F).tar.gz -C /dades .

# Restauració en un volum nou
docker volume create notes2
docker run --rm -v notes2:/dades -v "$PWD":/copia:ro alpine:3.25 \
  tar xzf /copia/notes-$(date +%F).tar.gz -C /dades
```

!!! warning "Bases de dades"
    No copiïs la carpeta d'una base de dades **mentre funciona**: la còpia pot quedar inconsistent. Fes un
    bolcat amb l'eina de la base de dades (per exemple
    `docker compose exec db pg_dump -U app app > copia.sql`) o atura-la abans. I recorda la regla **3-2-1**:
    tres còpies, en dos suports, una fora del lloc. **Una còpia que no has restaurat mai no és una còpia.**

## Permisos: el problema més habitual

Amb un usuari sense root dins del contenidor (UID 10001), una carpeta de l'amfitrió que és teva (UID 1000) no
serà escrivible. Solucions, de millor a pitjor:

1. Fes servir un **volum** amb nom: Docker hi copia els permisos de la carpeta de la imatge.
2. Dona la carpeta a l'UID del contenidor: `sudo chown -R 10001:10001 ./dades`.
3. ~~`chmod 777`~~: **mai**. Qualsevol usuari de l'amfitrió podria modificar les dades.

## Endreça

```bash
docker volume rm notes notes2
docker volume prune         # esborra els volums anònims que no fa servir cap contenidor
```

## Errors típics

| Missatge | Causa | Solució |
| --- | --- | --- |
| `Permission denied` en escriure al volum | L'UID del contenidor no és el propietari | Volum amb nom o `chown` a l'UID correcte |
| `Read-only file system` | Has muntat amb `:ro` (o `--read-only`) | És el que volies! Escriu a un volum o a `tmpfs` |
| (AlmaLinux) `Permission denied` encara que els permisos siguin correctes | SELinux bloqueja l'accés | Opció `:z`; mira `sudo ausearch -m avc -ts recent` |
| `volume is in use` en esborrar-lo | Un contenidor (potser aturat) el fa servir | `docker ps -a --filter volume=NOM` |

## Comprova què has après

??? question "Què passa amb les dades escrites dins d'un contenidor sense volum quan l'esborres?"
    Desapareixen amb la capa d'escriptura del contenidor.

??? question "Per què muntar `docker.sock` dins d'un contenidor és tan perillós?"
    Perquè des de dins pot demanar a Docker que creï un contenidor nou amb `/` de l'amfitrió muntat: és accés de
    root a tot el servidor.

??? question "Quan faries servir `tmpfs`?"
    Per a fitxers temporals que no s'han de guardar (o que no han de tocar el disc), sobretot amb `--read-only`.

## Per saber-ne més

- Docker Docs – [Storage overview](https://docs.docker.com/engine/storage/)
- Docker Docs – [Volumes](https://docs.docker.com/engine/storage/volumes/)
- Docker Docs – [Bind mounts](https://docs.docker.com/engine/storage/bind-mounts/)
- Docker Docs – [tmpfs mounts](https://docs.docker.com/engine/storage/tmpfs/)
