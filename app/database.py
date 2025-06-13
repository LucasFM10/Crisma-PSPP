# app/database.py

import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

# --- Conexão com o NOVO Banco de Dados (SQLAlchemy) ---
DATABASE_URL = os.getenv("DATABASE_URL_FILA") # Pega a URL do .env

# create_engine: Cria uma instância do motor do banco de dados.
# O connect_args é adicionado para compatibilidade e pode ser útil em alguns cenários.
engine = create_engine(
    DATABASE_URL,
    # connect_args={"check_same_thread": False} # Apenas para SQLite, não use para PostgreSQL em produção
)

# sessionmaker: Cria uma classe de sessão. Cada instância de SessionLocal será uma sessão de banco de dados.
# autocommit=False: Não faz commit automaticamente após cada operação.
# autoflush=False: Não faz flush automaticamente antes de cada operação.
# bind=engine: Vincula a sessão ao motor do banco de dados.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# declarative_base: Retorna uma classe base que nossas classes de modelo herdarão.
# Esta classe base permite que o SQLAlchemy saiba sobre os mapeamentos das tabelas.
Base = declarative_base()

# Função para obter a sessão do banco de dados (dependência para o FastAPI)
def get_db():
    db = SessionLocal() # Cria uma nova sessão
    try:
        yield db # Retorna a sessão para o endpoint que a solicitou
    finally:
        db.close() # Garante que a sessão seja fechada após a requisição