import os
import re
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


# Text splitter para diagramas mermaid
MERMAID_SPLITTER = RecursiveCharacterTextSplitter(
    chunk_size=3000,
    chunk_overlap=300,
    separators=["\n\n", "\n", "-", " ", ""]
)


def parse_mermaid_flowchart(mermaid_code):
    """
    Convierte un diagrama Mermaid Flowchart a descripción natural
    """
    lines = mermaid_code.strip().split('\n')
    nodes = {}
    connections = []
    
    for line in lines:
        # Saltar líneas vacías y comentarios
        if not line.strip() or line.strip().startswith('%%'):
            continue
        
        # Parsear definiciones de nodos: id["text"] o id(text) o id{{text}}
        node_match = re.search(r'(\w+)\s*[\[\({]+"?([^}\]\)]+)"?[\]\)}]', line)
        if node_match:
            node_id, node_text = node_match.groups()
            nodes[node_id] = node_text.strip()
        
        # Parsear conexiones: id1 --> id2 o id1 -->|label| id2
        conn_match = re.search(r'(\w+)\s*(?:-->|--\|([^|]*)\|-->)\s*(\w+)', line)
        if conn_match:
            from_node = conn_match.group(1)
            label = conn_match.group(2) if conn_match.group(2) else ""
            to_node = conn_match.group(3)
            connections.append({
                'from': from_node,
                'label': label.strip(),
                'to': to_node
            })
    
    # Construir descripción
    description = "DIAGRAMA DE FLUJO (FLOWCHART):\n\n"
    
    if nodes:
        description += "Nodos:\n"
        for node_id, text in nodes.items():
            description += f"  - {node_id}: {text}\n"
    
    if connections:
        description += "\nConexiones/Flujo:\n"
        for conn in connections:
            from_text = nodes.get(conn['from'], conn['from'])
            to_text = nodes.get(conn['to'], conn['to'])
            label = f" ({conn['label']})" if conn['label'] else ""
            description += f"  - {from_text} → {to_text}{label}\n"
    
    return description


def parse_mermaid_sequence(mermaid_code):
    """
    Convierte un diagrama Mermaid Sequence a descripción natural
    """
    lines = mermaid_code.strip().split('\n')
    actors = set()
    interactions = []
    
    for line in lines:
        if not line.strip() or line.strip().startswith('%%'):
            continue
        
        # Parsear actores: participant id
        if 'participant' in line:
            parts = re.search(r'participant\s+(\w+)', line)
            if parts:
                actors.add(parts.group(1))
        
        # Parsear interacciones: Actor1 ->> Actor2: message
        inter_match = re.search(r'(\w+)\s*(?:->>|-->|->)\s*(\w+)\s*:\s*(.+)', line)
        if inter_match:
            from_actor, to_actor, message = inter_match.groups()
            actors.add(from_actor)
            actors.add(to_actor)
            interactions.append({
                'from': from_actor,
                'to': to_actor,
                'message': message.strip()
            })
    
    # Construir descripción
    description = "DIAGRAMA DE SECUENCIA (SEQUENCE):\n\n"
    
    if actors:
        description += f"Actores: {', '.join(sorted(actors))}\n\n"
    
    if interactions:
        description += "Interacciones:\n"
        for i, inter in enumerate(interactions, 1):
            description += f"  {i}. {inter['from']} envía a {inter['to']}: {inter['message']}\n"
    
    return description


def parse_mermaid_class(mermaid_code):
    """
    Convierte un diagrama Mermaid Class a descripción natural
    """
    lines = mermaid_code.strip().split('\n')
    classes = {}
    relationships = []
    
    current_class = None
    
    for line in lines:
        if not line.strip() or line.strip().startswith('%%'):
            continue
        
        # Parsear definición de clase: class ClassName
        class_match = re.search(r'class\s+(\w+)', line)
        if class_match:
            current_class = class_match.group(1)
            classes[current_class] = {'attributes': [], 'methods': []}
            continue
        
        # Parsear métodos y atributos dentro de clases
        if current_class and line.strip() and not line.strip().startswith('class'):
            if '(' in line and ')' in line:
                classes[current_class]['methods'].append(line.strip())
            else:
                classes[current_class]['attributes'].append(line.strip())
        
        # Parsear relaciones: ClassA --|> ClassB (herencia), ClassA --> ClassB (composición)
        rel_match = re.search(r'(\w+)\s*(?:\--|<|>\|--)\s*(\w+)', line)
        if rel_match:
            from_class, to_class = rel_match.groups()
            rel_type = 'hereda de' if '--' in line and '|' in line else 'relacionada con'
            relationships.append({'from': from_class, 'type': rel_type, 'to': to_class})
    
    # Construir descripción
    description = "DIAGRAMA DE CLASES (CLASS):\n\n"
    
    if classes:
        description += "Clases:\n"
        for class_name, class_info in classes.items():
            description += f"  - {class_name}\n"
            if class_info['attributes']:
                description += f"    Atributos: {', '.join(class_info['attributes'])}\n"
            if class_info['methods']:
                description += f"    Métodos: {', '.join(class_info['methods'])}\n"
    
    if relationships:
        description += "\nRelaciones:\n"
        for rel in relationships:
            description += f"  - {rel['from']} {rel['type']} {rel['to']}\n"
    
    return description


