import os
import re

import requests
from langchain_core.documents import Document


EXTENSIONES_VALIDAS = [
    ".py",
    ".c",
    ".cpp",
    ".h",
    ".hpp",
    ".js",
    ".java",
    ".cs",
    ".sql",
    ".html",
    ".css",
]

# Text splitter para código
CODE_CHUNK_LINES = 80
CODE_CHUNK_OVERLAP = 10


def _line_chunks(lines, chunk_size=CODE_CHUNK_LINES, overlap=CODE_CHUNK_OVERLAP):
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


def _build_code_document(content, source, filename, filepath, extra_metadata=None):
    lines = content.splitlines()
    line_count = len(lines)
    documents = []

    for chunk_number, (start_line, end_line, chunk_lines) in enumerate(_line_chunks(lines), 1):
        metadata = {
            "source": source,
            "type": "code",
            "filename": filename,
            "start_line": start_line,
            "end_line": end_line,
            "total_lines": line_count,
            "chunk": chunk_number,
        }

        if extra_metadata:
            metadata.update(extra_metadata)

        repo = metadata.get("repo")
        repo_line = f"REPO: {repo}\n" if repo else ""
        numbered_content = "\n".join(
            f"{line_number}: {line}"
            for line_number, line in enumerate(chunk_lines, start_line)
        )
        file_context = (
            f"ARCHIVO: {filename}\n"
            f"RUTA: {filepath}\n"
            f"{repo_line}"
            f"LINEAS: {start_line}-{end_line} de {line_count}\n\n"
            f"CODIGO CON NUMERO DE LINEA:\n{numbered_content}"
        )

        documents.append(Document(page_content=file_context, metadata=metadata))

    return documents


def load_github_remote_repo(repo_url):
    """
    Carga archivos de un repositorio de GitHub usando la API.
    Ejemplo: https://github.com/usuario/repo o usuario/repo
    """
    documents = []

    if "github.com" in repo_url:
        match = re.search(r"github\.com/([^/]+)/([^/]+)", repo_url)
        if not match:
            return documents
        owner, repo = match.groups()
    else:
        parts = repo_url.split("/")
        if len(parts) != 2:
            return documents
        owner, repo = parts

    repo = repo.replace(".git", "")
    print(f"Cargando repositorio remoto: {owner}/{repo}")

    api_url = f"https://api.github.com/repos/{owner}/{repo}/contents"

    def fetch_files(path=""):
        try:
            url = f"{api_url}/{path}" if path else api_url
            response = requests.get(url, timeout=10)

            if response.status_code != 200:
                print(f"Error al acceder a {url}: {response.status_code}")
                return

            items = response.json()
            if isinstance(items, dict):
                items = [items]

            for item in items:
                _, ext = os.path.splitext(item["name"])

                if item["type"] == "dir":
                    fetch_files(item["path"])
                elif ext in EXTENSIONES_VALIDAS:
                    try:
                        file_response = requests.get(item["download_url"], timeout=10)
                        if file_response.status_code == 200:
                            filename = item["name"]
                            filepath = item["path"]
                            source = item.get(
                                "html_url",
                                f"https://github.com/{owner}/{repo}/blob/master/{filepath}",
                            )
                            chunks = _build_code_document(
                                content=file_response.text,
                                source=source,
                                filename=filename,
                                filepath=filepath,
                                extra_metadata={
                                    "repo": f"{owner}/{repo}",
                                    "remote": True,
                                },
                            )
                            documents.extend(chunks)
                            print(f"Cargado: {filepath}")
                    except Exception as e:
                        print(f"Error descargando {item['name']}: {e}")

        except Exception as e:
            print(f"Error accediendo a la API: {e}")

    fetch_files()
    print(f"Total de archivos cargados: {len(documents)}")
    return documents


def load_repository(repo_path):
    """
    Carga archivos de codigo de un repositorio.
    Soporta rutas locales y URLs remotas de GitHub.
    """
    if os.path.exists(repo_path):
        return load_repository_local(repo_path)

    if repo_path.startswith("http://") or repo_path.startswith("https://"):
        return load_github_remote_repo(repo_path)

    parts = repo_path.strip("/").split("/")
    if len(parts) == 2 and all(parts):
        return load_github_remote_repo(repo_path)

    return load_repository_local(repo_path)


def load_repository_local(repo_path):
    """Carga archivos de un repositorio local."""
    documents = []

    for root, dirs, files in os.walk(repo_path):
        for file in files:
            extension = os.path.splitext(file)[1]

            if extension in EXTENSIONES_VALIDAS:
                file_path = os.path.join(root, file)

                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = f.read()

                    filename = os.path.basename(file_path)
                    chunks = _build_code_document(
                        content=content,
                        source=file_path,
                        filename=filename,
                        filepath=file_path,
                        extra_metadata={"remote": False},
                    )
                    documents.extend(chunks)

                except Exception as e:
                    print(f"Error cargando {file_path}: {e}")

    return documents
