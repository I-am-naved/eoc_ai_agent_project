from typing import Dict, List


class _KnowledgeBase:
    def __init__(self):
        self._docs: Dict[str, List[dict]] = {}

    def ingest_document(self, user_id: str, filename: str, text: str):
        self._docs.setdefault(user_id, []).append({"filename": filename, "text": text})

    def get_documents(self, user_id: str) -> List[dict]:
        return self._docs.get(user_id, [])


knowledge_base = _KnowledgeBase()

