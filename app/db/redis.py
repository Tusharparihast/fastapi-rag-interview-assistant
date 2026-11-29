import redis 
from app.core.config import REDIS_URL

redis_client = redis.Redis.from_url(
    REDIS_URL,
    decode_responses=True,  # Automatically decode bytes to strings
)


def check_redis_connection() -> bool:
    # check whether the Redis server is reachable and responding
    return redis_client.ping()