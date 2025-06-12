# app/database.py

import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import psycopg2 # Adicione esta importação que pode ter sido esquecida

load_dotenv()

# --- Conexão com o NOVO Banco de Dados (SQLAlchemy) ---
DATABASE_URL = os.getenv("DATABASE_URL_FILA")

# A mágica está aqui: adicionamos o connect_args
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- Conexão com o Banco de Dados LEGADO (Acesso direto) ---
# Esta parte não muda
DB_LEGADO_SETTINGS = {
    "dbname": os.getenv("DB_LEGADO_NAME"),
    "user": os.getenv("DB_LEGADO_USER"),
    "password": os.getenv("DB_LEGADO_PASSWORD"),
    "host": os.getenv("DB_LEGADO_HOST"),
    "port": os.getenv("DB_LEGADO_PORT"),
}

def get_legado_db_connection():
    return psycopg2.connect(**DB_LEGADO_SETTINGS)