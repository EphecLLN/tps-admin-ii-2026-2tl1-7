#!/usr/bin/env python3
from flask import Flask, jsonify, request
from flask_cors import CORS
import mysql.connector
import redis
import time
import datetime
import json
import os
import sys
import logging

# Configuration des logs
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Configuration base de données
db_config = {
    'host': os.environ.get('MYSQL_HOST', 'db'),
    'database': os.environ.get('MYSQL_DATABASE', 'woody'),
    'password': os.environ.get('MYSQL_ROOT_PASSWORD', 'pass'),
    'user': 'root',
    'port': 3306,
    'connect_timeout': 10
}

# Configuration Redis (optionnel)
try:
    redis_client = redis.Redis(
        host=os.environ.get('REDIS_HOST', 'redis'),
        port=6379,
        db=0,
        decode_responses=True,
        socket_connect_timeout=5
    )
    redis_client.ping()
    logger.info("Redis connected successfully")
except Exception as e:
    logger.warning(f"Redis connection failed: {e}")
    redis_client = None

def get_db_connection():
    """Obtenir une connexion à la base de données avec retry"""
    max_retries = 5
    retry_delay = 3
    
    for attempt in range(max_retries):
        try:
            conn = mysql.connector.connect(**db_config)
            return conn
        except Exception as e:
            logger.warning(f"DB connection attempt {attempt+1} failed: {e}")
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
            else:
                logger.error(f"DB connection failed after {max_retries} attempts")
                return None
    return None

def init_db():
    """Initialiser la base de données avec retry"""
    logger.info("Initializing database...")
    
    # Attendre que la DB soit prête
    time.sleep(10)
    
    conn = get_db_connection()
    if not conn:
        logger.error("Cannot initialize DB - no connection")
        return False
    
    try:
        cursor = conn.cursor()
        
        # Créer la base de données si elle n'existe pas
        cursor.execute("CREATE DATABASE IF NOT EXISTS woody")
        cursor.execute("USE woody")
        
        # Créer la table products
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Créer la table orders
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INT AUTO_INCREMENT PRIMARY KEY,
                product_id INT,
                status VARCHAR(50),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Ajouter quelques données de test si la table est vide
        cursor.execute("SELECT COUNT(*) FROM products")
        count = cursor.fetchone()[0]
        if count == 0:
            cursor.execute("INSERT INTO products (name) VALUES ('Jouet par défaut'), ('Peluche test'), ('Jeu de société')")
            logger.info("Added test products")
        
        conn.commit()
        logger.info("Database initialized successfully")
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        logger.error(f"DB initialization failed: {e}")
        return False

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    status = {
        'status': 'ok',
        'timestamp': datetime.datetime.now().isoformat(),
        'services': {
            'db': False,
            'redis': False
        }
    }
    
    # Vérifier DB
    conn = get_db_connection()
    if conn:
        status['services']['db'] = True
        conn.close()
    
    # Vérifier Redis
    if redis_client:
        try:
            redis_client.ping()
            status['services']['redis'] = True
        except:
            pass
    
    return jsonify(status)

@app.route('/api/misc/time', methods=['GET'])
def get_time():
    """Retourne l'heure actuelle"""
    return jsonify({
        'time': datetime.datetime.now().isoformat(),
        'timestamp': time.time()
    })

@app.route('/api/misc/heavy', methods=['GET'])
def heavy_computation():
    """Calcul lourd avec cache Redis"""
    name = request.args.get('name', 'test')
    
    # Vérifier le cache
    if redis_client:
        cache_key = f"heavy:{name}"
        try:
            cached = redis_client.get(cache_key)
            if cached:
                logger.info(f"Cache hit for {name}")
                return jsonify(json.loads(cached))
        except Exception as e:
            logger.warning(f"Redis get failed: {e}")
    
    # Calcul lourd simulé
    logger.info(f"Performing heavy computation for {name}")
    time.sleep(2)
    
    result = {
        'cached': False,
        'name': name,
        'result': f"Computation for {name} completed",
        'timestamp': datetime.datetime.now().isoformat()
    }
    
    # Mettre en cache pour 30 secondes
    if redis_client:
        try:
            redis_client.setex(f"heavy:{name}", 30, json.dumps(result))
            logger.info(f"Cached result for {name}")
        except Exception as e:
            logger.warning(f"Redis set failed: {e}")
    
    return jsonify(result)

@app.route('/api/products/', methods=['POST'])
def add_product():
    """Ajouter un produit"""
    data = request.get_json() or {}
    name = data.get('name', 'Unknown')
    
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor()
        cursor.execute("USE woody")
        cursor.execute('INSERT INTO products (name) VALUES (%s)', (name,))
        conn.commit()
        product_id = cursor.lastrowid
        cursor.close()
        conn.close()
        
        return jsonify({'id': product_id, 'name': name})
    except Exception as e:
        logger.error(f"Add product failed: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/products/last', methods=['GET'])
def get_last_product():
    """Récupérer le dernier produit (requête lente)"""
    # Simulation de requête lente
    time.sleep(1)
    
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor()
        cursor.execute("USE woody")
        cursor.execute('SELECT id, name, created_at FROM products ORDER BY id DESC LIMIT 1')
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if row:
            return jsonify({
                'id': row[0],
                'name': row[1],
                'created_at': str(row[2])
            })
        return jsonify({'error': 'No products'}), 404
    except Exception as e:
        logger.error(f"Get last product failed: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/orders/do', methods=['POST'])
def order_product():
    """Passer une commande (simulation paiement long)"""
    # Simulation de paiement long
    time.sleep(3)
    
    data = request.get_json() or {}
    product_id = data.get('product_id', 1)
    
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor()
        cursor.execute("USE woody")
        cursor.execute(
            'INSERT INTO orders (product_id, status) VALUES (%s, %s)',
            (product_id, 'completed')
        )
        conn.commit()
        order_id = cursor.lastrowid
        cursor.close()
        conn.close()
        
        return jsonify({'order_id': order_id, 'status': 'completed'})
    except Exception as e:
        logger.error(f"Order failed: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/orders', methods=['GET'])
def get_orders():
    """Récupérer toutes les commandes"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor()
        cursor.execute("USE woody")
        cursor.execute('SELECT id, product_id, status, created_at FROM orders')
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        
        orders = [{
            'id': r[0],
            'product_id': r[1],
            'status': r[2],
            'created_at': str(r[3])
        } for r in rows]
        
        return jsonify(orders)
    except Exception as e:
        logger.error(f"Get orders failed: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    logger.info("Starting WoodyToys API...")
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
