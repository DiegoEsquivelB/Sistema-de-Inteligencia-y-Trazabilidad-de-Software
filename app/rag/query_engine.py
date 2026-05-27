import re
import unicodedata
from difflib import SequenceMatcher
from collections import defaultdict

from langchain_core.documents import Document
from langchain_ollama import OllamaLLM

from app.config import LLM_MODEL


STOPWORDS = {
    "a", "al", "como", "con", "cual", "cuales", "de", "del", "el", "en",
    "es", "la", "las", "lo", "los", "me", "para", "por", "que", "se",
    "si", "su", "sus", "tiene", "un", "una", "y",
}


SYNONYMS = {
    "funcion": {"metodo", "función", "procedimiento", "operacion", "rutina"},
    "variable": {"atributo", "campo", "parámetro", "propiedad"},
    "diagrama": {"gráfico", "esquema", "imagen", "visual", "flujo"},
    "clase": {"objeto", "tipo", "estructura", "interfaz"},
    "código": {"código", "fuente", "programa", "script"},
    "usuario": {"persona", "actor", "cliente", "agente"},
    "producto": {"artículo", "item", "elemento", "recurso"},
    "tareas": {"actividades", "pendientes", "trabajos", "acciones"},
    "contacto": {"persona", "registro", "entrada"},
    "inventario": {"almacen", "stock", "existencias"},
    "transaccion": {"operacion", "movimiento", "registro", "transferencia"},
    "cuenta": {"usuario", "perfil", "acceso"},
    "carrito": {"compra", "orden", "pedido"},
    "articulo": {"producto", "item", "elemento"},
    "almacen": {"inventario", "stock", "bodega"},
    "agenda": {"calendario", "fechas", "citas"},
}

CODE_TERMS = {
    "archivo", "clase", "codigo", "funcion", "funciones", "metodo",
    "metodos", "programa", "repo", "repositorio", "script", "turing",
    "linea", "lineas", "usa", "usan", "utiliza", "utilizan", "llama",
    "llaman", "variable", "variables", "import", "return", "python",
    "javascript", "java", "sql", "cpp", "csharp", "carrito", "cuenta",
    "usuario", "usuarios", "producto", "productos", "tarea", "contacto",
    "agenda", "transaccion", "transacciones",
}

MERMAID_TERMS = {
    "mermaid", "flowchart", "sequencediagram", "classdiagram",
    "statediagram", "sequence", "class", "state", "estado", "estados",
    "inicio", "cargando", "indexado", "escuchando", "procesando",
    "respondiendo", "flujo", "secuencia", "participante", "participantes",
    "actor", "actores", "transicion", "transiciones", "pie", "pastel",
    "distribucion", "composicion", "relacion", "relaciones", "dependencia", "dependencias",
}

DRAWIO_TERMS = {
    "drawio", "draw", "xml", "arquitectura", "modulo", "modulos",
    "componente", "componentes", "estructura", "diagrama", "diagramas",
    "flujo", "datos", "capa", "capas", "frontend", "backend",
}

MARKDOWN_TERMS = {
    "markdown", "readme", "md", "instalacion", "uso", "estructura",
    "licencia", "soporte", "caracteristicas", "tecnica", "tecnico",
    "requisitos", "pasos",
}

EXCEL_TERMS = {
    "excel", "xlsx", "xls", "diccionario", "tabla", "tablas", "campo",
    "campos", "columna", "columnas", "fila", "filas", "hoja", "hojas",
    "tipo", "varchar", "int", "datetime", "descripcion", "configuracion",
    "empleados", "ventas", "inventario",
}

STRUCTURED_TERMS = {
    "csv", "json", "dataset", "datos", "registro", "registros",
    "llave", "clave", "valor", "valores",
}

INFRA_TERMS = {
    "docker", "dockerfile", "compose", "dockercompose", "kubernetes",
    "k8s", "deployment", "service", "pod", "pods", "container",
    "contenedor", "contenedores", "imagen", "imagenes", "puerto",
    "puertos", "volumen", "volumenes", "manifiesto", "manifiestos",
    "yaml", "yml", "infra", "infraestructura",
}

PDF_TERMS = {
    "pdf", "documento", "documentacion", "manual", "guia", "concepto",
    "conceptos", "alimentacion", "juegos", "infantiles", "tradicionales", "documento","documentos",
      "informe", "informes", "articulo", "articulos",
}


def _normalize(text):
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(char for char in text if unicodedata.category(char) != "Mn")
    return text


def _tokens(text):
    words = re.findall(r"[a-z0-9_]{3,}", _normalize(text))
    return {word for word in words if word not in STOPWORDS}


