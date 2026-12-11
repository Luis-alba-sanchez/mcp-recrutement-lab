# Steps

*Using cmd from mcp-recrutement-lab's root:*

docker volume create mcp_pg_data
docker network create mcp_net
docker run -d --name mcp-pg --network mcp_net -p 5432:5432 -e POSTGRES_DB=mcp_recrutement_db -e POSTGRES_USER=luislegend -e POSTGRES_PASSWORD=sdf -v mcp_pg_data:/var/lib/postgresql/data -v "%cd%\db\init.sql:/docker-entrypoint-initdb.d/init.sql:ro" postgres:17
docker build -t mcp-flask-api:step1 .\api
docker run -d --name mcp-flask-api --network mcp_net -p 5000:5000 -e POSTGRES_DB=mcp_recrutement_db -e POSTGRES_USER=luislegend -e POSTGRES_PASSWORD=sdf -e POSTGRES_HOST=mcp-pg -e POSTGRES_PORT=5432 mcp-flask-api:step1

*JSON request examples:*

curl -s http://localhost:5000/api/health
curl -s -X POST http://localhost:5000/api/companies -H "Content-Type: application/json" -d "{\"title\": \"Acme Corp\", \"description\": \"Editeur logiciel\"}"
curl -s -X POST http://localhost:5000/api/job-offers -H "Content-Type: application/json" -d "{\"company_id\": 1, \"job_description\": \"Backend Python / IA\"}"
curl -s -X POST http://localhost:5000/api/interviews -H "Content-Type: application/json" -d "{\"job_offer_id\": 1, \"interview_date\": \"2026-12-02 10:00\", \"contacts\": \"Camille Laurent (RH)\", \"interview_type\": \"RH\", \"conclusion\": \"Bon premier contact\"}"
curl -s -X POST http://localhost:5000/api/interviews -H "Content-Type: application/json" -d "{\"job_offer_id\": 1, \"interview_date\": \"2026-12-09 14:30\", \"contacts\": \"Marc Dubois (Lead Dev)\", \"interview_type\": \"Technique\"}"

*Build the MCP server:*

docker build -t mcp-server:step2 .\mcp_server
docker run -d --name mcp-server --network mcp_net -p 8000:8000 -e FLASK_API_URL=http://mcp-flask-api:5000/api -e MCP_HOST=0.0.0.0 -e MCP_PORT=8000 mcp-server:step2
docker ps
docker logs mcp-server

*Build vLLM storage space:*

docker volume create vllm_cache
docker run -d --name mcp-vllm --network mcp_net --gpus all -p 8001:8000 -v vllm_cache:/root/.cache/huggingface --ipc=host vllm/vllm-openai:latest google/gemma-4-E2B-it --enable-auto-tool-choice --tool-call-parser gemma4 --reasoning-parser gemma4 --max-model-len 4096 --gpu-memory-utilization 0.80

*Build the LLM API:*

docker build -t mcp-llm-api:step3a .\llm_api
docker run -d --name mcp-llm-api --network mcp_net -p 8002:8002 -e VLLM_BASE_URL=http://mcp-vllm:8000/v1 -e VLLM_MODEL=google/gemma-4-E2B-it -e MCP_SERVER_URL=http://mcp-server:8000/mcp -e LLM_API_HOST=0.0.0.0 -e LLM_API_PORT=8002 mcp-llm-api:step3a
docker logs -f mcp-vllm

*Wait until you see:
INFO:     Started server process [1]
INFO:     Waiting for application startup.
INFO:     Application startup complete.*

*Check:*

curl -s http://localhost:8002/health
curl -s -X POST http://localhost:8002/chat -H "Content-Type: application/json" -d "{\"prompt\": \"Liste les entreprises actuellement en base.\"}"

#############################################
docker build -t mcp-llm-api:step3b .\llm_api

docker rm -f mcp-llm-api

docker run -d --name mcp-llm-api --network mcp_net -p 8002:8002 -e VLLM_BASE_URL=http://mcp-vllm:8000/v1 -e VLLM_MODEL=google/gemma-4-E2B-it -e MCP_SERVER_URL=http://mcp-server:8000/mcp -e LLM_API_HOST=0.0.0.0 -e LLM_API_PORT=8002 mcp-llm-api:step3b

docker build -t mcp-chat-ui:step3b .\chat_ui

docker run -d --name mcp-chat-ui --network mcp_net -p 8080:8080 -e LLM_API_URL=http://mcp-llm-api:8002 mcp-chat-ui:step3b

docker build -t mcp-chat-ui:step3b .\chat_ui

docker rm -f mcp-chat-ui

docker run -d --name mcp-chat-ui --network mcp_net -p 8080:8080 -e LLM_API_URL=http://mcp-llm-api:8002 -e FLASK_API_URL=http://mcp-flask-api:5000/api mcp-chat-ui:step3b
#############################################

*To stop it properly:*

docker stop mcp-pg mcp-flask-api mcp-server mcp-vllm mcp-llm-api
docker start mcp-pg mcp-flask-api mcp-server mcp-vllm mcp-llm-api
docker logs -f mcp-vllm
(and wait until INFO:     Application startup complete.)

