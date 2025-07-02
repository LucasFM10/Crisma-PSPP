import os
import json
from sqlalchemy import create_engine, text
from app.core.config import settings

# --- CONFIGURAÇÃO ---
# Número de registros a serem exportados de cada tabela
ROW_LIMIT = 300
# Diretório de saída para os arquivos JSON
OUTPUT_DIR = "app/db/mock_data"

# Garante que o diretório de saída exista
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Define as queries e os nomes dos arquivos de saída
QUERIES = {
    "procedimentos.json": """
        SELECT pro.seq AS "COD_PROCEDIMENTO", pro.descricao AS "PROCEDIMENTO"
        FROM agh.mbc_procedimento_cirurgicos pro
        WHERE pro.ind_situacao = 'A'
        ORDER BY pro.seq
        FETCH FIRST :limit ROWS ONLY
    """,
    "profissionais.json": """
        SELECT serv.matricula AS "MATRICULA", pes.nome AS "NOME_PROFISSIONAL", serv.matricula AS "PROF_RESPONSAVEL"
        FROM agh.rap_servidores serv
        LEFT JOIN agh.rap_pessoas_fisicas pes ON pes.codigo = serv.pes_codigo
        WHERE serv.ind_situacao = 'A'
        ORDER BY pes.nome
        FETCH FIRST :limit ROWS ONLY
    """,
    "especialidades.json": """
        SELECT esp.seq AS "COD_ESPECIALIDADE", esp.nome_especialidade AS "NOME_ESPECIALIDADE"
        FROM agh.agh_especialidades esp
        WHERE esp.ind_situacao = 'A'
        ORDER BY esp.seq
        FETCH FIRST :limit ROWS ONLY
    """,
    "pacientes.json": """
        SELECT
            pac.nome AS "NOME_PACIENTE", pac.prontuario AS "PRONTUARIO_PAC",
            pac.ddd_fone_residencial AS "DDD_FONE_RESIDENCIAL",
            pac.fone_residencial AS "FONE_RESIDENCIAL",
            pac.ddd_fone_recado AS "DDD_FONE_RECADO",
            pac.fone_recado AS "FONE_RECADO"
        FROM agh.aip_pacientes pac
        ORDER BY pac.prontuario
        FETCH FIRST :limit ROWS ONLY
    """
}

def export_data():
    """Conecta ao banco, executa as queries e salva os resultados em JSON."""
    print("Iniciando a exportação de dados do banco...")
    engine = create_engine(str(settings.DATABASE_URL))

    with engine.connect() as conn:
        for filename, query_str in QUERIES.items():
            print(f"Exportando dados para {filename}...")
            query = text(query_str)
            result = conn.execute(query, {"limit": ROW_LIMIT})
            
            # Converte os resultados em uma lista de dicionários
            data = [dict(row._mapping) for row in result]
            
            # Salva o arquivo JSON
            filepath = os.path.join(OUTPUT_DIR, filename)
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            
            print(f"-> {len(data)} registros salvos em {filepath}")

    print("\nExportação concluída com sucesso!")

if __name__ == "__main__":
    export_data()