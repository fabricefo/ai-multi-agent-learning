"""Tests sans Internet : le serveur tourne dans le même processus."""

from urllib.error import HTTPError
from urllib.request import urlopen

import pytest

from lesson_00_python_api.demo import lire_articles
from lesson_00_python_api.fake_api import serveur_local


def test_articles_json() -> None:
    with serveur_local() as adresse:
        articles = lire_articles(adresse)
    assert len(articles) == 2
    assert articles[0]["titre"] == "Python pour la veille"
    assert articles[1]["theme"] == "web"


def test_statut_404() -> None:
    with serveur_local() as adresse:
        with pytest.raises(HTTPError) as capture:
            urlopen(f"{adresse}/absent", timeout=3)
    assert capture.value.code == 404
