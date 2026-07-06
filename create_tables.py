import logging
from database import Base, engine

# Explicit model registration — without these imports, SQLAlchemy has
# no tables registered in Base.metadata and create_all() does nothing.
from models.product import Product
from models.chat_history import ChatHistory

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init_db():
    logger.info("Initializing database tables based on declarative metadata...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables successfully created.")


if __name__ == "__main__":
    init_db()