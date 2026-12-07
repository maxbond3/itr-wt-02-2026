class FeedbackForm:
    """Форма обратной связи для отправки обращений в службу поддержки"""

    def __init__(self, sender_email: str, message: str) -> None:
        if "@" not in sender_email:
            raise ValueError("Sender email must contain '@' symbol")
        if not message.strip():
            raise ValueError("Message cannot be empty")
        self._sender_email = sender_email
        self._message = message
        self._is_sent = False

    def send(self) -> bool:
        self._is_sent = True
        return self._is_sent
