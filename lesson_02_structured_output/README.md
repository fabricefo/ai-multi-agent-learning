# Leçon 02 — Une sortie structurée et validée

**Objectif :** produire une fiche de veille avec des champs précis, puis rejeter une priorité invalide. Prérequis : [leçon 01](../lesson_01_first_agent/README.md), notions de classe, dictionnaire et exception ; dépendances racine `pydantic-ai` et `pytest`. Durée indicative : 20 min.

Depuis la **racine du dépôt** :

```bash
uv sync
uv run python -m lesson_02_structured_output.demo
uv run pytest lesson_02_structured_output/test_demo.py
```

La démo reste **hors ligne** : `TestModel(custom_output_args=...)` fournit une fiche prédéfinie, sans lire d'article ni raisonner sur la question. Elle ne contient aucune vraie source d'actualité.

## De la réponse texte à un contrat

Dans la leçon 01, `resultat.output` était une chaîne. Ici, `FicheVeille(BaseModel)` décrit trois champs : `titre` et `source` non vides, `priorite` entière entre 1 et 5. `Agent(..., output_type=FicheVeille)` demande une sortie conforme à cette classe ; `resultat.output` est une instance de `FicheVeille`. `model_dump()` la retransforme en dictionnaire Python.

`model_validate()` vérifie aussi un dictionnaire sans lancer d'agent : une priorité `9` provoque `ValidationError`. `strict=True` interdit notamment de convertir silencieusement la chaîne `"3"` en entier ; `extra="forbid"` refuse les champs inconnus. La validation atteste la **forme**, pas la vérité des faits : même une fiche valide peut contenir des informations inventées. Il faudra ensuite ajouter des sources vérifiables à notre assistant de veille.

## Exercices

1. Prédisez le type de `resultat.output` et les deux lignes affichées par la démo ; vérifiez en l'exécutant.
2. Remplacez `priorite` par `6` dans `FICHE_EXEMPLE` et lancez le test. Expliquez pourquoi l'échec apparaît avant tout appel à une API externe ; rétablissez `3`.
3. Ajoutez un champ obligatoire `theme: str = Field(min_length=1)` au modèle. Quels deux endroits devez-vous adapter pour retrouver des tests verts ?
4. Essayez `FicheVeille.model_validate({**FICHE_EXEMPLE, "priorite": "3"})`. Quelle configuration explique l'erreur ? Que se passe-t-il si vous l'enlevez ? Rétablissez-la ensuite.

**Suite possible :** alimenter l'agent à partir d'une source de veille réelle et enregistrer les références, sans confondre schéma valide et contenu fiable.

**Sources officielles :** [Pydantic AI — sorties](https://pydantic.dev/docs/ai/core-concepts/output/), [Pydantic — modèles](https://docs.pydantic.dev/latest/concepts/models/), [Pydantic — champs](https://docs.pydantic.dev/latest/concepts/fields/), [Pydantic — mode strict](https://docs.pydantic.dev/latest/concepts/strict_mode/).
