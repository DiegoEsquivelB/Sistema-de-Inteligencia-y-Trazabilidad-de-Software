import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


def _repair_mojibake(text):
    markers = ("Ã", "Â", "â€", "â€œ", "â€", "â€™")
    if not text or not any(marker in text for marker in markers):
        return text

    try:
        return text.encode("latin1").decode("utf-8")
    except UnicodeError:
        replacements = {
            "Ã¡": "á",
            "Ã©": "é",
            "Ã­": "í",
            "Ã³": "ó",
            "Ãº": "ú",
            "Ã±": "ñ",
            "Ã": "Á",
            "Ã‰": "É",
            "Ã": "Í",
            "Ã“": "Ó",
            "Ãš": "Ú",
            "Ã‘": "Ñ",
            "Â¿": "¿",
            "Â¡": "¡",
            "Âº": "º",
            "Âª": "ª",
            "â€œ": '"',
            "â€": '"',
            "â€˜": "'",
            "â€™": "'",
            "â€“": "-",
            "â€”": "-",
            "â€¦": "...",
        }
        for broken, fixed in replacements.items():
            text = text.replace(broken, fixed)
        return text


def load_pdf(pdf_path):

    loader = PyPDFLoader(pdf_path)

    documents = loader.load()

    for document in documents:
        document.page_content = _repair_mojibake(document.page_content)
        page = document.metadata.get("page")
        document.metadata.update({
            "type": "pdf",
            "source": pdf_path,
            "page_number": page + 1 if isinstance(page, int) else None,
            "filename": os.path.basename(pdf_path),
        })

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = splitter.split_documents(documents)

    return chunks


def load_all_pdf(directory):
    """
    Carga todos los archivos .pdf de un directorio
    """
    documents = []
    
    if not os.path.exists(directory):
        print(f"[WARN] Directorio no encontrado: {directory}")
        return documents
    
    pdf_files = [f for f in os.listdir(directory) if f.endswith('.pdf')]
    
    if not pdf_files:
        print(f"[WARN] No hay archivos .pdf en {directory}")
        return documents
    
    for pdf_file in pdf_files:
        file_path = os.path.join(directory, pdf_file)
        try:
            documents.extend(load_pdf(file_path))
            print(f"[OK] Cargado PDF: {pdf_file}")
        except Exception as e:
            print(f"[ERROR] Error cargando {pdf_file}: {e}")
    
    return documents
