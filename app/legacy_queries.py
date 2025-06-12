import psycopg2
from fastapi import HTTPException
import os
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do ficheiro .env
load_dotenv()

# Centraliza a configuração da conexão com o banco legado
DB_LEGADO_SETTINGS = {
    "dbname": os.getenv("DB_LEGADO_NAME", "dbaghu"),
    "user": os.getenv("DB_LEGADO_USER", "ugen_integra"),
    "password": os.getenv("DB_LEGADO_PASSWORD"),
    "host": os.getenv("DB_LEGADO_HOST", "10.40.2.44"),
    "port": os.getenv("DB_LEGADO_PORT", "6544"),
}

def _execute_legado_query(query: str, params: tuple = None):
    """
    Função helper interna para conectar, executar e fechar a conexão.
    Evita a repetição de código.
    """
    conn = None
    try:
        conn = psycopg2.connect(**DB_LEGADO_SETTINGS)
        cursor = conn.cursor()
        cursor.execute("SET search_path = agh")
        cursor.execute(query, params)
        # Pega os nomes das colunas a partir do cursor para um mapeamento dinâmico
        colunas = [desc[0] for desc in cursor.description]
        return [dict(zip(colunas, row)) for row in cursor.fetchall()]
    except psycopg2.Error as e:
        # Em caso de erro, lança uma exceção que a API pode capturar
        raise HTTPException(status_code=500, detail=f"Erro no banco de dados legado: {e}")
    finally:
        if conn:
            conn.close()

def query_procedimentos(search_term: str = "", skip: int = 0, limit: int = 100):
    """Consulta procedimentos cirúrgicos ativos no banco AGHU."""
    query = """
        SELECT
            pro.seq AS cod_procedimento,
            pro.descricao AS procedimento
        FROM
            mbc_procedimento_cirurgicos pro
        WHERE
            pro.ind_situacao = 'A' AND pro.descricao ILIKE %s
        ORDER BY
            pro.descricao
        LIMIT %s OFFSET %s;
    """
    params = (f"%{search_term}%", limit, skip)
    return _execute_legado_query(query, params)

def query_profissionais(search_term: str = "", skip: int = 0, limit: int = 100):
    """Consulta profissionais ativos no banco AGHU."""
    query = """
        SELECT
            pes.nome AS nome_profissional,
            serv.matricula AS prof_responsavel
        FROM
            rap_servidores serv
        LEFT JOIN
            rap_pessoas_fisicas pes ON pes.codigo = serv.pes_codigo
        WHERE
            serv.ind_situacao = 'A' AND pes.nome ILIKE %s
        ORDER BY
            pes.nome
        LIMIT %s OFFSET %s;
    """
    params = (f"%{search_term}%", limit, skip)
    return _execute_legado_query(query, params)

def query_especialidades(search_term: str = "", skip: int = 0, limit: int = 100):
    """Consulta especialidades ativas no banco AGHU."""
    query = """
        SELECT
            esp.seq AS cod_especialidade,
            esp.nome_especialidade
        FROM
            agh_especialidades esp
        WHERE
            esp.ind_situacao = 'A' AND esp.nome_especialidade ILIKE %s
        ORDER BY
            esp.nome_especialidade
        LIMIT %s OFFSET %s;
    """
    params = (f"%{search_term}%", limit, skip)
    return _execute_legado_query(query, params)

def query_pacientes(nome: str = None, prontuario: int = None, skip: int = 0, limit: int = 20):
    """Busca pacientes por nome ou prontuário no banco AGHU."""
    base_query = """
        SELECT
            pac.nome AS nome_paciente,
            pac.prontuario AS prontuario_pac,
            pac.ddd_fone_residencial,
            pac.fone_residencial,
            pac.ddd_fone_recado,
            pac.fone_recado
        FROM
            aip_pacientes pac
        WHERE 1=1
    """
    params = []
    if nome:
        base_query += " AND pac.nome ILIKE %s"
        params.append(f"%{nome}%")
    if prontuario:
        base_query += " AND pac.prontuario = %s"
        params.append(prontuario)

    base_query += " ORDER BY pac.nome LIMIT %s OFFSET %s;"
    params.extend([limit, skip])

    return _execute_legado_query(base_query, tuple(params))

