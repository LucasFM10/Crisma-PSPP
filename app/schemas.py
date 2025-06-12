# app/schemas.py
from pydantic import BaseModel
from typing import Optional, List
import datetime

# --- Esquemas para a Fila Cirúrgica (Novo Banco) ---
class FilaBase(BaseModel):
    prontuario_paciente: int
    cod_procedimento: int
    cod_especialidade: int
    matricula_medico: Optional[int] = None
    
    nome_paciente: str
    descricao_procedimento: str
    nome_especialidade: str

    prioridade: str = 'SEM'
    medida_judicial: bool = False
    situacao: str
    observacoes: Optional[str] = None
    
class FilaCreate(FilaBase):
    pass

class FilaUpdate(BaseModel):
    situacao: Optional[str] = None
    observacoes: Optional[str] = None
    ativo: Optional[bool] = None
    motivo_saida: Optional[str] = None

class FilaRead(FilaBase):
    id: int
    data_entrada: datetime.datetime
    ativo: bool
    motivo_saida: Optional[str] = None
    posicao: Optional[int] = None # Campo calculado

    class Config:
        # CORREÇÃO: trocado 'orm_mode' por 'from_attributes'
        from_attributes = True

# --- Esquemas para os Dados Legados (AGHU) ---
class PacienteLegado(BaseModel):
    nome_paciente: str
    prontuario_pac: int
    ddd_fone_residencial: Optional[str]
    fone_residencial: Optional[str]
    ddd_fone_recado: Optional[str]
    fone_recado: Optional[str]

class EspecialidadeLegado(BaseModel):
    cod_especialidade: int
    nome_especialidade: str

class ProcedimentoLegado(BaseModel):
    cod_procedimento: int
    procedimento: str

class ProfissionalLegado(BaseModel):
    nome_profissional: str
    prof_responsavel: int

