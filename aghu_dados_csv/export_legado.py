# export_legado.py

import os
import psycopg2
import csv
from dotenv import load_dotenv

# Carrega as variáveis do ficheiro .env para o ambiente
# Exatamente como no seu main.py
load_dotenv()

# --- Lógica de Conexão com o Banco (copiada do seu main.py) ---
DB_LEGADO_SETTINGS = {
    "dbname": os.getenv("DB_LEGADO_NAME"),
    "user": os.getenv("DB_LEGADO_USER"),
    "password": os.getenv("DB_LEGADO_PASSWORD"),
    "host": os.getenv("DB_LEGADO_HOST"),
    "port": os.getenv("DB_LEGADO_PORT"),
}

# --- Nossas Consultas SQL ---
# As mesmas que definimos antes, prontas para serem executadas.

query_procedimentos = """
    SELECT pro.seq AS "COD_PROCEDIMENTO", pro.descricao AS "PROCEDIMENTO"
    FROM agh.mbc_procedimento_cirurgicos pro
    WHERE pro.ind_situacao = 'A'
    ORDER BY pro.seq
    LIMIT 300;
"""

query_profissionais = """
    SELECT pes.nome AS "NOME_PROFISSIONAL", serv.matricula AS "PROF_RESPONSAVEL"
    FROM agh.rap_servidores serv
    LEFT JOIN agh.rap_pessoas_fisicas pes ON pes.codigo = serv.pes_codigo
    WHERE serv.ind_situacao = 'A'
    ORDER BY pes.nome
    LIMIT 300;
"""

query_especialidades = """
    SELECT esp.seq AS "COD_ESPECIALIDADE", esp.nome_especialidade AS "NOME_ESPECIALIDADE"
    FROM agh.agh_especialidades esp
    WHERE esp.ind_situacao = 'A'
    ORDER BY esp.seq
    LIMIT 300;
"""

query_pacientes = """
    SELECT pac.nome AS "NOME_PACIENTE", pac.prontuario AS "PRONTUARIO_PAC",
           pac.ddd_fone_residencial, pac.fone_residencial,
           pac.ddd_fone_recado, pac.fone_recado
    FROM agh.aip_pacientes pac
    ORDER BY pac.prontuario
    LIMIT 300;
"""

# --- Função para Exportar ---
def exportar_para_csv(sql_query: str, nome_arquivo: str):
    """
    Conecta ao banco, executa uma query e salva o resultado em um arquivo CSV.
    """
    print(f"Iniciando exportação para {nome_arquivo}...")
    conn = None
    try:
        # 1. Estabelece a conexão, usando as mesmas configurações da sua API
        conn = psycopg2.connect(**DB_LEGADO_SETTINGS)
        cursor = conn.cursor()

        # 2. Define o schema, como no seu endpoint de teste
        cursor.execute("SET search_path = agh")

        # 3. Executa a query para buscar os dados
        cursor.execute(sql_query)
        resultados = cursor.fetchall()

        if not resultados:
            print(f"A consulta para {nome_arquivo} não retornou resultados.")
            return

        # 4. Pega os nomes das colunas a partir do cursor
        headers = [desc[0] for desc in cursor.description]

        # 5. Escreve os resultados em um arquivo CSV
        with open(nome_arquivo, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(headers) # Escreve o cabeçalho
            writer.writerows(resultados) # Escreve todas as linhas de dados

        print(f"✅ Sucesso! {len(resultados)} linhas exportadas para {nome_arquivo}")

    except psycopg2.Error as e:
        print(f"❌ Erro no banco de dados ao tentar gerar {nome_arquivo}: {e}")
    finally:
        # 6. Garante que a conexão seja sempre fechada
        if conn:
            conn.close()

# --- Execução Principal ---
if __name__ == "__main__":
    # Chamamos a função de exportação para cada consulta
    exportar_para_csv(query_procedimentos, "procedimentos.csv")
    exportar_para_csv(query_profissionais, "profissionais.csv")
    exportar_para_csv(query_especialidades, "especialidades.csv")
    exportar_para_csv(query_pacientes, "pacientes.csv")
    print("\nProcesso de exportação finalizado.")