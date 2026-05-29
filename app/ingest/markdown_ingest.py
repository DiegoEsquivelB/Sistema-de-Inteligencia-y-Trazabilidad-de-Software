import os

from langchain_core.documents import Document


MARKDOWN_CHUNK_LINES = 45
MARKDOWN_CHUNK_OVERLAP = 8


def _line_chunks(lines, chunk_size=MARKDOWN_CHUNK_LINES, overlap=MARKDOWN_CHUNK_OVERLAP):
    if not lines:
        yield 1, 1, []
        return

    start = 0
    total = len(lines)

    while start < total:
        end = min(start + chunk_size, total)
        yield start + 1, end, lines[start:end]

        if end == total:
            break
        start = max(end - overlap, start + 1)


def load_markdown(markdown_path):
    documents = []

    if not os.path.exists(markdown_path):
        print(f"[WARN] Archivo Markdown no encontrado: {markdown_path}")
        return documents

    with open(markdown_path, "r", encoding="utf-8") as f:
        content = f.read()

    lines = content.splitlines()
    total_lines = len(lines)

    for index, (start_line, end_line, chunk_lines) in enumerate(_line_chunks(lines), 1):
        numbered_content = "\n".join(
            f"{line_number}: {line}"
            for line_number, line in enumerate(chunk_lines, start_line)
        )
        documents.append(
            Document(
                page_content=(
                    f"ARCHIVO MARKDOWN: {markdown_path}\n"
                    f"LINEAS: {start_line}-{end_line} de {total_lines}\n\n"
                    f"CONTENIDO CON NUMERO DE LINEA:\n{numbered_content}"
                ),
                metadata={
                    "source": markdown_path,
                    "type": "markdown",
                    "chunk": index,
                    "start_line": start_line,
                    "end_line": end_line,
                    "total_lines": total_lines,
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
