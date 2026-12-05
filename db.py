import os
import mysql.connector
import pandas as pd

# Configurações de acesso ao MySQL.
# Usa variáveis de ambiente quando roda no Docker (definidas no docker-compose),
# ou cai nos valores padrão caso rode localmente.
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", "root"),
    "database": os.getenv("DB_NAME", "gestao_galoes")
}

def get_connection():
    # Abre uma nova conexão com o banco usando os dados acima
    return mysql.connector.connect(**DB_CONFIG)

def executar_consulta(query, params=None):
    # Função para comandos de leitura (SELECT).
    # Retorna um DataFrame do Pandas para facilitar a exibição nas tabelas do Streamlit.
    conn = get_connection()
    try:
        # dictionary=True traz o nome das colunas junto com os valores
        cursor = conn.cursor(dictionary=True)
        # Passa os parâmetros separados da query para evitar SQL Injection
        cursor.execute(query, params or ())
        dados = cursor.fetchall()
        return pd.DataFrame(dados)
    finally:
        # Garante que a conexão sempre seja fechada, mesmo se der erro na consulta
        conn.close()

def executar_comando(query, params=None):
    # Função para comandos de escrita (INSERT, UPDATE, DELETE).
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        conn.commit()  # Confirma e grava a alteração no banco
        # Retorna o ID gerado no último INSERT (usado para vincular ITEM_TRANSACAO)
        return cursor.lastrowid
    finally:
        conn.close()