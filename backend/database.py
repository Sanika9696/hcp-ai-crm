import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

# Get username from environment or default to 'sanika'
DB_USER = os.getenv("DB_USER", "sanika")
DATABASE_URL = os.getenv("DATABASE_URL", f"postgresql+psycopg2://{DB_USER}@localhost:5432/hcp_crm")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
