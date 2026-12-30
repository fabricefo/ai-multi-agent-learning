"""Une fausse API locale : aucune clé ni connexion Internet nécessaire."""

from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from typing import Iterator
import json


ARTICLES = [
    {"titre": "Python pour la veille", "source": "Journal fictif", "theme": "python"},
    {"titre": "Comprendre HTTP", "source": "Journal fictif", "theme": "web"},
]


class VeilleHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/articles":
            status, payload = 200, {"articles": ARTICLES}
        else:
            status, payload = 404, {"erreur": "Ressource introuvable"}
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        pass  # Évite le bruit dans la démo et les tests.


@contextmanager
def serveur_local() -> Iterator[str]:
    # Le port 0 demande au système un port libre ; le serveur n'écoute que localhost.
    serveur = ThreadingHTTPServer(("127.0.0.1", 0), VeilleHandler)
    tache = Thread(target=serveur.serve_forever, daemon=True)
    tache.start()
    try:
        yield f"http://127.0.0.1:{serveur.server_port}"
    finally:
        serveur.shutdown()
        serveur.server_close()
        tache.join()
