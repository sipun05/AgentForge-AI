import json
from typing import Any, Optional
from backend.core.redis_client import redis_client

class SharedMemory:
    """Redis-backed shared memory store for CrewAI agents, with dictionary fallback."""
    
    def __init__(self, run_id: str):
        self.run_id = run_id
        self.prefix = f"run_memory:{run_id}:"
        
    def write(self, key: str, value: Any) -> bool:
        redis_key = f"{self.prefix}{key}"
        data_str = json.dumps(value)
        return redis_client.set(redis_key, data_str)
        
    def read(self, key: str) -> Optional[Any]:
        redis_key = f"{self.prefix}{key}"
        data_str = redis_client.get(redis_key)
        if data_str:
            try:
                return json.loads(data_str)
            except Exception:
                return data_str
        return None
        
    def clear(self):
        # Clears keys associated with this run
        # In a mock client, we can simulate clearing
        try:
            # For real redis
            if hasattr(redis_client, "keys"):
                keys = redis_client.keys(f"{self.prefix}*")
                for k in keys:
                    redis_client.delete(k)
        except Exception:
            pass
