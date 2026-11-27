import os
from sqlmodel import create_engine, Session, text
from dotenv import load_dotenv

load_dotenv()

dbName = os.getenv("DB_NAME")
dbUser = os.getenv("DB_USER")
dbPassword = os.getenv("DB_PASSWORD")
dbHost = os.getenv("DB_HOST")

engine= create_engine(f"postgresql://{dbUser}:{dbPassword}@{dbHost}/{dbName}")

def get_session():
    with Session(engine) as session:
        yield session

