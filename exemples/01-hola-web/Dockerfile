# Exemple 01 · Una web estàtica servida per Nginx SENSE root.
#
# Imatge base: la variant "unprivileged" d'Nginx (usuari 101, port 8080).
# Etiqueta concreta (branca estable 1.30), mai "latest".
# A producció, fixa-la també pel digest:  FROM nginxinc/nginx-unprivileged:1.30-alpine@sha256:...
FROM nginxinc/nginx-unprivileged:1.30-alpine

# Metadades útils per a l'inventari (OCI).
LABEL org.opencontainers.image.title="hola-web" \
      org.opencontainers.image.source="https://github.com/diegogonzalez48/Docker-CE-Segur"

# Només copiem el que cal. Els fitxers queden de root i són de només lectura per a nginx (101).
COPY index.html /usr/share/nginx/html/index.html

# Ja som l'usuari 101 (nginx) a la imatge base; ho deixem explícit.
USER 101

EXPOSE 8080

# Docker comprova cada 30 s que la web respon.
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD wget -q -O /dev/null http://127.0.0.1:8080/ || exit 1
