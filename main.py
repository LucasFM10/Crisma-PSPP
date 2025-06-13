# main.py
import os
import psycopg2
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv

# Carrega as variáveis do ficheiro .env para o ambiente
load_dotenv()

# --- Configuração da API ---
app = FastAPI(
    title="API de Teste para Banco Legado",
    description="Um primeiro passo para validar a conexão com o banco de dados AGHU.",
    version="0.1.0"
)

# --- Modelo de Dados para a Resposta ---
# Define que a resposta será uma lista de objetos, onde cada objeto tem uma chave "nome_tabela"
class Tabela(BaseModel):
    nome_tabela: str

# --- Lógica de Conexão com o Banco ---
DB_LEGADO_SETTINGS = {
    "dbname": os.getenv("DB_LEGADO_NAME"),
    "user": os.getenv("DB_LEGADO_USER"),
    "password": os.getenv("DB_LEGADO_PASSWORD"),
    "host": os.getenv("DB_LEGADO_HOST"),
    "port": os.getenv("DB_LEGADO_PORT"),
}

# --- O Nosso Primeiro Endpoint ---
@app.get("/listar-tabelas", response_model=List[Tabela], tags=["Teste de Conexão"])
def get_primeiras_tabelas():
    """
    Conecta-se ao banco de dados legado, busca o nome das 10 primeiras
    tabelas no schema 'agh' e as retorna.
    """
    conn = None
    try:
        # 1. Estabelece a conexão
        conn = psycopg2.connect(**DB_LEGADO_SETTINGS)
        cursor = conn.cursor()

        # 2. Define o schema (a "pasta") onde vamos procurar
        cursor.execute("SET search_path = agh")

        # 3. Executa a query para buscar os nomes das tabelas
        query = """
            SELECT tablename FROM pg_catalog.pg_tables
            WHERE schemaname = 'agh'
            ORDER BY tablename
            LIMIT 10;
        """
        cursor.execute(query)
        
        # 4. Pega os resultados
        resultados = cursor.fetchall()
        
        # 5. Formata os resultados para o modelo 'Tabela' e retorna
        return [{"nome_tabela": row[0]} for row in resultados]

    except psycopg2.Error as e:
        # Se algo der errado, a API retornará um erro claro
        raise HTTPException(status_code=500, detail=f"Erro no banco de dados: {e}")
    finally:
        # 6. Garante que a conexão seja sempre fechada, mesmo se ocorrer um erro
        if conn:
            conn.close()

