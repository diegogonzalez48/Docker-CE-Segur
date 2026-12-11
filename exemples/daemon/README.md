# Configuració segura del dimoni (`/etc/docker/daemon.json`)

| Opció | Què fa | Per què (CIS Docker Benchmark) |
| --- | --- | --- |
| `live-restore` | Els contenidors continuen en marxa si el dimoni es reinicia o s'actualitza | Disponibilitat |
| `no-new-privileges` | Cap procés d'un contenidor pot guanyar privilegis (binaris setuid…) | Limita l'escalada de privilegis |
| `icc: false` | A la xarxa `bridge` per defecte, els contenidors no es parlen entre ells | Aïllament; fes servir xarxes pròpies |
| `userland-proxy: false` | Els ports publicats es gestionen amb regles del nucli, no amb un procés `docker-proxy` | Menys superfície d'atac |
| `log-driver: local` + `log-opts` | Registres comprimits amb rotació (10 MB × 3) | Evita omplir el disc (denegació de servei) |

## Aplicar-la

```bash
sudo install -m 644 daemon.json /etc/docker/daemon.json
sudo dockerd --validate --config-file /etc/docker/daemon.json   # comprova la sintaxi abans de reiniciar
sudo systemctl restart docker
docker info --format '{{json .SecurityOptions}}'
```

**AlmaLinux 10**: afegeix `"selinux-enabled": true` perquè els contenidors quedin confinats per SELinux
(cal el paquet `container-selinux`, que s'instal·la com a dependència de `docker-ce`).

**Aïllament per espais de noms d'usuari** (`"userns-remap": "default"`): vegeu la lliçó L9 abans d'activar-lo,
perquè canvia la propietat de les imatges i els volums existents.
