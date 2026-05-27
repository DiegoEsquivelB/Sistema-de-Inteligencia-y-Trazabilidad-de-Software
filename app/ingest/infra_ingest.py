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
    numbered_content = "\n".join(
        [f"{idx}: {line}" for idx, line in enumerate(lines, 1)]
    )

    return Document(
        page_content=(
            f"ARCHIVO DE INFRAESTRUCTURA: {file_path}\n"
            f"LINEAS: 1-{len(lines)}\n\n"
            f"CONTENIDO CON NUMERO DE LINEA:\n{numbered_content}"
        ),
        metadata={
            "source": file_path,
            "type": "infra",
            "filename": os.path.basename(file_path),
            "start_line": 1,
            "end_line": len(lines),
        },
    )


def load_all_infra(paths):
    documents = []

    for path in paths:
        if not os.path.exists(path):
            continue

        if os.path.isfile(path):
            if _is_infra_file(path):
                documents.append(load_infra_file(path))
                print(f"[OK] Cargado Infra: {path}")
            continue

        for root, dirs, files in os.walk(path):
            for file in files:
                file_path = os.path.join(root, file)
                if _is_infra_file(file_path):
                    try:
                        documents.append(load_infra_file(file_path))
                        print(f"[OK] Cargado Infra: {file_path}")
                    except Exception as e:
                        print(f"[ERROR] Error cargando {file_path}: {e}")

    if not documents:
        print("[WARN] No se encontraron archivos Docker/Kubernetes")

    return documents
