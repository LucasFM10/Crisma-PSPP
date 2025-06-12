from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional

# Importa os módulos que criamos
from . import crud, models, schemas, legacy_queries
from .database import SessionLocal, engine

# Cria as tabelas no seu NOVO banco de dados na primeira vez que a API roda
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API Fila Cirúrgica",
    description="Backend para gestão da fila cirúrgica e consulta a sistemas legados.",
    version="2.0.0"
)

# --- Configuração de CORS para permitir que o React se conecte ---
# Adicione a URL do seu frontend React quando ela estiver em produção
origins = [
    "http://localhost:3000", # Endereço padrão de desenvolvimento do React
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Dependência para obter a sessão do banco NOVO ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# =========================================================
# ROTAS PARA A NOVA FILA CIRÚRGICA (Leitura e Escrita no Novo Banco)
# =========================================================
@app.post("/fila", response_model=schemas.FilaRead, tags=["Fila Cirúrgica"])
def criar_entrada_fila(item: schemas.FilaCreate, db: Session = Depends(get_db)):
    """Adiciona um novo paciente à fila cirúrgica."""
    return crud.create_fila_item(db=db, item=item)

@app.get("/fila", response_model=List[schemas.FilaRead], tags=["Fila Cirúrgica"])
def ler_fila(db: Session = Depends(get_db)):
    """Retorna a fila cirúrgica completa, ordenada por prioridade."""
    fila_db = crud.get_fila_ordenada(db=db)
    # Adiciona a posição calculada a cada item antes de retornar
    fila_com_posicao = []
    for i, item in enumerate(fila_db):
        item_schema = schemas.FilaRead.from_orm(item)
        item_schema.posicao = i + 1
        fila_com_posicao.append(item_schema)
    return fila_com_posicao

# Adicione aqui os endpoints PUT/PATCH e DELETE para gerir a fila no futuro

# =========================================================
# ROTAS PARA OS DADOS LEGADOS (Apenas Leitura do Banco AGHU)
# =========================================================
@app.get("/legado/procedimentos", response_model=List[schemas.ProcedimentoLegado], tags=["Dados Legados"])
def buscar_procedimentos(q: Optional[str] = "", skip: int = 0, limit: int = 100):
    """Busca procedimentos no banco legado."""
    return legacy_queries.query_procedimentos(search_term=q, skip=skip, limit=limit)

@app.get("/legado/profissionais", response_model=List[schemas.ProfissionalLegado], tags=["Dados Legados"])
def buscar_profissionais(q: Optional[str] = "", skip: int = 0, limit: int = 100):
    """Busca profissionais no banco legado."""
    return legacy_queries.query_profissionais(search_term=q, skip=skip, limit=limit)

@app.get("/legado/especialidades", response_model=List[schemas.EspecialidadeLegado], tags=["Dados Legados"])
def buscar_especialidades(q: Optional[str] = "", skip: int = 0, limit: int = 100):
    """Busca especialidades no banco legado."""
    return legacy_queries.query_especialidades(search_term=q, skip=skip, limit=limit)

@app.get("/legado/pacientes", response_model=List[schemas.PacienteLegado], tags=["Dados Legados"])
def buscar_pacientes(nome: Optional[str] = None, prontuario: Optional[int] = None, skip: int = 0, limit: int = 20):
    """Busca pacientes no banco legado por nome ou prontuário."""
    if not nome and not prontuario:
        raise HTTPException(status_code=400, detail="Forneça um nome ou prontuário para a busca.")
    return legacy_queries.query_pacientes(nome=nome, prontuario=prontuario, skip=skip, limit=limit)
