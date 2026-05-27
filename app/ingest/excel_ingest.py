import os

import pandas as pd
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


# Text splitter para datos Excel
EXCEL_SPLITTER = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=100,
    separators=["\n", " ", ""]
)


def load_excel(excel_path):
    sheets = pd.read_excel(excel_path, sheet_name=None)
    documents = []

    for sheet_name, df in sheets.items():
        for index, row in df.iterrows():
            excel_row = index + 2
            content = "\n".join([f"{col}: {row[col]}" for col in df.columns])
            content = (
                f"ARCHIVO EXCEL: {excel_path}\n"
                f"HOJA: {sheet_name}\n"
                f"FILA: {excel_row}\n\n"
                f"{content}"
            )

            doc = Document(
                page_content=content,
                metadata={
                    "source": excel_path,
                    "type": "excel",
                    "sheet_name": sheet_name,
                    "row": index,
                    "excel_row": excel_row,
                },
            )
            # Chunk large rows
            chunks = EXCEL_SPLITTER.split_documents([doc])
            documents.extend(chunks if chunks else [doc])

    return documents


def load_all_excel(directory):
    """
    Carga todos los archivos .xlsx de un directorio.
    """
    documents = []

    if not os.path.exists(directory):
        print(f"[WARN] Directorio no encontrado: {directory}")
        return documents

    excel_files = [
        f for f in os.listdir(directory)
        if f.endswith(".xlsx") or f.endswith(".xls")
    ]

    if not excel_files:
        print(f"[WARN] No hay archivos Excel en {directory}")
        return documents

    for excel_file in excel_files:
        file_path = os.path.join(directory, excel_file)
        try:
            documents.extend(load_excel(file_path))
            print(f"[OK] Cargado Excel: {excel_file}")
        except Exception as e:
            print(f"[ERROR] Error cargando {excel_file}: {e}")

    return documents
