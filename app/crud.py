# app/crud.py
from sqlalchemy.orm import Session
from sqlalchemy import case
from . import models, schemas

def get_fila_ordenada(db: Session):
    # Traduz a lógica de ordenação do Django para SQLAlchemy
    prioridade_num = case(
        (models.ListaEspera.medida_judicial == True, 0),
        (models.ListaEspera.prioridade == 'ONC', 1),
        (models.ListaEspera.prioridade == 'BRE', 2),
        else_=3
    ).label("prioridade_num")

    # A lógica de `demanda_pedagogica` viveria aqui se tivéssemos a fonte de dados.
    
    query_result = db.query(models.ListaEspera)\
        .filter(models.ListaEspera.ativo == True)\
        .order_by(prioridade_num, models.ListaEspera.data_entrada)\
        .all()
    
    return query_result

def create_fila_item(db: Session, item: schemas.FilaCreate):
    db_item = models.ListaEspera(**item.dict())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item