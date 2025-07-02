from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text, Connection
from typing import List, Optional

from app.db.session import get_db_connection
from app.schemas.profissional import Profissional
from app.core.config import settings
from app.db import mock_service

router = APIRouter()

@router.get("/", response_model=List[Profissional], summary="Lista ou busca profissionais com paginação")
def read_profissionais(
    term: Optional[str] = None, q: Optional[str] = None,
    page: Optional[int] = None, skip: int = 0, limit: int = 25,
    conn: Connection = Depends(get_db_connection)
):
    search_query = term or q
    if page and page > 0:
        skip = (page - 1) * limit

    if settings.USE_MOCK_DATA:
        results = mock_service.get_mock_data(
            filename="profissionais.json",
            term=search_query,
            key_fields=["NOME_PROFISSIONAL", "PROF_RESPONSAVEL"],
            skip=skip,
            limit=limit
        )
    else:
        base_query = """
            SELECT serv.matricula AS "MATRICULA", pes.nome AS "NOME_PROFISSIONAL", serv.matricula AS "PROF_RESPONSAVEL"
            FROM agh.rap_servidores serv LEFT JOIN agh.rap_pessoas_fisicas pes ON pes.codigo = serv.pes_codigo
            WHERE serv.ind_situacao = 'A'
        """
        params = {"skip": skip, "limit": limit}
        if search_query:
            base_query += " AND (pes.nome ILIKE :search_term OR CAST(serv.matricula AS TEXT) ILIKE :search_term)"
            params["search_term"] = f"%{search_query}%"
        final_query = text(base_query + " ORDER BY pes.nome OFFSET :skip ROWS FETCH NEXT :limit ROWS ONLY")
        results = conn.execute(final_query, params).fetchall()

    return results

@router.get("/{matricula}", response_model=Profissional, summary="Busca um profissional pela matrícula")
def read_profissional_by_id(matricula: int, conn: Connection = Depends(get_db_connection)):
    if settings.USE_MOCK_DATA:
        result = mock_service.get_mock_data_by_id("profissionais.json", matricula, "PROF_RESPONSAVEL")
    else:
        query = text("""
            SELECT 
                serv.matricula AS "MATRICULA", 
                pes.nome AS "NOME_PROFISSIONAL", 
                serv.matricula AS "PROF_RESPONSAVEL" 
            FROM agh.rap_servidores serv 
            LEFT JOIN agh.rap_pessoas_fisicas pes ON pes.codigo = serv.pes_codigo 
            WHERE serv.ind_situacao = 'A' AND serv.matricula = :matricula
        """)
        # --- FIM DA CORREÇÃO ---
        result = conn.execute(query, {"matricula": matricula}).fetchone()
    
    if result is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profissional não encontrado ou inativo")
    
    return result