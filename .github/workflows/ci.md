# ci.yml

Workflow GitHub Actions d'intégration continue du projet.

## Déclencheurs

- Chaque push sur `main`.
- Chaque pull request qui vise `main`.

## Job `lint`

Installe Python 3.14 et `ruff`, puis lance `ruff check .` sur tout le dépôt. Il échoue dès qu'une erreur est détectée (import inutilisé, nom non défini, syntaxe invalide…). Sans fichier de configuration, ruff applique ses règles par défaut (familles E4, E7, E9 et F).

## Job `integration-tests`

Ne démarre que si `lint` a réussi (`needs: lint`).

1. Copie `.env.example` en `.env` : identifiants Postgres factices, aucune vraie clé API.
2. Construit les quatre images du `docker-compose.yml` pour vérifier chaque Dockerfile.
3. Démarre seulement `postgres`, `api` et `mcp_server`, et attend qu'ils soient en bonne santé (`--wait`). `llm_api` et `chat_ui` ne sont pas lancés : les tests ne les utilisent pas, donc aucun appel payant à l'API Claude.
4. Installe les dépendances de `mcp_server` sur le runner (le client `mcp` est utilisé par `test_mcp.py`).
5. Lance les tests de l'API Flask (`api/test`) puis ceux du serveur MCP (`mcp_server/tests`), qui visent `localhost:5000` et `localhost:8000`.
6. En cas d'échec, affiche les logs de tous les conteneurs.
7. Arrête toujours la pile et supprime ses volumes.
