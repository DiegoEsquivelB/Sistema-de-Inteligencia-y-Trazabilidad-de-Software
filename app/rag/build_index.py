import gc
import os
import shutil
import time

from langchain_community.vectorstores import Chroma
from langchain_ollama import OllamaEmbeddings

from app.config import (
    DATA_DIR,
    DRAWIO_DIR,
    EMBEDDING_MODEL,
    EXCEL_DIR,
    LOCAL_REPOS,
    MERMAID_DIR,
    PDF_DIR,
    REMOTE_REPOS,
    REPOS_DIR,
    VECTORDB_DIR,
)
from app.ingest.drawio_ingest import load_all_drawio
from app.ingest.excel_ingest import load_all_excel
from app.ingest.git_ingest import load_repository
from app.ingest.infra_ingest import load_all_infra
from app.ingest.markdown_ingest import load_all_markdown
from app.ingest.mermaid_ingest import load_all_mermaid
from app.ingest.pdf_ingest import load_all_pdf
from app.ingest.structured_ingest import load_all_structured


def _clear_vector_db():
    gc.collect()
    if not os.path.exists(VECTORDB_DIR):
        return

    try:
        for attempt in range(3):
            try:
                shutil.rmtree(VECTORDB_DIR)
                print("[OK] Indice anterior eliminado correctamente")
                return
            except PermissionError:
                if attempt < 2:
                    print(f"[WAIT] Intento {attempt + 1}/3: Esperando liberacion de archivos...")
                    time.sleep(1)
                else:
                    raise
    except Exception as e:
        print(f"[WARN] No se pudo eliminar {VECTORDB_DIR}: {e}")
        print("Continuando con reconstruccion...")


def build_index():
    print(" Cargando PDFs...")
    pdf_docs = load_all_pdf(PDF_DIR)

    print(" Cargando archivos Excel...")
    excel_docs = load_all_excel(EXCEL_DIR)

    code_docs = []
    for repo in LOCAL_REPOS:
        print(f" Cargando repositorio local: {repo}")
        code_docs.extend(load_repository(repo))

    for repo in REMOTE_REPOS:
        print(f" Cargando repositorio remoto: {repo}")
        code_docs.extend(load_repository(repo))

    print(" Cargando diagramas Draw.io...")
    drawio_docs = load_all_drawio(DRAWIO_DIR)

    print(" Cargando diagramas Mermaid...")
    mermaid_docs = load_all_mermaid(MERMAID_DIR)

    print(" Cargando Markdown general...")
    markdown_docs = load_all_markdown(
        paths=["README.md", DATA_DIR],
        exclude_dirs=[MERMAID_DIR],
    )

    print(" Cargando CSV/JSON...")
    structured_docs = load_all_structured(DATA_DIR)

    print(" Cargando Docker/Kubernetes...")
    infra_docs = load_all_infra([".", REPOS_DIR])

    all_docs = (
        pdf_docs
        + excel_docs
        + code_docs
        + drawio_docs
        + mermaid_docs
        + markdown_docs
        + structured_docs
        + infra_docs
    )

    print(f"\nTotal de documentos indexados: {len(all_docs)}")

    embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL)

    _clear_vector_db()

    vectorstore = Chroma.from_documents(
        documents=all_docs,
        embedding=embeddings,
        persist_directory=VECTORDB_DIR,
    )

    vectorstore.persist()
    print(f"Indice guardado en {VECTORDB_DIR}/\n")

    return vectorstore
