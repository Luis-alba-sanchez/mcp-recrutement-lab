# ruff.toml

Configuration de `ruff`, le linter Python du projet, placée à la racine du dépôt pour s'appliquer aux quatre services.

- `line-length = 120` : longueur maximale d'une ligne.
- `[lint] select` : familles de règles activées, écrites explicitement pour que le résultat ne change pas quand ruff modifie ses règles par défaut.
  - `E` : erreurs de style pycodestyle (dont E501, ligne trop longue).
  - `F` : erreurs Pyflakes (import inutilisé, nom non défini…).
  - `I` : ordre des imports (bibliothèque standard, puis dépendances, puis imports locaux).
  - `B` : pièges courants (flake8-bugbear), par exemple un argument par défaut mutable.
  - `UP` : syntaxe moderne de Python (pyupgrade).

En local : `ruff check .` pour vérifier, `ruff check . --fix` pour corriger automatiquement ce qui peut l'être.
