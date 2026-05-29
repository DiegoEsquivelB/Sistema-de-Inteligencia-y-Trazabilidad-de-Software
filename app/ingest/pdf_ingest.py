import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


def load_pdf(pdf_path):

    loader = PyPDFLoader(pdf_path)

    documents = loader.load()

    for document in documents:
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
