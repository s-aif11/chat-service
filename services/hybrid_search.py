import os
from sqlalchemy import or_
from sqlalchemy.orm import Session
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import Chroma
from langchain_core.messages import SystemMessage, HumanMessage
from models.product import Product

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PROMPT_PATH = os.path.join(_PROJECT_ROOT, "prompts", "system_prompt.txt")
_DEFAULT_CHROMA_DIR = os.path.join(_PROJECT_ROOT, "vector_store", "chroma_db")


class HybridSearchEngine:
    def __init__(self):
        self.embeddings = GoogleGenerativeAIEmbeddings(model=os.getenv("EMBEDDING_MODEL", "models/gemini-embedding-001"))
        # Absolute path by default so this works the same no matter what
        # directory `uvicorn` (or ingest.py) was launched from.
        self.chroma_dir = os.getenv("CHROMA_DB_DIR", _DEFAULT_CHROMA_DIR)
        self.llm = ChatGoogleGenerativeAI(model=os.getenv("CHAT_MODEL", "gemini-2.5-flash"), temperature=0.3)
        with open(_PROMPT_PATH, "r") as f:
            self.system_prompt = f.read().strip()

    def _retrieve_context(self, query: str, db: Session) -> str:
        """Pull relevant context from the vector store and a keyword DB lookup."""
        context_parts = []

        if os.path.exists(self.chroma_dir) and len(os.listdir(self.chroma_dir)) > 0:
            vectorstore = Chroma(persist_directory=self.chroma_dir, embedding_function=self.embeddings)
            docs = vectorstore.similarity_search(query, k=3)
            if docs:
                context_parts.append("\n\n".join(d.page_content for d in docs))

        keywords = [kw for kw in query.split() if len(kw) > 2]
        if keywords:
            # OR across keywords — matching ANY word from the query, not requiring
            # the product name to contain every single word (which almost never
            # happens for natural-language questions like "what products do you have").
            clauses = [Product.name.ilike(f"%{kw}%") for kw in keywords]
            db_products = db.query(Product).filter(or_(*clauses)).limit(5).all()
            if db_products:
                context_parts.append(
                    "Database Matches:\n" + "\n".join(f"- {p.name} (${p.price})" for p in db_products)
                )

        return "\n\n".join(context_parts)

    def search_and_synthesize(self, query: str, db: Session) -> tuple[str, bool]:
        context = self._retrieve_context(query, db)
        found_in_store = bool(context)

        if context:
            user_prompt = (
                f"Use the following store context to answer the customer's question.\n\n"
                f"Context:\n{context}\n\nQuestion: {query}"
            )
        else:
            # Out of RAG context: no matching product/vector data, so answer from
            # general knowledge instead of pretending there's store data.
            user_prompt = (
                "No store-specific context was found for this question. Answer helpfully "
                "using your general knowledge, and briefly let the customer know this "
                "isn't based on our product catalog.\n\n"
                f"Question: {query}"
            )

        messages = [SystemMessage(content=self.system_prompt), HumanMessage(content=user_prompt)]
        answer = self.llm.invoke(messages).content
        return answer, found_in_store