def _expanded_tokens(tokens):
    """Expande los tokens con sinónimos."""
    expanded = set(tokens)
    for token in tokens:
        if token in SYNONYMS:
            expanded.update(SYNONYMS[token])
    return expanded


def _fuzzy_match(query_token, doc_token, threshold=0.7):
    """Búsqueda fuzzy para encontrar coincidencias aproximadas."""
    if query_token == doc_token:
        return 1.0
    
    ratio = SequenceMatcher(None, query_token, doc_token).ratio()
    return ratio if ratio >= threshold else 0


def _meaningful_query_tokens(question):
    question_tokens = _tokens(question)
    routing_terms = (
        CODE_TERMS
        | MERMAID_TERMS
        | DRAWIO_TERMS
        | MARKDOWN_TERMS
        | EXCEL_TERMS
        | STRUCTURED_TERMS
        | INFRA_TERMS
        | PDF_TERMS
    )
    specific_tokens = question_tokens.difference(routing_terms)
    return specific_tokens or question_tokens


def _doc_identity(doc):
    source = doc.metadata.get("source", "")
    filename = doc.metadata.get("filename", "")
    return source, filename, doc.page_content[:120]


def _keyword_rank(vectorstore, question, limit=10):
    """Ranking mejorado con fuzzy matching y búsqueda expandida."""
    question_tokens = _meaningful_query_tokens(question)
    expanded_tokens = _expanded_tokens(question_tokens)
    
    if not question_tokens:
        return []

    try:
        raw = vectorstore.get(include=["documents", "metadatas"])
    except Exception:
        return []

    ranked = []
    for content, metadata in zip(raw.get("documents", []), raw.get("metadatas", [])):
        metadata = metadata or {}
        searchable = " ".join([
            content or "",
            str(metadata.get("source", "")),
            str(metadata.get("filename", "")),
            str(metadata.get("repo", "")),
        ])
        
        doc_tokens = _tokens(searchable)
        
        # Scoring: coincidencias exactas + fuzzy matching
        score = 0
        
        # Puntuación por coincidencias exactas
        exact_overlap = question_tokens.intersection(doc_tokens)
        score += len(exact_overlap) * 3
        
        # Puntuación por tokens expandidos (sinónimos)
        synonym_overlap = expanded_tokens.intersection(doc_tokens)
        score += len(synonym_overlap - exact_overlap) * 2
        
        # Fuzzy matching para palabras similares
        for q_token in question_tokens:
            for d_token in doc_tokens:
                fuzzy_score = _fuzzy_match(q_token, d_token)
                score += fuzzy_score
        
        # Bonus por tipo de documento
        if metadata.get("type") == "code":
            score *= 1.5
        
        if score > 0:
            doc = Document(page_content=content, metadata=metadata)
            ranked.append((score, doc))

    ranked.sort(key=lambda item: item[0], reverse=True)
    return [doc for _, doc in ranked[:limit]]


def _docs_by_type(vectorstore, source_type):
    try:
        raw = vectorstore.get(include=["documents", "metadatas"])
    except Exception:
        return []

    docs = []
    for content, metadata in zip(raw.get("documents", []), raw.get("metadatas", [])):
        metadata = metadata or {}
        if metadata.get("type") == source_type:
            docs.append(Document(page_content=content, metadata=metadata))
    return docs


def _rank_docs_by_keywords(docs, question, limit=10):
    """Ranking mejorado de documentos por palabras clave."""
    query_tokens = _meaningful_query_tokens(question)
    expanded_tokens = _expanded_tokens(query_tokens)
    
    if not query_tokens:
        return docs[:limit]

    ranked = []
    for doc in docs:
        metadata = doc.metadata or {}
        searchable = " ".join([
            doc.page_content,
            str(metadata.get("source", "")),
            str(metadata.get("filename", "")),
            str(metadata.get("repo", "")),
            str(metadata.get("sheet_name", "")),
            str(metadata.get("diagram_type", "")),
            str(metadata.get("diagram_name", "")),
            str(metadata.get("format", "")),
        ])
        
        doc_tokens = _tokens(searchable)
        
        # Scoring
        score = 0
        
        # Coincidencias exactas
        exact_overlap = query_tokens.intersection(doc_tokens)
        score += len(exact_overlap) * 3
        
        # Sinónimos
        synonym_overlap = expanded_tokens.intersection(doc_tokens)
        score += len(synonym_overlap - exact_overlap) * 1.5
        
        # Fuzzy matching
        for q_token in query_tokens:
            for d_token in doc_tokens:
                fuzzy_score = _fuzzy_match(q_token, d_token, threshold=0.75)
                score += fuzzy_score * 0.5
        
        if score > 0:
            ranked.append((score, doc))

    if not ranked:
        return docs[:limit]

    ranked.sort(key=lambda item: item[0], reverse=True)
    return [doc for _, doc in ranked[:limit]]


