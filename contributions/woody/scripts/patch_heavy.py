import pika
import json
import uuid
import os
from flask import request, jsonify

def async_heavy_computation():
    name = request.args.get('name', 'test')
    task_id = str(uuid.uuid4())
    
    # Connexion à RabbitMQ
    rabbit_host = os.environ.get('RABBITMQ_HOST', 'rabbitmq')
    credentials = pika.PlainCredentials('woody', 'toys123')
    params = pika.ConnectionParameters(host=rabbit_host, credentials=credentials)
    connection = pika.BlockingConnection(params)
    channel = connection.channel()
    channel.queue_declare(queue='heavy_tasks', durable=True)
    
    # Envoyer le message
    message = {'id': task_id, 'name': name}
    channel.basic_publish(
        exchange='',
        routing_key='heavy_tasks',
        body=json.dumps(message),
        properties=pika.BasicProperties(delivery_mode=2)
    )
    connection.close()
    
    return jsonify({
        'status': 'accepted',
        'task_id': task_id,
        'message': 'Task queued for processing'
    }), 202
