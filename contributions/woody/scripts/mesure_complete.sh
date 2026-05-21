#!/bin/bash

echo "========================================="
echo "CAMPAGNE DE MESURES - WOODYTOYS"
echo "Date: $(date)"
echo "Réplicas API: $(docker service ls --filter name=woodytoys_api --format "{{.Replicas}}")"
echo "========================================="

# Fichier de résultats
RESULTS="resultats_$(date +%Y%m%d_%H%M%S).txt"
exec > >(tee -a "$RESULTS")
exec 2>&1

mesure() {
    local name=$1
    local url=$2
    echo ""
    echo "--- $name ---"
    echo "URL: $url"
    
    # Série de 10 requêtes
    echo "Requêtes séquentielles (10x):"
    times=()
    for i in {1..10}; do
        t=$(curl -s -o /dev/null -w "%{time_total}" "$url")
        times+=($t)
        printf "  %2d: %.4fs\n" $i $t
    done
    
    # Calcul moyenne
    sum=0
    for t in "${times[@]}"; do
        sum=$(echo "$sum + $t" | bc)
    done
    avg=$(echo "scale=4; $sum / 10" | bc)
    echo "Moyenne: ${avg}s"
    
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
    rps=$(echo "scale=2; 20 / $duration" | bc)
    echo "Temps total: ${duration}s"
    echo "Débit: ${rps} req/s"
}

# Tester chaque endpoint
mesure "TIME (léger)" "http://localhost/api/misc/time"
mesure "HEAVY (calcul)" "http://localhost/api/misc/heavy?name=test"
mesure "LAST PRODUCT (SQL)" "http://localhost/api/products/last"

echo ""
echo "========================================="
echo "Résultats sauvegardés dans: $RESULTS"
echo "========================================="
