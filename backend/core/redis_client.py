from backend.config import settings

# Optional import of redis to handle environments without it installed
try:
    import redis
    REDIS_AVAILABLE = True
except ImportError:
    redis = None
    REDIS_AVAILABLE = False

# Thread-safe in-memory dictionary acting as local mock fallback for Redis
class MockRedisClient:
    def __init__(self):
        self._data = {}
        
    def get(self, key: str) -> str:
        return self._data.get(key)
        
    def set(self, key: str, value: str, ex=None) -> bool:
        self._data[key] = str(value)
        return True
        
    def delete(self, key: str) -> bool:
        if key in self._data:
            del self._data[key]
            return True
        return False
        
    def exists(self, key: str) -> int:
        return 1 if key in self._data else 0

    def ping(self) -> bool:
        return True

redis_client = None

# If package is available, attempt real connection
if REDIS_AVAILABLE:
    try:
        redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True, socket_connect_timeout=2)
        redis_client.ping()
        print("[OK] Connected to Redis successfully!")
    except Exception:
        print("[WARNING] Redis server offline. Initializing in-memory mock client.")
        redis_client = MockRedisClient()
else:
    print("[INFO] Redis package missing. Initializing in-memory mock client.")
    redis_client = MockRedisClient()
