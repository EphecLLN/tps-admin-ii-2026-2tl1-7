#!/bin/bash
echo "Envoi d'une tâche asynchrone..."
docker exec $(docker ps -qf "name=woodytoys_rabbitmq") rabbitmqadmin \
  -u woody -p toys123 publish exchange=amq.default routing_key=heavy_tasks \
  payload='{"id":"demo123","name":"test_async"}'
echo "Message envoyé. Attente du traitement (3 secondes)..."
sleep 3
RESULT=$(docker exec $(docker ps -qf "name=woodytoys_redis") redis-cli get "heavy_result:demo123")
if [ -z "$RESULT" ]; then
    echo "Résultat non trouvé dans Redis. Vérifiez les logs des workers."
    docker service logs woodytoys_worker --tail 10
else
    echo "Résultat reçu : $RESULT"
fi
