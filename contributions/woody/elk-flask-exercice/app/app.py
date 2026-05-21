import logging
import os
import time
import random
import requests
from datetime import datetime, timezone, timedelta
from flask import Flask

app = Flask(__name__)

# Configuration
es_host = os.environ.get('ES_HOST', 'elasticsearch')
es_port = os.environ.get('ES_PORT', '9200')
app_instance_id = os.environ.get('APP_INSTANCE_ID', 'unknown')
timestamp_offset_seconds = int(os.environ.get('APP_TIMESTAMP_OFFSET_SECONDS', 0))

# URL Elasticsearch pour l'indexation
es_url = f"http://{es_host}:{es_port}/flask-logs-{datetime.now().strftime('%Y.%m.%d')}/_doc"

def send_log_to_elasticsearch(level, message, extra_fields=None):
    # Simuler une latence réseau (0-2s)
    time.sleep(random.uniform(0, 2))
    
    # Timestamp avec décalage
    event_time = datetime.now(timezone.utc) + timedelta(seconds=timestamp_offset_seconds)
    
    # Construction du document JSON
    doc = {
        "@timestamp": datetime.now(timezone.utc).isoformat(),
        "level": level,
        "message": message,
        "source_app": app_instance_id,
        "event_timestamp": event_time.isoformat()
    }
    if extra_fields:
        doc.update(extra_fields)
    
    # Envoi à Elasticsearch (non bloquant avec requests)
    try:
        requests.post(es_url, json=doc, timeout=1)
    except Exception as e:
        print(f"Erreur envoi Elasticsearch: {e}")

@app.route('/')
def index():
    send_log_to_elasticsearch(
        "INFO",
        "Page d'accueil visitée.",
        {"client_ip": "127.0.0.1", "endpoint": "/"}
    )
    return f"Hello from {app_instance_id}! Log INFO envoyé."

@app.route('/action')
def action():
    send_log_to_elasticsearch(
        "WARNING",
        "Une action sensible a été déclenchée.",
        {"user_id": "dev_user", "action_name": "trigger_event"}
    )
    return f"Action effectuée par {app_instance_id}. Log WARNING envoyé."

@app.route('/error')
def error_route():
    try:
        x = 10 / 0
    except ZeroDivisionError as e:
        send_log_to_elasticsearch(
            "ERROR",
            f"Division par zéro: {str(e)}",
            {"error_code": "DIV_BY_ZERO", "context": "calculation_module"}
        )
    return f"Erreur intentionnelle générée et loguée par {app_instance_id}.", 500

if __name__ == '__main__':
    print(f"Flask {app_instance_id} démarrée (offset {timestamp_offset_seconds}s)")
    app.run(host='0.0.0.0', port=8000, debug=False)
