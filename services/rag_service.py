from sqlalchemy.orm import Session
from services.hybrid_search import HybridSearchEngine


class RagService:
    def __init__(self):
        self.engine = HybridSearchEngine()

    def process_rag_query(self, query: str, db: Session) -> tuple[str, bool]:
        return self.engine.search_and_synthesize(query, db)
