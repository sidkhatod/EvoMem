import os
import psycopg2
from psycopg2.extras import RealDictCursor

class PostgresDB:
    def __init__(self):
        self.host = os.getenv("POSTGRES_HOST", "localhost")
        self.db = os.getenv("POSTGRES_DB", "memory_system")
        self.user = os.getenv("POSTGRES_USER", "postgres")
        self.password = os.getenv("POSTGRES_PASSWORD", "password")

    def get_connection(self):
        return psycopg2.connect(
            host=self.host,
            database=self.db,
            user=self.user,
            password=self.password
        )

    def execute(self, query: str, params: tuple = None, fetch_all: bool = False):
        conn = self.get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, params)
                if fetch_all:
                    return cur.fetchall()
                conn.commit()
        finally:
            conn.close()
