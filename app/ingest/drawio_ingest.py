import xml.etree.ElementTree as ET
import os
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


# Text splitter para diagramas
DIAGRAM_SPLITTER = RecursiveCharacterTextSplitter(
    chunk_size=3000,
    chunk_overlap=300,
    separators=["\n\n", "\n", "-", " ", ""]
)


def load_drawio(drawio_path):
    """
    Carga archivos Draw.io (.drawio) y extrae el contenido como documentos.
    Draw.io files son archivos XML con información de diagramas.
    """
    documents = []
    
    if not os.path.exists(drawio_path):
        print(f"Archivo no encontrado: {drawio_path}")
        return documents
    
    try:
        # Parsear archivo XML
        tree = ET.parse(drawio_path)
        root = tree.getroot()
        
        # Extraer información del diagrama
        mxfile = root
        diagrams = mxfile.findall('.//diagram')
        
        for diagram_idx, diagram in enumerate(diagrams):
            diagram_name = diagram.get('name', f'Diagram {diagram_idx + 1}')
            
            # Extraer todas las celdas (formas, texto, conexiones)
            mxGraphModel = diagram.find('.//mxGraphModel')
            if mxGraphModel is not None:
                root_elem = mxGraphModel.find('.//root')
                if root_elem is not None:
                    cells = root_elem.findall('.//mxCell')
                    
                    # Extraer texto y propiedades
                    content = f"Diagrama: {diagram_name}\n\n"
                    
                    for cell in cells:
                        value = cell.get('value', '').strip()
                        if value:
                            content += f"- {value}\n"
                        
                        # Buscar etiquetas mxGeometry para obtener información de posición/tamaño
                        geometry = cell.find('.//mxGeometry')
                        if geometry is not None and value:
                            x = geometry.get('x', '0')
                            y = geometry.get('y', '0')
                            width = geometry.get('width', 'auto')
                            height = geometry.get('height', 'auto')
                    
                    # Crear documento con el contenido extraído
                    doc = Document(
                        page_content=content,
                        metadata={
                            "source": drawio_path,
                            "diagram_name": diagram_name,
                            "type": "drawio"
                        }
                    )
                    # Chunk large diagrams
                    chunks = DIAGRAM_SPLITTER.split_documents([doc])
                    documents.extend(chunks if chunks else [doc])
        
        print(f"[OK] Cargado archivo DrawIO: {drawio_path} ({len(diagrams)} diagramas)")
        
    except ET.ParseError as e:
        print(f"[ERROR] Error al parsear XML en {drawio_path}: {e}")
    except Exception as e:
        print(f"[ERROR] Error al cargar {drawio_path}: {e}")
    
    return documents


def load_all_drawio(directory):
    """
    Carga todos los archivos .drawio de un directorio
    """
    documents = []
    
    if not os.path.exists(directory):
        print(f"Directorio no encontrado: {directory}")
        return documents
    
    drawio_files = [f for f in os.listdir(directory) if f.endswith('.drawio')]
    
    if not drawio_files:
        print(f"[WARN] No hay archivos .drawio en {directory}")
        return documents
    
    for drawio_file in drawio_files:
        file_path = os.path.join(directory, drawio_file)
        documents.extend(load_drawio(file_path))
    
    return documents
