import os
import redis
from typing import Optional

class RedisDB:
    def __init__(self):
        self.host = os.getenv("REDIS_HOST", "localhost")
        self.port = int(os.getenv("REDIS_PORT", 6379))
        self.client = redis.Redis(host=self.host, port=self.port, decode_responses=True)

    def set(self, key: str, value: str, ttl: Optional[int] = None):
        self.client.set(key, value, ex=ttl)

    def get(self, key: str) -> Optional[str]:
        return self.client.get(key)
    
    def lpush(self, key: str, value: str):
        self.client.lpush(key, value)
        
    def lrange(self, key: str, start: int, end: int):
        return self.client.lrange(key, start, end)
    
    def ltrim(self, key: str, start: int, end: int):
        self.client.ltrim(key, start, end)
