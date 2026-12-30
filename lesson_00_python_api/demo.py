"""Client HTTP de veille : du JSON reçu à une liste Python."""

import json
from urllib.error import HTTPError
from urllib.request import urlopen

from lesson_00_python_api.fake_api import serveur_local


def lire_articles(base_url: str) -> list[dict[str, str]]:
    # urlopen lève HTTPError pour les réponses 4xx/5xx.
    with urlopen(f"{base_url}/articles", timeout=3) as reponse:
        donnees = json.load(reponse)  # JSON -> dictionnaire/liste Python
    return donnees["articles"]


def main() -> None:
    with serveur_local() as adresse:
        articles = lire_articles(adresse)
        for article in articles:
            print(f"- {article['titre']} ({article['source']})")
        try:
            with urlopen(f"{adresse}/absent", timeout=3):
                pass
        except HTTPError as erreur:
            print(f"Ressource absente : HTTP {erreur.code}")


if __name__ == "__main__":
    main()
