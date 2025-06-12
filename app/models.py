# app/models.py
from sqlalchemy import Column, Integer, String, DateTime, Boolean
from .database import Base
import datetime

class ListaEspera(Base):
    __tablename__ = "lista_espera"

    id = Column(Integer, primary_key=True, index=True)
    
    # IDs que vêm do sistema legado
    prontuario_paciente = Column(Integer, index=True)
    cod_procedimento = Column(Integer)
    cod_especialidade = Column(Integer)
    matricula_medico = Column(Integer, nullable=True)

    # Informações guardadas para facilitar a exibição
    nome_paciente = Column(String)
    descricao_procedimento = Column(String)
    nome_especialidade = Column(String)
    
    data_entrada = Column(DateTime, default=datetime.datetime.utcnow)
    prioridade = Column(String, default='SEM') # ONC, BRE, SEM
    medida_judicial = Column(Boolean, default=False)
    situacao = Column(String)
    observacoes = Column(String, nullable=True)
    
    ativo = Column(Boolean, default=True)
    motivo_saida = Column(String, nullable=True)