import os

from langchain_core.documents import Document


INFRA_FILENAMES = {
    "dockerfile",
    "docker-compose.yml",
    "docker-compose.yaml",
    "compose.yml",
    "compose.yaml",
}

INFRA_EXTENSIONS = {
    ".yaml",
    ".yml",
}

KUBERNETES_HINTS = {
    "apiVersion:",
    "kind:",
    "metadata:",
    "spec:",
}

INFRA_CHUNK_LINES = 80
INFRA_CHUNK_OVERLAP = 10


def _line_chunks(lines, chunk_size=INFRA_CHUNK_LINES, overlap=INFRA_CHUNK_OVERLAP):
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


def _is_infra_file(file_path):
    filename = os.path.basename(file_path).lower()
    _, extension = os.path.splitext(filename)

    if filename in INFRA_FILENAMES:
        return True

    if extension in INFRA_EXTENSIONS:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                sample = f.read(3000)
            return any(hint in sample for hint in KUBERNETES_HINTS)
        except Exception:
            return True

    return False


def load_infra_file(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    lines = content.splitlines()
    total_lines = len(lines)
    documents = []

    for chunk_number, (start_line, end_line, chunk_lines) in enumerate(_line_chunks(lines), 1):
        numbered_content = "\n".join(
            f"{line_number}: {line}"
            for line_number, line in enumerate(chunk_lines, start_line)
        )

        documents.append(
            Document(
                page_content=(
                    f"ARCHIVO DE INFRAESTRUCTURA: {file_path}\n"
                    f"LINEAS: {start_line}-{end_line} de {total_lines}\n\n"
                    f"CONTENIDO CON NUMERO DE LINEA:\n{numbered_content}"
                ),
                metadata={
                    "source": file_path,
                    "type": "infra",
                    "filename": os.path.basename(file_path),
                    "start_line": start_line,
                    "end_line": end_line,
                    "total_lines": total_lines,
                    "chunk": chunk_number,
                },
            )
        )

    return documents


def load_all_infra(paths):
    documents = []

    for path in paths:
        if not os.path.exists(path):
            continue

        if os.path.isfile(path):
            if _is_infra_file(path):
                documents.extend(load_infra_file(path))
                print(f"[OK] Cargado Infra: {path}")
            continue

        for root, dirs, files in os.walk(path):
            for file in files:
                file_path = os.path.join(root, file)
                if _is_infra_file(file_path):
                    try:
                        documents.extend(load_infra_file(file_path))
                        print(f"[OK] Cargado Infra: {file_path}")
                    except Exception as e:
                        print(f"[ERROR] Error cargando {file_path}: {e}")

    if not documents:
        print("[WARN] No se encontraron archivos Docker/Kubernetes")

    return documents
