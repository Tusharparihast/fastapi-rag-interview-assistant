import json

from app.db.redis import redis_client

MEMORY_TTL = 86400  # 24 hours
MAX_MESSAGES = 20


def get_chat_history(session_id: str) -> list[dict[str, str]]:
    """Retrieve recent messages for a chat session."""
    key = f"chat:{session_id}"
    messages = redis_client.lrange(key, -MAX_MESSAGES, -1)

    return [json.loads(message) for message in messages]


def save_message(
    session_id: str,
    role: str,
    content: str,
) -> None:
    """Save a message to a chat session."""
    key = f"chat:{session_id}"

    message = json.dumps({
        "role": role,
        "content": content,
    })

    pipeline = redis_client.pipeline()
    pipeline.rpush(key, message)
    pipeline.ltrim(key, -MAX_MESSAGES, -1)
    pipeline.expire(key, MEMORY_TTL)
    pipeline.execute()



def get_booking_draft(session_id: str) -> dict | None:
    key = f"booking:{session_id}"
    draft = redis_client.get(key)

    if draft is None:
        return None

    return json.loads(draft)



def save_booking_draft(session_id: str, details: dict) -> None:
    key = f"booking:{session_id}"

    redis_client.set(
        key,
        json.dumps(details),
        ex=MEMORY_TTL,
    )



def clear_booking_draft(session_id: str) -> None:
    key = f"booking:{session_id}"
    redis_client.delete(key)


def get_booking_status(session_id: str) -> str | None:
    key = f"booking_status:{session_id}"
    return redis_client.get(key)


def save_booking_status(session_id: str, status: str) -> None:
    key = f"booking_status:{session_id}"
    redis_client.set(key, status, ex=MEMORY_TTL)