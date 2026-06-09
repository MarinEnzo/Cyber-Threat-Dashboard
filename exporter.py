# ============================================================
#  src/exporter.py
#  Responsabilidade: exportar o histórico de consultas
#  para um arquivo CSV na pasta exports/.
# ============================================================

import csv
import os
from datetime import datetime

from database import get_history


BASE_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPORTS_DIR = os.path.join(BASE_DIR, "exports")

# Colunas do CSV exportado
CSV_COLUMNS = ["id", "value", "type", "timestamp", "result", "success"]


def export_to_csv() -> str:
    """
    Exporta todo o histórico de consultas para um arquivo CSV.

    O nome do arquivo inclui a data e hora atual para evitar
    sobrescrever exportações anteriores.

    Retorna o caminho completo do arquivo gerado.
    Lança RuntimeError se não houver dados para exportar.
    """
    rows = get_history(limit=10000)  # Exporta até 10.000 registros

    if not rows:
        raise RuntimeError("Nenhum registro encontrado para exportar.")

    # Garante que a pasta exports/ existe
    os.makedirs(EXPORTS_DIR, exist_ok=True)

    # Nome do arquivo com timestamp para não sobrescrever
    filename  = f"history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    filepath  = os.path.join(EXPORTS_DIR, filename)

    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(CSV_COLUMNS)  # Cabeçalho

        for row in rows:
            writer.writerow([
                row["id"],
                row["value"],
                row["type"],
                row["timestamp"],
                row["result"],
                "Sim" if row["success"] else "Não",
            ])

    return filepath
