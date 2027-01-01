# Référence rapide : de Python aux agents

## Vocabulaire

- **Fonction** : bloc Python appelé explicitement.
- **API HTTP** : interface accessible par URL et méthode (`GET`, `POST`…), qui renvoie un statut et souvent du JSON.
- **JSON** : format de données ; un `dict` Python n'est pas automatiquement du JSON.
- **Modèle Pydantic** : contrat de données validé à l'exécution.
- **Agent** : instructions + modèle + éventuels outils et type de sortie.
- **Outil** : fonction que le modèle peut demander à appeler ; ne lui donner que les capacités nécessaires.
- **Compétence** : savoir-faire/instructions spécialisés, éventuellement chargés à la demande ; différent d'un outil exécutable.
- **Dépendance** : donnée ou service fourni au moment de lancer l'agent, remplaçable pendant les tests.
- **Graphe** : étapes et transitions explicites ; ne signifie pas automatiquement plusieurs agents.
- **État** : données partagées entre nœuds, modifiées par leurs retours.
- **Réducteur** : règle de fusion de plusieurs mises à jour d'un champ, indispensable dans certains fan-out parallèles.
- **Checkpoint** : copie de l'état d'exécution liée à un identifiant de fil ; un stockage en mémoire disparaît à l'arrêt du processus.
- **Interruption** : pause de l'exécution ; la reprise nécessite une décision explicite et ne signifie pas accord implicite.
- **Évaluation** : comparaison d'une sortie avec des critères déclarés ; un score structurel ne prouve pas la vérité d'une actualité.
- **Trace** : enregistrement d'une exécution (étapes, entrées/sorties, durée et erreurs éventuelles), distinct de la seule réponse finale.
- **Observabilité** : moyen d'inspecter l'exécution pour comprendre son comportement ; un export distant peut contenir des données sensibles et doit être activé délibérément.

## Choisir une construction

1. Si la tâche est déterministe, commencer par une fonction Python.
2. Si une interprétation linguistique est nécessaire, utiliser un agent à sortie structurée.
3. Si l'agent doit consulter une donnée contrôlée, lui donner un outil limité.
4. Si plusieurs étapes dépendent d'un état et de décisions explicites, utiliser un graphe.
5. Si les rôles sont réellement distincts, ajouter des agents spécialisés et un contrat de passage.

## Sécurité

Pas de secrets dans les fichiers suivis ; données fictives dans les exemples ; aucune publication sans approbation explicite.
