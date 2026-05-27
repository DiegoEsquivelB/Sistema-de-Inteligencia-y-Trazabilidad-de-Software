import os

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


def load_markdown(markdown_path):
    documents = []

    if not os.path.exists(markdown_path):
        print(f"[WARN] Archivo Markdown no encontrado: {markdown_path}")
        return documents

    with open(markdown_path, "r", encoding="utf-8") as f:
        content = f.read()

    base_content = (
        f"ARCHIVO MARKDOWN: {markdown_path}\n\n"
        f"{content}"
    )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1200,
        chunk_overlap=200,
    )

    chunks = splitter.split_text(base_content)
    for index, chunk in enumerate(chunks, 1):
        documents.append(
            Document(
                page_content=chunk,
                metadata={
                    "source": markdown_path,
                    "type": "markdown",
                    "chunk": index,
                },
            )
        )

    return documents


def load_all_markdown(paths, exclude_dirs=None):
    documents = []
    exclude_dirs = {os.path.normpath(path) for path in (exclude_dirs or [])}

    for path in paths:
        if not os.path.exists(path):
            continue

        if os.path.isfile(path) and path.endswith(".md"):
            documents.extend(load_markdown(path))
            print(f"[OK] Cargado Markdown: {path}")
            continue

        for root, dirs, files in os.walk(path):
            normalized_root = os.path.normpath(root)
            if any(normalized_root.startswith(excluded) for excluded in exclude_dirs):
                continue

            for file in files:
                if file.endswith(".md"):
                    file_path = os.path.join(root, file)
                    documents.extend(load_markdown(file_path))
                    print(f"[OK] Cargado Markdown: {file_path}")

    if not documents:
        print("[WARN] No se encontraron archivos Markdown generales")

    return documents
