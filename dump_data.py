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

def export_data():
    """
    Conecta ao banco, executa as queries de forma dependente 
    (procedimentos -> especialidades) e salva os resultados em JSON.
    """
    print("Iniciando a exportação de dados do banco...")
    engine = create_engine(str(settings.DATABASE_URL))
    
    all_data_to_write = {}

    with engine.connect() as conn:
        # 1. Obter os Procedimentos e suas Especialidades associadas
        # Esta query é baseada na lógica do seu endpoint para garantir consistência.
        # Adicionamos a coluna da chave estrangeira da especialidade.
        print("Buscando procedimentos com especialidades associadas...")
        procedimentos_query = text("""
            SELECT
                phi.seq AS "COD_PROCEDIMENTO",
                phi.descricao AS "PROCEDIMENTO",
                php.esp_seq AS "COD_ESPECIALIDADE_FK"
            FROM
                agh.fat_proced_hosp_internos phi
            JOIN
                agh.aac_proced_hosp_especialidades php ON phi.seq = php.phi_seq
            WHERE
                php.ind_consulta = 'N'
            ORDER BY
                phi.seq
            FETCH FIRST :limit ROWS ONLY
        """)
        result_procedimentos = conn.execute(procedimentos_query, {"limit": ROW_LIMIT})
        procedimentos_data = [dict(row._mapping) for row in result_procedimentos]
        all_data_to_write["procedimentos.json"] = procedimentos_data
        print(f"-> {len(procedimentos_data)} procedimentos com FK de especialidade encontrados.")

        # 2. Extrair IDs únicos de especialidades dos procedimentos obtidos
        if procedimentos_data:
            specialty_ids = sorted(list(set(p["COD_ESPECIALIDADE_FK"] for p in procedimentos_data)))
            print(f"Encontrados {len(specialty_ids)} IDs de especialidades únicas para buscar.")

            # 3. Construir e executar a query para buscar apenas essas especialidades
            if specialty_ids:
                especialidades_query = text("""
                    SELECT esp.seq AS "COD_ESPECIALIDADE", esp.nome_especialidade AS "NOME_ESPECIALIDADE"
                    FROM agh.agh_especialidades esp
                    WHERE esp.ind_situacao = 'A' AND esp.seq IN :ids
                    ORDER BY esp.seq
                """)
                result_especialidades = conn.execute(especialidades_query, {"ids": tuple(specialty_ids)})
                especialidades_data = [dict(row._mapping) for row in result_especialidades]
                all_data_to_write["especialidades.json"] = especialidades_data
            else:
                all_data_to_write["especialidades.json"] = [] # Garante arquivo vazio se não encontrar IDs
        else:
            # Caso a query de procedimentos não retorne nada
            all_data_to_write["especialidades.json"] = []
        
        print(f"-> {len(all_data_to_write.get('especialidades.json', []))} especialidades correspondentes salvas.")

        # 4. Processar as outras tabelas independentes (profissionais, pacientes)
        INDEPENDENT_QUERIES = {
            "profissionais.json": """
                SELECT serv.matricula AS "MATRICULA", pes.nome AS "NOME_PROFISSIONAL", serv.matricula AS "PROF_RESPONSAVEL"
                FROM agh.rap_servidores serv
                LEFT JOIN agh.rap_pessoas_fisicas pes ON pes.codigo = serv.pes_codigo
                WHERE serv.ind_situacao = 'A'
                ORDER BY pes.nome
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

        for filename, query_str in INDEPENDENT_QUERIES.items():
            print(f"Exportando dados para {filename}...")
            query = text(query_str)
            result = conn.execute(query, {"limit": ROW_LIMIT})
            data = [dict(row._mapping) for row in result]
            all_data_to_write[filename] = data
            print(f"-> {len(data)} registros encontrados para {filename}.")

    # 5. Escrever todos os dados coletados para os arquivos JSON
    print("\nSalvando arquivos JSON...")
    for filename, data in all_data_to_write.items():
        filepath = os.path.join(OUTPUT_DIR, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        print(f"-> Arquivo salvo: {filepath}")

    print("\nExportação concluída com sucesso!")

if __name__ == "__main__":
    export_data()