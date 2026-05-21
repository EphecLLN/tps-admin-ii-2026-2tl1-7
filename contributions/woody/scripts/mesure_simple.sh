#!/bin/bash

echo "========================================="
echo "CAMPAGNE DE MESURES - WOODYTOYS"
echo "Date: $(date)"
echo "Réplicas API: $(docker service ls --filter name=woodytoys_api --format "{{.Replicas}}")"
echo "========================================="

mesure() {
    local name=$1
    local url=$2
    echo ""
    echo "--- $name ---"
    echo "URL: $url"
    
    # Série de 10 requêtes
    echo "Requêtes séquentielles (10x):"
    for i in {1..10}; do
        t=$(curl -s -o /dev/null -w "%{time_total}" "$url")
        echo "  $i: ${t}s"
    done
    
    # Test parallèle (20 requêtes)
    echo ""
    echo "Test charge (20 requêtes simultanées):"
    start=$(date +%s.%N)
    for i in {1..20}; do
        curl -s -o /dev/null "$url" &
    done
    wait
    end=$(date +%s.%N)
    duration=$(echo "$end - $start" | bc)
    echo "Temps total: ${duration}s"
}

# Tester chaque endpoint
mesure "TIME (léger)" "http://localhost/api/misc/time"
mesure "HEAVY (calcul)" "http://localhost/api/misc/heavy?name=test"
mesure "LAST PRODUCT (SQL)" "http://localhost/api/products/last"

echo ""
echo "========================================="
echo "FIN DES MESURES"
echo "========================================="