def _source_type_from_question(question_tokens):
    if question_tokens.intersection({"drawio", "draw", "xml"}):
        return "drawio"
    if "mermaid" in question_tokens:
        return "mermaid"
    if question_tokens.intersection(MERMAID_TERMS):
        return "mermaid"
    if question_tokens.intersection(INFRA_TERMS):
        return "infra"
    if question_tokens.intersection(STRUCTURED_TERMS):
        return "structured"
    if question_tokens.intersection(DRAWIO_TERMS):
        return "drawio"
    if question_tokens.intersection(EXCEL_TERMS):
        return "excel"
    if question_tokens.intersection(MARKDOWN_TERMS):
        return "markdown"
    if question_tokens.intersection(PDF_TERMS):
        return "pdf"
    if question_tokens.intersection(CODE_TERMS):
        return "code"
    return None


def _format_source_details(metadata):
    details = []

    if metadata.get("type") == "code":
        start_line = metadata.get("start_line")
        end_line = metadata.get("end_line")
        if start_line and end_line:
            details.append(f"lineas {start_line}-{end_line}")

    if metadata.get("type") == "excel":
        sheet_name = metadata.get("sheet_name")
        excel_row = metadata.get("excel_row")
        if sheet_name:
            details.append(f"hoja {sheet_name}")
        if excel_row:
            details.append(f"fila {excel_row}")

    if metadata.get("type") == "mermaid":
        diagram_type = metadata.get("diagram_type")
        if diagram_type:
            details.append(f"tipo {diagram_type}")

    if metadata.get("type") == "drawio":
        diagram_name = metadata.get("diagram_name")
        if diagram_name:
            details.append(f"diagrama {diagram_name}")

    if metadata.get("type") == "markdown":
        chunk = metadata.get("chunk")
        if chunk:
            details.append(f"fragmento {chunk}")

    if metadata.get("type") == "structured":
        data_format = metadata.get("format")
        data_row = metadata.get("data_row")
        if data_format:
            details.append(f"formato {data_format}")
        if data_row:
            details.append(f"fila {data_row}")

    if metadata.get("type") == "infra":
        start_line = metadata.get("start_line")
        end_line = metadata.get("end_line")
        if start_line and end_line:
            details.append(f"lineas {start_line}-{end_line}")

    return ", ".join(details)


def _format_chat_history(chat_history, max_turns=6):
    if not chat_history:
        return "Sin historial previo."

    recent_messages = chat_history[-max_turns:]
    lines = []
    for message in recent_messages:
        role = message.get("role", "user")
        content = str(message.get("content", "")).strip()
        if not content:
            continue
        label = "Usuario" if role == "user" else "Asistente"
        lines.append(f"{label}: {content}")

    return "\n".join(lines) if lines else "Sin historial previo."