def parse_mermaid_state(mermaid_code):
    """
    Convierte un diagrama Mermaid State a descripción natural
    """
    lines = mermaid_code.strip().split('\n')
    states = set()
    transitions = []
    
    for line in lines:
        if not line.strip() or line.strip().startswith('%%'):
            continue
        
        # Parsear estados: state StateName
        if line.strip().startswith('state'):
            state_match = re.search(r'state\s+(\w+)', line)
            if state_match:
                states.add(state_match.group(1))
        
        # Parsear transiciones: State1 --> State2
        trans_match = re.search(r'(\w+)\s*-->\s*(\w+)\s*(?::\s*(.+))?', line)
        if trans_match:
            from_state, to_state, event = trans_match.groups()
            states.add(from_state)
            states.add(to_state)
            transitions.append({
                'from': from_state,
                'event': event.strip() if event else 'transición',
                'to': to_state
            })
    
    # Construir descripción
    description = "DIAGRAMA DE ESTADOS (STATE):\n\n"
    
    if states:
        description += f"Estados: {', '.join(sorted(states))}\n\n"
    
    if transitions:
        description += "Transiciones:\n"
        for trans in transitions:
            description += f"  - {trans['from']} --({trans['event']}--> {trans['to']}\n"
    
    return description


def parse_mermaid_pie(mermaid_code):
    """
    Convierte un diagrama Mermaid Pie a descripción natural
    """
    lines = mermaid_code.strip().split('\n')
    title = ""
    sections = []
    
    for line in lines:
        if not line.strip() or line.strip().startswith('%%'):
            continue
        
        # Parsear título
        if line.strip().startswith('title'):
            title = line.split('title', 1)[1].strip()
        
        # Parsear secciones: "Label" : value
        section_match = re.search(r'"?([^":]+)"?\s*:\s*(\d+)', line)
        if section_match:
            label, value = section_match.groups()
            sections.append({'label': label.strip(), 'value': int(value)})
    
    # Construir descripción
    description = "DIAGRAMA DE PASTEL (PIE):\n\n"
    
    if title:
        description += f"Título: {title}\n\n"
    
    if sections:
        description += "Secciones:\n"
        total = sum(s['value'] for s in sections)
        for section in sections:
            percentage = (section['value'] / total * 100) if total > 0 else 0
            description += f"  - {section['label']}: {section['value']} ({percentage:.1f}%)\n"
    
    return description


def parse_mermaid(mermaid_code):
    """
    Devuelve el código Mermaid con metadatos
    """
    code_lower = mermaid_code.lower().strip()
    
    # Detectar tipo de diagrama
    diagram_type = "diagrama"
    if 'flowchart' in code_lower or 'graph' in code_lower:
        diagram_type = "Flowchart"
    elif 'sequencediagram' in code_lower:
        diagram_type = "Sequence Diagram"
    elif 'classdiagram' in code_lower:
        diagram_type = "Class Diagram"
    elif 'statediagram' in code_lower:
        diagram_type = "State Diagram"
    elif 'pie' in code_lower:
        diagram_type = "Pie Chart"
    elif 'gantt' in code_lower:
        diagram_type = "Gantt Chart"
    
    # Devolver el código como está con descripción
    content = f"DIAGRAMA MERMAID ({diagram_type}):\n\n{mermaid_code}"
    return content, diagram_type


def load_mermaid_from_file(file_path):
    """
    Carga diagramas Mermaid de un archivo .md
    """
    documents = []
    
    if not os.path.exists(file_path):
        print(f"Archivo no encontrado: {file_path}")
        return documents
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Buscar bloques de código Mermaid: ```mermaid ... ```
        mermaid_pattern = r'```mermaid\n(.*?)\n```'
        matches = re.finditer(mermaid_pattern, content, re.DOTALL)
        
        for idx, match in enumerate(matches, 1):
            mermaid_code = match.group(1).strip()
            start_line = content[:match.start(1)].count("\n") + 1
            end_line = start_line + mermaid_code.count("\n")
            
            # Parsear el diagrama
            description, diagram_type = parse_mermaid(mermaid_code)
            
            # Crear documento
            doc = Document(
                page_content=description,
                metadata={
                    "source": file_path,
                    "type": "mermaid",
                    "diagram_type": diagram_type,
                    "diagram_number": idx,
                    "start_line": start_line,
                    "end_line": end_line,
                    "original_code": mermaid_code
                }
            )
            # Chunk large diagrams
            chunks = MERMAID_SPLITTER.split_documents([doc])
            documents.extend(chunks if chunks else [doc])
            print(f"[OK] Cargado diagrama Mermaid #{idx} ({diagram_type}) de {os.path.basename(file_path)}")
        
        if not documents:
            print(f"[WARN] No hay diagramas Mermaid en {file_path}")
    
    except Exception as e:
        print(f"[ERROR] Error al cargar {file_path}: {e}")
    
    return documents


def load_all_mermaid(directory):
    """
    Carga todos los diagramas Mermaid de archivos .md en un directorio
    """
    documents = []
    
    if not os.path.exists(directory):
        print(f"Directorio no encontrado: {directory}")
        return documents
    
    # Buscar archivos .md
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith('.md'):
                file_path = os.path.join(root, file)
                documents.extend(load_mermaid_from_file(file_path))
    
    if not documents:
        print(f"[WARN] No hay archivos .md con diagramas Mermaid en {directory}")
    
    return documents
