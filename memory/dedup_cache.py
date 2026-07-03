from backend.core.redis_client import redis_client

class DedupCache:
    """Caching service to prevent duplicate lookup actions for domains and emails within 24 hours."""
    
    def is_processed_domain(self, domain: str) -> bool:
        key = f"cache:domain:{domain.lower()}"
        if redis_client.exists(key):
            return True
        # Set cache key with expiration (e.g. 86400 seconds = 24 hours)
        redis_client.set(key, "1", ex=86400)
        return False
        
    def is_processed_email(self, email: str) -> bool:
        key = f"cache:email:{email.lower()}"
        if redis_client.exists(key):
            return True
        redis_client.set(key, "1", ex=86400)
        return False
        
    def clear_cache(self):
        try:
            if hasattr(redis_client, "keys"):
                keys = redis_client.keys("cache:*")
                for k in keys:
                    redis_client.delete(k)
        except Exception:
            pass