def _retrieve_docs(vectorstore, question, limit=10):
    """Recuperación mejorada con múltiples estrategias."""
    question_tokens = _tokens(question)
    meaningful_tokens = _meaningful_query_tokens(question)
    requested_type = _source_type_from_question(question_tokens)
    candidates = []

    # Estrategia 1: Si hay un tipo específico detectado, buscar primero en ese tipo
    if requested_type == "mermaid":
        mermaid_docs = _docs_by_type(vectorstore, "mermaid")
        if "estado" in question_tokens or "estados" in question_tokens:
            state_docs = [
                doc for doc in mermaid_docs
                if doc.metadata.get("diagram_type") == "State Diagram"
            ]
            if state_docs:
                candidates.extend(state_docs)
        candidates.extend(_rank_docs_by_keywords(mermaid_docs, question, limit=limit*2))

    elif requested_type in {"drawio", "excel", "pdf", "code", "markdown", "structured", "infra"}:
        typed_docs = _docs_by_type(vectorstore, requested_type)
        candidates.extend(_rank_docs_by_keywords(typed_docs, question, limit=limit*2))

    # Estrategia 2: Búsqueda vectorial (siempre, como fallback)
    try:
        # Aumentar k para obtener más candidatos iniciales
        vector_docs = vectorstore.similarity_search(question, k=limit*3)
        candidates.extend(vector_docs)
    except Exception as e:
        print(f"[DEBUG] Error en búsqueda vectorial: {e}")
        pass

    # Estrategia 3: Búsqueda por palabras clave con ranking mejorado
    keyword_docs = _keyword_rank(vectorstore, question, limit=limit*3)
    candidates.extend(keyword_docs)

    # Estrategia 4: Si aún no hay suficientes documentos, buscar más ampliamente
    if len(candidates) < limit:
        try:
            additional_docs = vectorstore.similarity_search(question, k=limit*5)
            candidates.extend(additional_docs)
        except Exception:
            pass

    # Deduplicación y reranking final
    unique_docs = []
    seen = set()
    
    for doc in candidates:
        identity = _doc_identity(doc)
        if identity in seen:
            continue
        seen.add(identity)

        doc_tokens = _tokens(
            " ".join([
                doc.page_content,
                str(doc.metadata.get("source", "")),
                str(doc.metadata.get("filename", "")),
                str(doc.metadata.get("repo", "")),
            ])
        )
        
        # Si hay coincidencia de palabras clave, incluir el documento
        has_keyword_match = bool(meaningful_tokens.intersection(doc_tokens))
        
        # Incluir si: hay coincidencia O si no tenemos suficientes documentos todavía
        if has_keyword_match or len(unique_docs) < limit * 0.5:
            unique_docs.append(doc)
        elif len(unique_docs) < limit:
            # Incluir sin coincidencia exacta si aún necesitamos más documentos
            unique_docs.append(doc)

    # Reranking final de todos los documentos
    final_ranked = _rank_docs_by_keywords(unique_docs, question, limit=limit)
    
    return final_ranked[:limit]


def ask_question(vectorstore, question, chat_history=None):
    """Genera respuesta a una pregunta usando documentos indexados."""
    llm = OllamaLLM(model=LLM_MODEL)
    docs = _retrieve_docs(vectorstore, question, limit=10)  # Aumentado de 6 a 10

    # Si no hay documentos relevantes, hacer búsqueda más amplia
    if not docs:
        try:
            print(f"[DEBUG] No docs found with current strategy, trying fallback...")
            vector_docs = vectorstore.similarity_search(question, k=15)
            if vector_docs:
                docs = vector_docs[:10]
        except Exception as e:
            print(f"[DEBUG] Fallback search failed: {e}")

    if not docs:
        return (
            "Lo siento, no encontré información específica sobre eso en la base de conocimientos. "
            "Podría ser que:\n"
            "• La información no esté indexada aún\n"
            "• Necesites hacer la pregunta de otra forma\n"
            "• Requieras reconstruir el índice con nuevos datos\n\n"
            "Intenta preguntarme sobre arquitectura, código, diagramas, tareas, usuarios, productos o infraestructura.",
            [],
        )

    context_parts = []
    for idx, doc in enumerate(docs, 1):
        source = doc.metadata.get("source", "Fuente desconocida")
        details = _format_source_details(doc.metadata)
        details_line = f"\nDetalle: {details}" if details else ""
        context_parts.append(f"[{idx}] Fuente: {source}{details_line}\n{doc.page_content}")

    context = "\n\n".join(context_parts)
    history_context = _format_chat_history(chat_history)

    prompt = f"""Eres un asistente experto en preguntas y respuestas sobre proyectos de software.

CONTEXTO DISPONIBLE:
{context}

INSTRUCCIONES CRÍTICAS:
1. SIEMPRE responde ÚNICAMENTE con información del contexto proporcionado.
2. Si la pregunta contiene referencias pronominales (su, ese, eso, anterior), consulta el historial para identificarlas.
3. SIEMPRE cita las fuentes usando [1], [2], etc. después de cada dato.
4. Si el contexto NO contiene la respuesta, di: "No encontré esa información en los documentos disponibles, pero [ofrece algo similar si existe]".
5. Sé específico y menciona líneas de código, números de fila, nombres de hojas Excel, etc.
6. Si hay múltiples fuentes similares, combínalas coherentemente.
7. Responde en español.

HISTORIAL RECIENTE (para entender referencias):
{history_context}

PREGUNTA DEL USUARIO:
{question}

Recuerda: Cita SIEMPRE tus fuentes. Si la pregunta es vaga, intenta inferir del historial qué se preguntó antes."""

    response = llm.invoke(prompt)
    
    # Validación: si la respuesta dice "no sé" sin citar fuentes, es porque no hay buenos documentos
    if "no encontré" in response.lower() and "no sé" in response.lower() and len(docs) < 3:
        print(f"[DEBUG] Low confidence response, maybe try different search strategy")
    
    return response, docs
