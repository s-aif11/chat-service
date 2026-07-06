import os
import sys
from sqlalchemy.orm import Session
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(_PROJECT_ROOT)

from database import SessionLocal
from models.product import Product

CHROMA_DIR = os.getenv("CHROMA_DB_DIR", os.path.join(_PROJECT_ROOT, "vector_store", "chroma_db"))


def transform_product_to_doc(product: Product) -> Document:
    text_content = (
        f"Product Name: {product.name}\nBrand: {product.brand}\n"
        f"Category: {product.category}\nPrice: ${product.price}\n"
        f"Rating: {product.rating}/5\nDescription: {product.description or 'None'}"
    )
    return Document(
        page_content=text_content,
        metadata={"product_id": product.id, "name": product.name, "price": float(product.price)},
    )


def run_vector_ingestion():
    print("Executing vector store ingestion...")
    print(f"Chroma persist directory: {CHROMA_DIR}")
    db: Session = SessionLocal()
    try:
        products = db.query(Product).all()
        if not products:
            print("No products found in the database. Skipping ingestion.")
            return

        documents = [transform_product_to_doc(p) for p in products]
        Chroma.from_documents(
            documents=documents,
            embedding=GoogleGenerativeAIEmbeddings(model=os.getenv("EMBEDDING_MODEL", "models/gemini-embedding-001")),
            persist_directory=CHROMA_DIR,
        )
        print(f"Ingestion complete: {len(documents)} products synced to the vector store.")
    except Exception as e:
        print(f"Ingestion error: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    run_vector_ingestion()
