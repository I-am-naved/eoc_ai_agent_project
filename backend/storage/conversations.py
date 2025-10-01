from typing import Dict, List
from collections import defaultdict, deque


class _Conversations:
    def __init__(self):
        self._user_to_messages: Dict[str, deque] = defaultdict(lambda: deque(maxlen=1000))
        self._archive: Dict[str, List[List[dict]]] = defaultdict(list)

    def add_message(self, user_id: str, role: str, content: str):
        self._user_to_messages[user_id].append({"role": role, "content": content})

    def get_history(self, user_id: str) -> List[dict]:
        return list(self._user_to_messages[user_id])

    def archive_old_conversations(self, user_id: str, keep_last: int = 5):
        # Simulate conversation sessions by chunking every 10 messages as one session
        messages = list(self._user_to_messages[user_id])
        sessions = [messages[i : i + 10] for i in range(0, len(messages), 10)]
        if len(sessions) > keep_last:
            to_archive = sessions[:-keep_last]
            self._archive[user_id].extend(to_archive)
            # Keep only last keep_last sessions in active history
            keep_messages = [m for s in sessions[-keep_last:] for m in s]
            self._user_to_messages[user_id].clear()
            for m in keep_messages:
                self._user_to_messages[user_id].append(m)


conversations = _Conversations()

