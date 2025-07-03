from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text, Connection
from typing import List, Optional

from app.db.session import get_db_connection
from app.schemas.procedimento import Procedimento
from app.core.config import settings
from app.db import mock_service

from typing import List, Optional, Generator 

router = APIRouter()

# --- NOVA DEPENDÊNCIA INTELIGENTE ---
def db_provider() -> Generator[Optional[Connection], None, None]:
    """
    Fornece uma conexão com o banco de dados somente se os dados mock não estiverem em uso.
    """
    if not settings.USE_MOCK_DATA:
        yield from get_db_connection()
    else:
        yield None

@router.get("/", response_model=List[Procedimento], summary="Lista ou busca procedimentos com paginação")
def read_procedimentos(
    term: Optional[str] = None, q: Optional[str] = None,
    page: Optional[int] = None, skip: int = 0, limit: int = 25,
    # --- CORREÇÃO APLICADA AQUI ---
    conn: Optional[Connection] = Depends(db_provider)
):
    search_query = term or q
    if page and page > 0:
        skip = (page - 1) * limit

    if settings.USE_MOCK_DATA:
        results = mock_service.get_mock_data(
            filename="procedimentos.json",
            term=search_query,
            key_fields=["PROCEDIMENTO", "COD_PROCEDIMENTO"],
            skip=skip,
            limit=limit
        )
    else:
        base_query = """
            SELECT pro.seq AS "COD_PROCEDIMENTO", pro.descricao AS "PROCEDIMENTO"
            FROM agh.mbc_procedimento_cirurgicos pro WHERE pro.ind_situacao = 'A'
        """
        params = {"skip": skip, "limit": limit}
        if search_query:
            base_query += " AND (pro.descricao ILIKE :search_term OR CAST(pro.seq AS TEXT) ILIKE :search_term)"
            params["search_term"] = f"%{search_query}%"
        final_query = text(base_query + " ORDER BY pro.seq OFFSET :skip ROWS FETCH NEXT :limit ROWS ONLY")
        results = conn.execute(final_query, params).fetchall()

    return results

@router.get("/{cod_procedimento}", response_model=Procedimento, summary="Busca um procedimento pelo código")
def read_procedimento_by_id(
    cod_procedimento: int, 
    # --- CORREÇÃO APLICADA AQUI ---
    conn: Optional[Connection] = Depends(db_provider)
):
    if settings.USE_MOCK_DATA:
        result = mock_service.get_mock_data_by_id("procedimentos.json", cod_procedimento, "COD_PROCEDIMENTO")
    else:
        query = text("SELECT pro.seq AS \"COD_PROCEDIMENTO\", pro.descricao AS \"PROCEDIMENTO\" FROM agh.mbc_procedimento_cirurgicos pro WHERE pro.ind_situacao = 'A' AND pro.seq = :cod")
        result = conn.execute(query, {"cod": cod_procedimento}).fetchone()
    
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Procedimento não encontrado")
    return result