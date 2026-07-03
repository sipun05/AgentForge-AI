import concurrent.futures

# Optional import of Redis Queue to ensure compilation on systems without it
try:
    from rq import Queue
    RQ_AVAILABLE = True
except ImportError:
    Queue = None
    RQ_AVAILABLE = False

from backend.core.redis_client import redis_client, MockRedisClient

class MockQueue:
    """ThreadPoolExecutor queue that mimics rq.Queue for local fallback without Redis."""
    def __init__(self):
        self.executor = concurrent.futures.ThreadPoolExecutor(max_workers=4)

    def enqueue(self, func, *args, **kwargs):
        # Asynchronously submit the background function
        future = self.executor.submit(func, *args, **kwargs)
        return future


queue = None

# If Redis client is mock or RQ is not installed, fall back to concurrent thread executor
if isinstance(redis_client, MockRedisClient) or not RQ_AVAILABLE:
    print("[INFO] Queue: Fallback initialized with concurrent ThreadPoolExecutor.")
    queue = MockQueue()
else:
    try:
        # Create standard Redis RQ queue
        queue = Queue("prospectiq_jobs", connection=redis_client)
        print("[OK] Redis Queue: Connected to 'prospectiq_jobs' successfully.")
    except Exception:
        print("[WARNING] Redis Queue initialization failed. Falling back to ThreadPoolExecutor.")
        queue = MockQueue()
