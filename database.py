# ============================================================
#  src/database.py
#  Responsabilidade: criar e gerenciar o banco de dados SQLite
#  que armazena o histórico de consultas do usuário.
# ============================================================

import sqlite3
import os
from datetime import datetime


# Caminho do banco de dados (relativo à raiz do projeto)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH  = os.path.join(BASE_DIR, "data", "history.db")


def get_connection() -> sqlite3.Connection:
    """
    Abre e retorna uma conexão com o banco SQLite.
    Cria o arquivo e a pasta automaticamente se não existirem.
    """
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Permite acessar colunas pelo nome
    return conn


def init_db() -> None:
    """
    Cria a tabela de histórico se ela ainda não existir.
    Chamado automaticamente na inicialização do app.

    Estrutura da tabela:
      id         → chave primária auto-incrementada
      value      → IP ou domínio consultado
      type       → 'ip' ou 'domain'
      timestamp  → data e hora da consulta
      result     → resumo do resultado (texto)
      success    → 1 se a consulta teve sucesso, 0 se falhou
    """
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                value     TEXT    NOT NULL,
                type      TEXT    NOT NULL,
                timestamp TEXT    NOT NULL,
                result    TEXT    NOT NULL,
                success   INTEGER NOT NULL DEFAULT 1
            )
        """)
        conn.commit()


def save_query(value: str, query_type: str, result: str, success: bool) -> None:
    """
    Salva uma consulta no histórico.

    Parâmetros:
      value      → o IP ou domínio consultado
      query_type → 'ip' ou 'domain'
      result     → string resumindo o resultado
      success    → True se a API respondeu com sucesso
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO history (value, type, timestamp, result, success) VALUES (?, ?, ?, ?, ?)",
            (value, query_type, timestamp, result, int(success))
        )
        conn.commit()


def get_history(limit: int = 100) -> list:
    """
    Retorna os registros do histórico, do mais recente ao mais antigo.

    Parâmetros:
      limit → número máximo de registros a retornar

    Retorna uma lista de sqlite3.Row (acessíveis como dicionários).
    """
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM history ORDER BY id DESC LIMIT ?",
            (limit,)
        ).fetchall()
    return rows


def clear_history() -> None:
    """Remove todos os registros do histórico."""
    with get_connection() as conn:
        conn.execute("DELETE FROM history")
        conn.commit()


def count_history() -> int:
    """Retorna o total de registros no histórico."""
    with get_connection() as conn:
        result = conn.execute("SELECT COUNT(*) FROM history").fetchone()
    return result[0]
