"""Exemple 02 · Una aplicació web mínima, només amb la biblioteca estàndard de Python.

Rutes:
  /        → missatge de benvinguda
  /salut   → estat de l'aplicació en JSON (i si arriba a la base de dades, si n'hi ha)
"""

import json
import os
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "8000"))
DB_HOST = os.environ.get("DB_HOST", "")  # buit = sense base de dades
DB_PORT = int(os.environ.get("DB_PORT", "5432"))


def db_reachable() -> bool | None:
    """Prova una connexió TCP a la base de dades (None si no n'hi ha cap configurada)."""
    if not DB_HOST:
        return None
    try:
        with socket.create_connection((DB_HOST, DB_PORT), timeout=2):
            return True
    except OSError:
        return False


class Handler(BaseHTTPRequestHandler):
    server_version = "app"  # no anunciem versions (menys informació per a un atacant)
    sys_version = ""

    def _send(self, code: int, body: dict) -> None:
        data = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:  # noqa: N802 (nom fixat per http.server)
        if self.path == "/":
            self._send(200, {"missatge": "Hola des d'un contenidor sense root!", "uid": os.getuid()})
        elif self.path == "/salut":
            db = db_reachable()
            ok = db is not False
            self._send(200 if ok else 503, {"estat": "ok" if ok else "error", "db": db})
        else:
            self._send(404, {"error": "no trobat"})


if __name__ == "__main__":
    print(f"Escoltant al port {PORT} amb l'UID {os.getuid()}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
