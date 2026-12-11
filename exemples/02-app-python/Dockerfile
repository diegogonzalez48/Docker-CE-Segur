# Exemple 02 · Aplicació Python amb bones pràctiques de seguretat.

# 1) Imatge base petita i amb versió concreta (Python 3.14, suport fins a l'octubre de 2030).
FROM python:3.14-slim

# 2) Python no escriu fitxers .pyc (el sistema de fitxers serà de només lectura)
#    i mostra els missatges a l'instant als registres.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

# 3) Un usuari sense privilegis, amb UID fix i sense shell d'inici de sessió.
RUN groupadd --system --gid 10001 app \
 && useradd --system --uid 10001 --gid app --no-create-home --shell /usr/sbin/nologin app

WORKDIR /app

# 4) El codi és de root i només de lectura per a l'usuari app: si algú entra a l'app, no pot modificar-la.
COPY app.py .

# 5) A partir d'aquí, tot s'executa sense root.
USER app:app

EXPOSE 8000

# 6) Comprovació de salut sense eines extra (curl no és a la imatge).
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/salut', timeout=3)"]

# 7) Forma "exec" (JSON): el procés rep bé els senyals de docker stop.
CMD ["python", "app.py"]
