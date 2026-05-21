#!/usr/bin/env python3
import pika
import json
import time
import os
import redis
import sys
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

redis_host = os.environ.get('REDIS_HOST', 'redis')
rabbit_host = os.environ.get('RABBITMQ_HOST', 'rabbitmq')
rabbit_user = os.environ.get('RABBITMQ_USER', 'woody')
rabbit_pass = os.environ.get('RABBITMQ_PASS', 'toys123')

logger.info(f"Connecting to Redis at {redis_host}:6379")
try:
    r = redis.Redis(host=redis_host, port=6379, decode_responses=True)
    r.ping()
    logger.info("Redis connected")
except Exception as e:
    logger.error(f"Redis connection failed: {e}")
    sys.exit(1)

def process_task(ch, method, properties, body):
    task = json.loads(body)
    task_id = task.get('id')
    name = task.get('name')
    logger.info(f"Processing task {task_id} for {name}")
    time.sleep(2)
    result = f"Computation for {name} completed"
    r.setex(f"heavy_result:{task_id}", 60, result)
    logger.info(f"Result for {task_id} stored in Redis")
    ch.basic_ack(delivery_tag=method.delivery_tag)

def main():
    credentials = pika.PlainCredentials(rabbit_user, rabbit_pass)
    params = pika.ConnectionParameters(host=rabbit_host, port=5672, credentials=credentials, heartbeat=30)
    while True:
        try:
            logger.info(f"Connecting to RabbitMQ at {rabbit_host}:5672")
            connection = pika.BlockingConnection(params)
            channel = connection.channel()
            channel.queue_declare(queue='heavy_tasks', durable=True)
            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(queue='heavy_tasks', on_message_callback=process_task)
            logger.info("Worker started. Waiting for tasks...")
            channel.start_consuming()
        except Exception as e:
            logger.error(f"RabbitMQ connection error: {e}. Retrying in 5 seconds...")
            time.sleep(5)

if __name__ == '__main__':
    main()
