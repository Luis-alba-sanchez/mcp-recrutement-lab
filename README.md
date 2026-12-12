# MCP Recrutement Lab

Assistant agentique de suivi de candidatures. On lui parle en langage naturel (« Ajoute un entretien technique chez Acme mardi à 14 h ») ; un agent Claude choisit les bons outils MCP, qui lisent et modifient une base PostgreSQL via une API Flask. Une interface Streamlit multi-conversations permet de discuter avec l'agent et de consulter le contenu de la base.

## Architecture

```mermaid
flowchart LR
    U[Utilisateur] --> UI[chat_ui<br/>Streamlit :8080]
    UI -->|chat| LLM[llm_api<br/>FastAPI :8002]
    UI -->|lecture base| API
    LLM -->|Messages API| C[(API Claude<br/>Anthropic)]
    LLM -->|outils MCP| MCP[mcp_server<br/>FastMCP :8000]
    MCP -->|HTTP| API[api<br/>Flask :5000]
    API -->|SQL| DB[(postgres<br/>:5432)]
```

| Service | Rôle | Technologies |
| --- | --- | --- |
| `postgres` | Stocke entreprises, offres d'emploi et entretiens | PostgreSQL 17 |
| `api` | API REST CRUD sur la base | Flask, psycopg, gunicorn |
| `mcp_server` | Expose l'API comme outils pour un agent (lister, créer, modifier, supprimer) | FastMCP (streamable HTTP) |
| `llm_api` | Boucle agent : envoie la conversation à Claude, exécute les appels d'outils MCP, renvoie la réponse | FastAPI, SDK `anthropic`, `mcp` |
| `chat_ui` | Interface multi-conversations et page de consultation de la base | Streamlit |

## Prérequis

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Docker Compose v2 inclus)
- Une clé API Anthropic, créée dans la [Claude Console](https://platform.claude.com)

## Démarrage rapide

```bash
git clone https://github.com/Luis-alba-sanchez/mcp-recrutement-lab.git
cd mcp-recrutement-lab
cp .env.example .env
```

Renseigner ensuite `.env` (voir ci-dessous), puis :

```bash
docker compose up -d --build
docker compose ps
```

Tous les services doivent être `healthy`. L'interface est disponible sur http://localhost:8080.

## Configuration (`.env`)

| Variable | Description |
| --- | --- |
| `POSTGRES_DB` | Nom de la base |
| `POSTGRES_USER` | Utilisateur PostgreSQL |
| `POSTGRES_PASSWORD` | Mot de passe PostgreSQL |
| `ANTHROPIC_API_KEY` | Clé API Anthropic, transmise uniquement à `llm_api` |
| `ANTHROPIC_MODEL` | Modèle Claude utilisé par l'agent |
| `ANTHROPIC_EFFORT` | Niveau d'effort du modèle (`low`, `medium`, `high`) |
| `ANTHROPIC_REFUSAL_FALLBACK` | Active ou non le repli en cas de refus du modèle |

Le fichier `.env` est ignoré par git : il ne doit jamais être commité. Chaque service ne reçoit que les variables dont il a besoin (principe du moindre privilège).

## Utilisation

### Interface

- **Chat** (http://localhost:8080) : plusieurs conversations en parallèle avec l'agent.
- **Data Base UI** : lecture des tables `companies`, `job_offers` et `interviews`.

### API Flask

```bash
curl -s http://localhost:5000/api/health
curl -s -X POST http://localhost:5000/api/companies -H "Content-Type: application/json" -d "{\"title\": \"Acme Corp\", \"description\": \"Editeur logiciel\"}"
curl -s -X POST http://localhost:5000/api/job-offers -H "Content-Type: application/json" -d "{\"company_id\": 1, \"job_description\": \"Backend Python / IA\"}"
curl -s -X POST http://localhost:5000/api/interviews -H "Content-Type: application/json" -d "{\"job_offer_id\": 1, \"interview_date\": \"2026-12-02 10:00\", \"contacts\": \"Camille Laurent (RH)\", \"interview_type\": \"RH\"}"
```

Sous PowerShell, utiliser `curl.exe` au lieu de `curl`.

| Ressource | Routes |
| --- | --- |
| Entreprises | `GET/POST /api/companies`, `GET/PUT/PATCH/DELETE /api/companies/<id>` |
| Offres d'emploi | `GET/POST /api/job-offers`, `GET/PUT/PATCH/DELETE /api/job-offers/<id>` |
| Entretiens | `GET/POST /api/interviews`, `GET/PUT/PATCH/DELETE /api/interviews/<id>` |

### Agent

```bash
curl -s http://localhost:8002/health
curl -s -X POST http://localhost:8002/chat -H "Content-Type: application/json" -d "{\"prompt\": \"Liste les entreprises actuellement en base.\"}"
```

## Tests

La pile doit être démarrée.

```bash
python -m unittest api/test/test_api.py
python -m unittest mcp_server/tests/test_mcp.py
```

## Commandes utiles

| Commande | Effet |
| --- | --- |
| `docker compose ps` | État et santé des services |
| `docker compose logs -f llm_api` | Suivre les logs d'un service |
| `docker compose up -d --build api` | Reconstruire et relancer un seul service |
| `docker compose down` | Arrêter et supprimer les conteneurs (les données restent) |
| `docker compose down -v` | Tout supprimer, **y compris la base** |
| `docker compose config` | Afficher la configuration résolue (attention : affiche les secrets) |

## Structure du dépôt

```
.
├── docker-compose.yml
├── .env.example
├── db/init.sql
├── api/
├── mcp_server/
├── llm_api/
└── chat_ui/
```

Chaque script est accompagné d'un fichier `.md` du même nom qui le décrit.

## Feuille de route

- [x] Conteneurisation de chaque service
- [x] Orchestration avec Docker Compose et healthchecks
- [ ] CI/CD avec GitHub Actions (lint, tests, build des images)
- [ ] Journal d'audit des requêtes et modifications en base
- [ ] Persistance des conversations
