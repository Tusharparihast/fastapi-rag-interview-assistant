from unittest.mock import MagicMock, patch

from app.services.memory import get_chat_history, save_message


@patch("app.services.memory.redis_client")
def test_save_message(mock_redis: MagicMock) -> None:
    save_message("session-1", "user", "Hello")

    mock_redis.pipeline.assert_called_once()


@patch("app.services.memory.redis_client")
def test_get_chat_history(mock_redis: MagicMock) -> None:
    mock_redis.lrange.return_value = [
        '{"role": "user", "content": "Hello"}',
        '{"role": "assistant", "content": "Hi!"}',
    ]

    history = get_chat_history("session-1")

    assert len(history) == 2
    assert history[0]["content"] == "Hello"
    assert history[1]["role"] == "assistant"