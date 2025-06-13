# app/models.py
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Enum
from .database import Base # Importa a Base declarativa
import datetime
import enum

# Usando Enums para alinhar com os tipos do frontend
class PatientCondition(str, enum.Enum):
    ELETIVO = "ELETIVO"
    ONCOLOGICO = "ONCOLOGICO"
    JUDICIALIZADO = "JUDICIALIZADO"

class ProjectType(str, enum.Enum):
    SEM_PROJETO = "SEM_PROJETO"
    MULTIRAO = "MULTIRAO"
    ACADEMICO = "ACADEMICO"

class SchedulingStatus(str, enum.Enum):
    NAO_AGENDADO = "NAO_AGENDADO"
    AGENDADO = "AGENDADO"

class FilaCirurgica(Base): # Herda de Base para ser um modelo SQLAlchemy
    __tablename__ = "fila_cirurgica" # Nome da tabela no banco de dados

    id = Column(Integer, primary_key=True, index=True) # Coluna de ID, chave primária
    
    # --- IDs que referenciam o sistema legado ---
    patient_id = Column(Integer, index=True) # Prontuário do paciente
    specialty_id = Column(Integer)
    procedure_id = Column(Integer)
    doctor_id = Column(Integer, nullable=True)

    # --- Campos para a lógica da fila ---
    entry_date = Column(DateTime, default=datetime.datetime.utcnow)
    condition = Column(Enum(PatientCondition), default=PatientCondition.ELETIVO)
    project = Column(Enum(ProjectType), default=ProjectType.SEM_PROJETO)
    scheduling_status = Column(Enum(SchedulingStatus), default=SchedulingStatus.NAO_AGENDADO)
    
    # --- Campos para gestão ---
    justification = Column(String, nullable=True)
    updated_by = Column(String, nullable=True)
    
    ativo = Column(Boolean, default=True)
    removal_reason = Column(String, nullable=True)
    removed_by = Column(String, nullable=True)