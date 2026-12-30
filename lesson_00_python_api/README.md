# Leçon 00 — Python et une API HTTP locale

**Objectif :** récupérer les titres d'une fausse API de veille tech, sans compte, sans clé et sans Internet. Prérequis : Python 3.11+, savoir lancer une commande dans un terminal. Durée indicative : 20 min.

Depuis la **racine du dépôt** (après installation du `pyproject.toml` racine par `uv sync`) :

```bash
uv sync
uv run python -m lesson_00_python_api.demo
uv run pytest lesson_00_python_api/test_demo.py
```

La démo démarre un serveur sur `127.0.0.1` avec un port libre, le contacte puis l'arrête. Les articles sont **inventés**, pas des actualités réelles. En cas de port local interdit par votre environnement, les tests HTTP ne peuvent pas fonctionner.

## Repères

- Une **API** est une interface permettant à deux programmes d'échanger. Ici, le client demande `GET /articles` au serveur local.
- **HTTP** transporte la requête et la réponse ; son **statut** `200` signifie succès, `404` signifie que la ressource demandée n'existe pas. `urllib` transforme ici le 404 en exception `HTTPError`.
- **JSON** est le format du corps de réponse (`{"articles": [...]}`) ; `json.load` le transforme en dictionnaire Python contenant une liste de dictionnaires. JSON ≠ HTTP : on peut avoir un corps JSON même avec un statut 404.
- Dans `demo.py`, la boucle `for`, les accès `article["titre"]`, la fonction `lire_articles` et le bloc `try/except` sont les bases Python utilisées. Le `with` ferme la réponse HTTP et arrête le serveur en fin de démo.
- **Secret d'API** : une vraie API peut exiger une clé. Ne jamais l'écrire en dur dans un fichier versionné ; la lire depuis une variable d'environnement (`os.environ["NOM_DE_LA_CLE"]`) et ne pas l'imprimer. Cette fausse API n'en exige aucune.

## À faire

1. Avant d'exécuter, prédisez combien de lignes d'articles la boucle va afficher. Vérifiez avec la démo.
2. Dans `fake_api.py`, ajoutez un troisième article et faites évoluer le test `test_articles_json`. Pourquoi ce test échoue-t-il avant la mise à jour ?
3. Modifiez le chemin `/articles` en `/absent` dans `lire_articles` : quelle exception obtenez-vous et quel statut porte-t-elle ? Rétablissez ensuite le chemin.
4. Question sans code : une réponse `404` contenant du JSON est-elle un succès ? Expliquez la différence entre le statut et le corps.

**Suite :** [Leçon 01 — premier agent](../lesson_01_first_agent/README.md).

**Sources officielles :** [Python — urllib.request](https://docs.python.org/3/library/urllib.request.html), [Python — json](https://docs.python.org/3/library/json.html), [MDN — codes HTTP](https://developer.mozilla.org/fr/docs/Web/HTTP/Reference/Status), [Python — os.environ](https://docs.python.org/3/library/os.html#os.environ).
