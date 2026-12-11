# Diagnosys Helper

## If container issues

1. Check containers state
docker ps -a
(each container should have the up status when active and exited when inactive)

2. Inspects logs of each containers
docker logs --tail 50 mcp-pg
docker logs --tail 50 mcp-flask-api
docker logs --tail 50 mcp-server
docker logs --tail 50 mcp-llm-api

3. Check Docker network and root health
docker network inspect mcp_net
curl -s http://localhost:5000/api/health
curl -s http://localhost:8002/health

## Check wich model is currently in use

1. Vérifier la variable VLLM_MODEL dans mcp-llm-api
docker inspect mcp-llm-api --format "{{range .Config.Env}}{{println .}}{{end}}" | findstr VLLM_

2. Vérifier quel modèle est réellement chargé dans mcp-vllm
docker logs mcp-vllm | findstr /i "model"
