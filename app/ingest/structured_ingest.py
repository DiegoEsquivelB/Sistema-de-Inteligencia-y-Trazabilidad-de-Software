import json
import os

import pandas as pd
from langchain_core.documents import Document


def load_csv(csv_path):
    df = pd.read_csv(csv_path)
    documents = []

    for index, row in df.iterrows():
        csv_row = index + 2
        content = "\n".join([f"{col}: {row[col]}" for col in df.columns])
        documents.append(
            Document(
                page_content=(
                    f"ARCHIVO CSV: {csv_path}\n"
                    f"FILA: {csv_row}\n\n"
                    f"{content}"
                ),
                metadata={
                    "source": csv_path,
                    "type": "structured",
                    "format": "csv",
                    "row": index,
                    "data_row": csv_row,
                },
            )
        )

    return documents


def _flatten_json(value, prefix=""):
    rows = []

    if isinstance(value, dict):
        for key, child in value.items():
            next_prefix = f"{prefix}.{key}" if prefix else str(key)
            rows.extend(_flatten_json(child, next_prefix))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            next_prefix = f"{prefix}[{index}]"
            rows.extend(_flatten_json(child, next_prefix))
    else:
        rows.append((prefix, value))

    return rows


def load_json(json_path):
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    documents = []
    flattened = _flatten_json(data)

    if not flattened:
        return documents

    content = "\n".join([f"{path}: {value}" for path, value in flattened])
    documents.append(
        Document(
            page_content=(
                f"ARCHIVO JSON: {json_path}\n\n"
                f"{content}"
            ),
            metadata={
                "source": json_path,
                "type": "structured",
                "format": "json",
            },
        )
    )

    return documents


def load_all_structured(directory):
    documents = []

    if not os.path.exists(directory):
        print(f"[WARN] Directorio no encontrado: {directory}")
        return documents

    for root, dirs, files in os.walk(directory):
        for file in files:
            file_path = os.path.join(root, file)
            lower_name = file.lower()

            try:
                if lower_name.endswith(".csv"):
                    documents.extend(load_csv(file_path))
                    print(f"[OK] Cargado CSV: {file_path}")
                elif lower_name.endswith(".json"):
                    documents.extend(load_json(file_path))
                    print(f"[OK] Cargado JSON: {file_path}")
            except Exception as e:
                print(f"[ERROR] Error cargando {file_path}: {e}")

    if not documents:
        print(f"[WARN] No se encontraron CSV/JSON en {directory}")

    return documents
