import os

from dotenv import load_dotenv


load_dotenv()


LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.1-8b-instant")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0"))
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
VECTORDB_DIR = os.getenv("VECTORDB_DIR", "vectordb")

DATA_DIR = os.getenv("DATA_DIR", "data")
PDF_DIR = os.getenv("PDF_DIR", os.path.join(DATA_DIR, "pdf"))
EXCEL_DIR = os.getenv("EXCEL_DIR", os.path.join(DATA_DIR, "excel"))
DRAWIO_DIR = os.getenv("DRAWIO_DIR", os.path.join(DATA_DIR, "drawio"))
MERMAID_DIR = os.getenv("MERMAID_DIR", os.path.join(DATA_DIR, "mermaid"))
REPOS_DIR = os.getenv("REPOS_DIR", os.path.join(DATA_DIR, "repos"))

LOCAL_REPOS = [
    repo.strip()
    for repo in os.getenv(
        "LOCAL_REPOS",
        ",".join([
            os.path.join(REPOS_DIR, "banco"),
            os.path.join(REPOS_DIR, "inventario"),
            os.path.join(REPOS_DIR, "tareas"),
            os.path.join(REPOS_DIR, "contactos"),
            os.path.join(REPOS_DIR, "tienda"),
        ]),
    ).split(",")
    if repo.strip()
]

REMOTE_REPOS = [
    repo.strip()
    for repo in os.getenv("REMOTE_REPOS", "DiegoEsquivelB/ReplicacionTuring").split(",")
    if repo.strip()
]
