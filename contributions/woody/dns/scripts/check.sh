#!/bin/bash
echo "=== Container status ==="
docker ps | grep dns

echo -e "\n=== Test zone ==="
dig @localhost www.l1-7.ephec-ti.be +short

echo -e "\n=== Recent logs ==="
docker logs --tail 10 dns1~#!/bin/bash
echo "=== Container status ==="
docker ps | grep dns

echo -e "\n=== Test zone ==="
dig @localhost www.l1-7.ephec-ti.be +short

echo -e "\n=== Recent logs ==="
docker logs --tail 10 dns
