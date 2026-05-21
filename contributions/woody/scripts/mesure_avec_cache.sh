#!/bin/bash

echo "========================================="
echo "CAMPAGNE DE MESURES - AVEC CACHE REDIS"
echo "Date: $(date)"
echo "========================================="

mesure() {
    local name=$1
    local url=$2
    echo ""
    echo "--- $name ---"
    
    # Première requête (sans cache)
    echo "Première requête (sans cache):"
    curl -s -o /dev/null -w "  Temps: %{time_total}s\n" "$url"
    
    # 10 requêtes suivantes (avec cache)
    echo "Requêtes suivantes (avec cache):"
    for i in {1..10}; do
        t=$(curl -s -o /dev/null -w "%{time_total}" "$url")
        echo "  $i: ${t}s"
    done
}

# Tester heavy computation avec cache
mesure "HEAVY COMPUTATION (avec cache)" "http://localhost/api/misc/heavy?name=test_cache"

# Tester aussi les autres endpoints
echo ""
echo "--- TIME (léger) ---"
for i in {1..5}; do
    t=$(curl -s -o /dev/null -w "%{time_total}" "http://localhost/api/misc/time")
    echo "  $i: ${t}s"
done

echo ""
echo "--- LAST PRODUCT (SQL) ---"
for i in {1..5}; do
    t=$(curl -s -o /dev/null -w "%{time_total}" "http://localhost/api/products/last")
    echo "  $i: ${t}s"
done

echo ""
echo "========================================="
echo "FIN DES MESURES"
echo "========================================="
