# ci.yml

Workflow GitHub Actions d'intégration continue du projet.

## Déclencheurs

- Chaque push sur `main`.
- Chaque pull request qui vise `main`.

## Job `lint`

Installe Python 3.14 et `ruff` en version figée (0.17.7), puis lance `ruff check .` sur tout le dépôt avec les règles de `ruff.toml`. Il échoue dès qu’une erreur est détectée. La version est figée pour qu’une nouvelle version de ruff ne change pas le résultat de la CI sans modification du code.

## Job `integration-tests`

Ne démarre que si `lint` a réussi (`needs: lint`).

1. Copie `.env.example` en `.env` : identifiants Postgres factices, aucune vraie clé API.
2. Construit les quatre images du `docker-compose.yml` pour vérifier chaque Dockerfile.
3. Démarre seulement `postgres`, `api` et `mcp_server`, et attend qu'ils soient en bonne santé (`--wait`). `llm_api` et `chat_ui` ne sont pas lancés : les tests ne les utilisent pas, donc aucun appel payant à l'API Claude.
4. Installe les dépendances de `mcp_server` sur le runner (le client `mcp` est utilisé par `test_mcp.py`).
5. Lance les tests de l'API Flask (`api/test`) puis ceux du serveur MCP (`mcp_server/tests`), qui visent `localhost:5000` et `localhost:8000`.
6. En cas d'échec, affiche les logs de tous les conteneurs.
7. Arrête toujours la pile et supprime ses volumes.

## Job `publish`

Publie les images Docker des quatre services sur GHCR (GitHub Container Registry).

- Ne tourne que sur un push sur `main` (donc après un merge), jamais sur une pull request, et seulement si `integration-tests` a réussi.
- `permissions: packages: write` autorise le `GITHUB_TOKEN`, fourni automatiquement par GitHub, à écrire dans le registre. Aucun secret à créer.
- `strategy.matrix` lance le job quatre fois en parallèle, une fois par service (`api`, `mcp_server`, `llm_api`, `chat_ui`).
- `docker/setup-buildx-action` active Buildx, le moteur de build qui gère le cache.
- `docker/login-action` se connecte à `ghcr.io`.
- `docker/metadata-action` calcule le nom de l'image en minuscules (`ghcr.io/<owner>/<repo>-<service>`) et deux tags : `sha-<commit>` (version immuable, traçable jusqu'au commit) et `latest` (dernière version de main). Il ajoute aussi des labels OCI qui relient l'image au dépôt.
- `docker/build-push-action` construit l'image depuis le dossier du service et la pousse. Le cache `gha` réutilise les couches inchangées (par exemple l'installation des dépendances) d'un run à l'autre.
