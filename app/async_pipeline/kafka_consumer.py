import os
import json
import threading
from confluent_kafka import Consumer, Producer

class EventStream:
    def __init__(self, topic="user_events"):
        self.topic = topic
        self.bootstrap_servers = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
        
        self.consumer = Consumer({
            'bootstrap.servers': self.bootstrap_servers,
            'group.id': 'memory_group',
            'auto.offset.reset': 'earliest'
        })
        
        self.producer = Producer({
            'bootstrap.servers': self.bootstrap_servers
        })

    def start_listening(self, callback):
        """
        Starts a background thread to listen for events.
        """
        self.consumer.subscribe([self.topic])
        
        def consume_loop():
            try:
                while True:
                    msg = self.consumer.poll(1.0)
                    if msg is None:
                        continue
                    if msg.error():
                        print(f"Consumer error: {msg.error()}")
                        continue
                        
                    data = json.loads(msg.value().decode('utf-8'))
                    callback(data)
            finally:
                self.consumer.close()

        threading.Thread(target=consume_loop, daemon=True).start()

    def produce(self, event_type: str, payload: dict):
        msg = {"type": event_type, "payload": payload}
        self.producer.produce(self.topic, json.dumps(msg).encode('utf-8'))
        self.producer.flush()
