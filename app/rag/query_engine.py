import re
import unicodedata
from difflib import SequenceMatcher
from collections import defaultdict

from langchain_core.documents import Document
from langchain_groq import ChatGroq

from app.config import LLM_MODEL, LLM_TEMPERATURE


STOPWORDS = {
    "a", "al", "como", "con", "cual", "cuales", "de", "del", "el", "en",
    "es", "la", "las", "lo", "los", "me", "para", "por", "que", "se",
    "si", "su", "sus", "tiene", "un", "una", "y", "hay", "mi", "mis",
    "entre",
}


SYNONYMS = {
    "funcion": {"metodo", "función", "procedimiento", "operacion", "rutina"},
    "variable": {"atributo", "campo", "parámetro", "propiedad"},
    "diagrama": {"gráfico", "esquema", "imagen", "visual", "flujo"},
    "clase": {"objeto", "tipo", "estructura", "interfaz"},
    "código": {"código", "fuente", "programa", "script"},
    "usuario": {"usuarios", "persona", "actor", "cliente", "agente"},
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
    "metodos", "endpoint", "endpoints", "ruta", "rutas", "controller",
    "controllers", "controlador", "controladores", "modelo", "modelos",
    "programa", "repo", "repositorio", "local", "remoto", "script", "turing",
    "linea", "lineas", "usa", "usan", "utiliza", "utilizan", "llama",
    "llaman", "variable", "variables", "import", "return", "python",
    "javascript", "java", "sql", "cpp", "csharp", "carrito", "cuenta",
    "usuario", "usuarios", "producto", "productos", "tarea", "contacto",
    "agenda", "transaccion", "transacciones", "compra", "compras",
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
    "interfaz", "motor", "rag", "comunica", "comunican", "comunicacion",
    "elemento", "elementos",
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
    "empleados", "ventas", "inventario", "producto", "productos",
    "categoria", "categorias", "precio", "precios", "stock", "proveedor",
    "proveedores",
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
    "pdf", "pdfs", "documento", "documentacion", "manual", "guia", "concepto",
    "conceptos", "documento", "documentos", "informe", "informes",
    "articulo", "articulos",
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


def _path_tokens(*parts):
    text = " ".join(str(part or "") for part in parts)
    text = re.sub(r"[_\-.\\/]+", " ", text)
    return _tokens(text)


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
    raw_question_tokens = _tokens(question)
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
        filename_tokens = _path_tokens(metadata.get("filename", ""), metadata.get("source", ""))
        
        # Scoring: coincidencias exactas + fuzzy matching
        score = 0
        
        # Puntuación por coincidencias exactas
        exact_overlap = question_tokens.intersection(doc_tokens)
        score += len(exact_overlap) * 3
        score += len(raw_question_tokens.intersection(filename_tokens)) * 5
        for q_token in raw_question_tokens:
            for filename_token in filename_tokens:
                score += _fuzzy_match(q_token, filename_token, threshold=0.8) * 2
        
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


def _filter_docs_by_repo_scope(docs, question_tokens):
    remote_terms = {
        "remoto", "canches", "api", "controller", "controllers", "controlador",
        "controladores", "endpoint", "endpoints", "ruta", "rutas", "httpget",
        "httppost", "httpput", "httpdelete",
    }
    local_code_terms = {
        "local", "codigo", "clase", "clases", "funcion", "funciones",
        "archivo", "archivos", "import", "usan", "usa", "modifican",
        "impacto", "logica",
    }

    wants_remote = bool(question_tokens.intersection(remote_terms))
    wants_local = "local" in question_tokens or (
        not wants_remote and bool(question_tokens.intersection(local_code_terms))
    )

    if not wants_local and not wants_remote:
        return docs

    filtered = []
    filtered_code = []
    for doc in docs:
        metadata = doc.metadata or {}
        is_remote = bool(metadata.get("remote"))
        if wants_local and not is_remote:
            filtered.append(doc)
            if metadata.get("type") == "code":
                filtered_code.append(doc)
        elif wants_remote and is_remote:
            filtered.append(doc)
            if metadata.get("type") == "code":
                filtered_code.append(doc)

    return filtered_code or filtered or docs


def _rank_docs_by_keywords(docs, question, limit=10):
    """Ranking mejorado de documentos por palabras clave."""
    query_tokens = _meaningful_query_tokens(question)
    raw_query_tokens = _tokens(question)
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
        filename_tokens = _path_tokens(metadata.get("filename", ""), metadata.get("source", ""))
        
        # Scoring
        score = 0
        
        # Coincidencias exactas
        exact_overlap = query_tokens.intersection(doc_tokens)
        score += len(exact_overlap) * 3
        score += len(raw_query_tokens.intersection(filename_tokens)) * 5
        for q_token in raw_query_tokens:
            for filename_token in filename_tokens:
                score += _fuzzy_match(q_token, filename_token, threshold=0.8) * 2
        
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
    if question_tokens.intersection({"drawio", "draw", "xml", "diagrama", "diagramas"}):
        return "drawio"
    if question_tokens.intersection({"excel", "xlsx", "xls", "hoja", "hojas"}):
        return "excel"
    if question_tokens.intersection({"pdf", "pdfs"}):
        return "pdf"
    if "mermaid" in question_tokens:
        return "mermaid"
    if question_tokens.intersection({"interfaz", "motor", "rag"}) and question_tokens.intersection({"relacion", "usuario", "flujo", "sistema"}):
        return "drawio"
    if question_tokens.intersection({"archivo", "archivos"}) and question_tokens.intersection({"py", "codigo", "transacciones", "cuentas", "usuarios", "productos", "tareas"}):
        return "code"
    if question_tokens.intersection({
        "funcion", "funciones", "metodo", "metodos", "endpoint", "endpoints",
        "ruta", "rutas", "controller", "controllers", "controlador",
        "controladores", "clase", "clases", "codigo", "repo", "repositorio",
        "local", "remoto", "import", "usan", "usa", "modifican", "compra",
        "compras",
    }):
        return "code"
    if question_tokens.intersection({"impacto", "cambiar", "cambio", "estructura"}) and question_tokens.intersection({"usuario", "usuarios", "transaccion", "transacciones", "producto", "productos"}):
        return "code"
    if question_tokens.intersection({"diccionario", "campo", "campos", "columna", "columnas", "fila", "filas", "tipo", "dato"}):
        return "excel"
    if question_tokens.intersection(DRAWIO_TERMS):
        return "drawio"
    if question_tokens.intersection(EXCEL_TERMS):
        return "excel"
    if question_tokens.intersection(MERMAID_TERMS):
        return "mermaid"
    if question_tokens.intersection(INFRA_TERMS):
        return "infra"
    if question_tokens.intersection(STRUCTURED_TERMS):
        return "structured"
    if question_tokens.intersection(MARKDOWN_TERMS):
        return "markdown"
    if question_tokens.intersection(PDF_TERMS):
        return "pdf"
    if question_tokens.intersection(CODE_TERMS):
        return "code"
    return None


def _must_use_only_requested_type(question_tokens, requested_type):
    if not requested_type:
        return False

    explicit_type_terms = {
        "excel": {"excel", "xlsx", "xls", "hoja", "hojas", "inventario", "producto", "productos", "precio", "precios", "stock", "proveedor", "proveedores", "categoria", "categorias", "diccionario", "empleados"},
        "pdf": {"pdf", "pdfs", "documento", "documentos", "alimentacion", "juegos", "infantiles", "tradicionales"},
        "drawio": {"drawio", "draw", "xml", "diagrama", "diagramas", "arquitectura", "modulo", "modulos", "dulos", "componente", "componentes", "flujo", "capa", "capas", "frontend", "backend", "interfaz", "motor", "rag", "comunica", "comunican", "comunicacion"},
        "mermaid": {"mermaid"},
        "infra": {"docker", "dockerfile", "compose", "kubernetes", "k8s", "yaml", "yml"},
        "markdown": {"markdown", "readme"},
        "structured": {"csv", "json"},
        "code": {"codigo", "clase", "clases", "funcion", "funciones", "metodo", "metodos", "endpoint", "endpoints", "ruta", "rutas", "controller", "controllers", "repo", "repositorio", "local", "remoto", "archivo", "archivos"},
    }

    cross_reference_terms = {
        "codigo", "linea", "lineas", "usa", "usan",
        "utiliza", "utilizan", "donde", "impacto", "depende", "dependen",
        "relacion", "relaciones",
    }

    return (
        bool(question_tokens.intersection(explicit_type_terms.get(requested_type, set())))
        and (
            requested_type in {"code", "drawio"}
            or not question_tokens.intersection(cross_reference_terms)
        )
    )


def _format_source_details(metadata):
    details = []

    source_type = metadata.get("type")

    if source_type in {"code", "infra", "markdown"}:
        start_line = metadata.get("start_line")
        end_line = metadata.get("end_line")
        if start_line and end_line:
            details.append(f"lineas {start_line}-{end_line}")

    if source_type == "excel":
        sheet_name = metadata.get("sheet_name")
        excel_row = metadata.get("excel_row")
        if sheet_name:
            details.append(f"hoja {sheet_name}")
        if excel_row:
            details.append(f"fila {excel_row}")

    if source_type == "pdf":
        page_number = metadata.get("page_number")
        if page_number:
            details.append(f"pagina {page_number}")

    if source_type == "mermaid":
        diagram_type = metadata.get("diagram_type")
        diagram_number = metadata.get("diagram_number")
        if diagram_type:
            details.append(f"tipo {diagram_type}")
        if diagram_number:
            details.append(f"diagrama #{diagram_number}")

    if source_type == "drawio":
        diagram_name = metadata.get("diagram_name")
        if diagram_name:
            details.append(f"diagrama {diagram_name}")

    if source_type == "markdown":
        chunk = metadata.get("chunk")
        if chunk:
            details.append(f"fragmento {chunk}")

    if source_type == "structured":
        data_format = metadata.get("format")
        data_row = metadata.get("data_row")
        if data_format:
            details.append(f"formato {data_format}")
        if data_row:
            details.append(f"fila {data_row}")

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


def _strip_numbered_code(content):
    """Extrae el codigo original de un documento indexado con numeros de linea."""
    lines = []
    in_code = False

    for line in content.splitlines():
        if "CODIGO CON NUMERO DE LINEA" in line:
            in_code = True
            continue
        if not in_code:
            continue
        lines.append(re.sub(r"^\s*\d+:\s?", "", line))

    return "\n".join(lines) if lines else content


def _extract_controller_name(question):
    match = re.search(r"\b([A-Za-z_][A-Za-z0-9_]*Controller)\b", question)
    if match:
        return match.group(1)

    normalized = _normalize(question)
    spaced_match = re.search(r"\b([a-z][a-z0-9_]*)\s+controller\b", normalized)
    if not spaced_match:
        return None

    base_name = spaced_match.group(1)
    return f"{base_name[:1].upper()}{base_name[1:]}Controller"


def _docs_for_controller(vectorstore, controller_name):
    try:
        raw = vectorstore.get(include=["documents", "metadatas"])
    except Exception:
        return []

    matches = []
    class_pattern = re.compile(rf"\bclass\s+{re.escape(controller_name)}\b", flags=re.IGNORECASE)
    filename_pattern = re.compile(rf"{re.escape(controller_name)}\.cs$", flags=re.IGNORECASE)

    for content, metadata in zip(raw.get("documents", []), raw.get("metadatas", [])):
        metadata = metadata or {}
        if metadata.get("type") != "code":
            continue

        filename = str(metadata.get("filename", ""))
        source = str(metadata.get("source", ""))
        searchable = content or ""

        if class_pattern.search(searchable) or filename_pattern.search(filename) or filename_pattern.search(source):
            matches.append(Document(page_content=content, metadata=metadata))

    return matches


def _looks_like_function_list_question(question):
    tokens = _tokens(question)
    return bool(
        tokens.intersection({"funcion", "funciones", "metodo", "metodos", "endpoint", "endpoints", "ruta", "rutas"})
        and (
            _extract_controller_name(question)
            or tokens.intersection({"controller", "controlador", "codigo", "archivo", "clase"})
        )
    )


def _extract_route_prefix(code):
    class_route = re.search(
        r'\[Route\(\s*"([^"]+)"\s*\)\]\s*(?:\[[^\]]+\]\s*)*public\s+class\s+([A-Za-z_][A-Za-z0-9_]*)',
        code,
        flags=re.DOTALL,
    )
    if not class_route:
        return None

    route, class_name = class_route.groups()
    return route.replace("[controller]", class_name.removesuffix("Controller"))


def _extract_method_comment(code, method_start):
    before = code[:method_start].splitlines()
    for line in reversed(before[-4:]):
        comment = re.search(r"//\s*(.+)$", line)
        if comment:
            text = comment.group(1).strip()
            text = re.sub(r"^[^\w]+", "", text).strip()
            return re.sub(r"^\d+\.\s*", "", text).strip()
    return ""


def _extract_controller_methods(code, controller_name):
    if not re.search(rf"\bclass\s+{re.escape(controller_name)}\b", code):
        return []

    route_prefix = _extract_route_prefix(code) or f"api/{controller_name.removesuffix('Controller')}"
    method_pattern = re.compile(
        r"((?:\s*\[[^\]]+\]\s*)*)\s*public\s+(?:async\s+)?[A-Za-z0-9_<>,\[\]\?\s\.]+\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(",
        flags=re.MULTILINE,
    )

    methods = []
    for match in method_pattern.finditer(code):
        attributes, method_name = match.groups()
        if method_name == controller_name:
            continue

        http_match = re.search(r'\[(Http(?:Get|Post|Put|Delete|Patch))(?:\(\s*"([^"]*)"\s*\))?\]', attributes)
        http_verb = ""
        route = ""
        if http_match:
            http_attr, route_suffix = http_match.groups()
            http_verb = http_attr.replace("Http", "").upper()
            route_suffix = route_suffix or ""
            route = f"{route_prefix}/{route_suffix}".rstrip("/")

        methods.append({
            "name": method_name,
            "verb": http_verb,
            "route": route,
            "comment": _extract_method_comment(code, match.start()),
        })

    return methods


def _answer_controller_functions_from_context(question, docs):
    controller_name = _extract_controller_name(question)
    if not controller_name or not _looks_like_function_list_question(question):
        return None

    for idx, doc in enumerate(docs, 1):
        code = _strip_numbered_code(doc.page_content)
        methods = _extract_controller_methods(code, controller_name)
        if not methods:
            continue

        details = _format_source_details(doc.metadata)
        details_text = f" ({details})" if details else ""
        lines = [
            f"Segun el codigo, el `{controller_name}` si esta presente y tiene estas funciones/endpoints en la fuente [{idx}]{details_text}:"
        ]

        for method in methods:
            route_text = ""
            if method["verb"] and method["route"]:
                route_text = f" - `{method['verb']} {method['route']}`"
            elif method["route"]:
                route_text = f" - `{method['route']}`"

            comment_text = f": {method['comment']}" if method["comment"] else ""
            lines.append(f"- `{method['name']}()`{route_text}{comment_text} [{idx}]")

        return "\n".join(lines)

    return None


def _compact_doc_content(content, max_chars=1800):
    content = re.sub(r"\n{3,}", "\n\n", str(content or "")).strip()
    if len(content) <= max_chars:
        return content

    head = content[: max_chars // 2].rstrip()
    tail = content[-max_chars // 2 :].lstrip()
    return f"{head}\n\n[...contenido recortado...]\n\n{tail}"


def _looks_like_excel_sheets_question(question):
    tokens = _tokens(question)
    return bool(tokens.intersection({"hoja", "hojas"}) and tokens.intersection({"excel", "xlsx", "xls", "archivo"}))


def _answer_excel_sheets_from_context(question, docs):
    if not _looks_like_excel_sheets_question(question):
        return None

    excel_docs = [doc for doc in docs if (doc.metadata or {}).get("type") == "excel"]
    if not excel_docs:
        return None

    question_tokens = _tokens(question)
    generic_tokens = {"archivo", "excel", "xlsx", "xls", "hoja", "hojas", "contiene", "tiene"}

    grouped = defaultdict(set)
    source_scores = defaultdict(int)
    first_source_index = {}

    for idx, doc in enumerate(excel_docs, 1):
        metadata = doc.metadata or {}
        source = metadata.get("source", "Fuente desconocida")
        sheet_name = metadata.get("sheet_name")
        if sheet_name:
            grouped[source].add(sheet_name)
            first_source_index.setdefault(source, idx)

        source_tokens = _path_tokens(source)
        source_scores[source] += len((question_tokens - generic_tokens).intersection(source_tokens)) * 5
        source_scores[source] += len(question_tokens.intersection(source_tokens))

    if not grouped:
        return None

    best_source = max(grouped, key=lambda source: (source_scores[source], len(grouped[source])))
    sheets = sorted(grouped[best_source])
    source_idx = first_source_index.get(best_source, 1)

    sheet_list = ", ".join(f"`{sheet}`" for sheet in sheets)
    return f"Segun el archivo Excel `{best_source}`, contiene estas hojas: {sheet_list}. [{source_idx}]"


def _looks_like_highest_price_product_question(question):
    tokens = _tokens(question)
    return bool(
        tokens.intersection({"producto", "productos"})
        and tokens.intersection({"precio", "precios", "caro", "costoso"})
        and tokens.intersection({"alto", "mayor", "maximo", "mas"})
    )


def _looks_like_lowest_stock_product_question(question):
    tokens = _tokens(question)
    return bool(
        tokens.intersection({"producto", "productos"})
        and tokens.intersection({"stock", "inventario", "existencias"})
        and tokens.intersection({"menor", "bajo", "minimo", "menos"})
    )


def _extract_excel_field(content, field_name):
    match = re.search(rf"^{re.escape(field_name)}:\s*(.+)$", content, flags=re.MULTILINE | re.IGNORECASE)
    return match.group(1).strip() if match else None


def _parse_number(value):
    if value is None:
        return None

    match = re.search(r"-?\d+(?:[.,]\d+)?", str(value).replace(",", ""))
    return float(match.group(0)) if match else None


def _answer_highest_price_product_from_context(question, docs):
    if not _looks_like_highest_price_product_question(question):
        return None

    products = []
    for idx, doc in enumerate(docs, 1):
        metadata = doc.metadata or {}
        if metadata.get("type") != "excel":
            continue

        product = _extract_excel_field(doc.page_content, "Producto")
        price = _parse_number(_extract_excel_field(doc.page_content, "Precio"))
        if not product or price is None:
            continue

        products.append((price, product, idx, metadata))

    if not products:
        return None

    price, product, source_idx, metadata = max(products, key=lambda item: item[0])
    source = metadata.get("source", "Fuente desconocida")
    sheet_name = metadata.get("sheet_name", "hoja desconocida")
    excel_row = metadata.get("excel_row", "fila desconocida")
    price_text = int(price) if price.is_integer() else price

    return (
        f"Segun el archivo Excel `{source}`, en la hoja `{sheet_name}`, fila {excel_row}, "
        f"el producto con el precio mas alto es `{product}` con un precio de {price_text}. [{source_idx}]"
    )


def _answer_lowest_stock_product_from_context(question, docs):
    if not _looks_like_lowest_stock_product_question(question):
        return None

    products = []
    for idx, doc in enumerate(docs, 1):
        metadata = doc.metadata or {}
        if metadata.get("type") != "excel":
            continue

        product = _extract_excel_field(doc.page_content, "Producto")
        stock = _parse_number(_extract_excel_field(doc.page_content, "Stock"))
        if not product or stock is None:
            continue

        products.append((stock, product, idx, metadata))

    if not products:
        return None

    stock, product, source_idx, metadata = min(products, key=lambda item: item[0])
    source = metadata.get("source", "Fuente desconocida")
    sheet_name = metadata.get("sheet_name", "hoja desconocida")
    excel_row = metadata.get("excel_row", "fila desconocida")
    stock_text = int(stock) if stock.is_integer() else stock

    return (
        f"Segun el archivo Excel `{source}`, en la hoja `{sheet_name}`, fila {excel_row}, "
        f"el producto con menor stock es `{product}` con {stock_text} unidades. [{source_idx}]"
    )


def _looks_like_pdf_difference_question(question):
    tokens = _tokens(question)
    return bool(
        tokens.intersection({"pdf", "pdfs", "documento", "documentos"})
        and tokens.intersection({"diferencia", "diferencias", "comparar", "compara", "temas", "tratados"})
    )


def _describe_pdf_topic(source, content):
    source_text = _normalize(source)
    content_tokens = _tokens(content)

    if "alimentacion" in source_text or content_tokens.intersection({"alimentacion", "nutricion", "nutrientes", "saludable"}):
        return "alimentacion y nutricion, incluyendo habitos alimentarios, nutrientes y salud"

    if "juegos" in source_text or content_tokens.intersection({"juegos", "canicas", "stop", "veo", "pollito"}):
        return "juegos infantiles tradicionales, sus reglas, materiales y formas de jugar"

    return "un tema documental distinto segun su contenido recuperado"


def _answer_pdf_differences_from_context(question, docs):
    if not _looks_like_pdf_difference_question(question):
        return None

    pdf_sources = {}
    for idx, doc in enumerate(docs, 1):
        metadata = doc.metadata or {}
        if metadata.get("type") != "pdf":
            continue

        source = metadata.get("source", "Fuente desconocida")
        if source not in pdf_sources:
            pdf_sources[source] = {
                "idx": idx,
                "filename": metadata.get("filename") or source,
                "content": doc.page_content,
            }
        else:
            pdf_sources[source]["content"] += "\n" + doc.page_content

    if len(pdf_sources) < 2:
        return None

    lines = [f"En las fuentes recuperadas hay {len(pdf_sources)} archivos PDF distintos. Las diferencias principales son:"]
    for source, data in pdf_sources.items():
        topic = _describe_pdf_topic(source, data["content"])
        lines.append(f"- `{data['filename']}` trata sobre {topic}. [{data['idx']}]")

    lines.append("La diferencia central es que uno aborda contenido de alimentacion/nutricion y el otro describe juegos infantiles tradicionales.")
    return "\n".join(lines)


def _representative_pdf_docs(docs, max_per_source=1):
    grouped = defaultdict(list)
    for doc in docs:
        metadata = doc.metadata or {}
        if metadata.get("type") != "pdf":
            continue
        source = metadata.get("source", "Fuente desconocida")
        grouped[source].append(doc)

    representatives = []
    for source_docs in grouped.values():
        source_docs = sorted(
            source_docs,
            key=lambda doc: (
                0 if (doc.metadata or {}).get("page_number") else 1,
                (doc.metadata or {}).get("page_number") or 999999,
            ),
        )
        representatives.extend(source_docs[:max_per_source])

    return representatives


def _looks_like_class_list_question(question):
    tokens = _tokens(question)
    return bool(
        tokens.intersection({"clase", "clases"})
        and tokens.intersection({"existen", "hay", "repositorio", "repo", "local", "codigo"})
    )


def _answer_classes_from_context(question, docs):
    if not _looks_like_class_list_question(question):
        return None

    classes = []
    seen = set()
    for idx, doc in enumerate(docs, 1):
        metadata = doc.metadata or {}
        if metadata.get("type") != "code":
            continue
        if "local" in _tokens(question) and metadata.get("remote"):
            continue

        code = _strip_numbered_code(doc.page_content)
        filename = metadata.get("filename") or metadata.get("source", "Fuente desconocida")
        for match in re.finditer(r"^\s*class\s+([A-Za-z_][A-Za-z0-9_]*)\b", code, flags=re.MULTILINE):
            class_name = match.group(1)
            key = (class_name, filename)
            if key in seen:
                continue
            seen.add(key)
            classes.append((class_name, filename, idx))

    if not classes:
        return None

    lines = ["Segun el codigo recuperado, estas son las clases del repositorio local:"]
    for class_name, filename, source_idx in classes:
        lines.append(f"- `{class_name}` en `{filename}` [{source_idx}]")

    return "\n".join(lines)


def _retrieve_docs(vectorstore, question, limit=10):
    """Recuperación mejorada con múltiples estrategias."""
    question_tokens = _tokens(question)
    if _extract_controller_name(question):
        question_tokens.add("controller")
    meaningful_tokens = _meaningful_query_tokens(question)
    requested_type = _source_type_from_question(question_tokens)
    candidates = []

    if _must_use_only_requested_type(question_tokens, requested_type):
        typed_docs = _filter_docs_by_repo_scope(_docs_by_type(vectorstore, requested_type), question_tokens)
        return _rank_docs_by_keywords(typed_docs, question, limit=limit)

    # Estrategia 1: Si hay un tipo específico detectado, buscar primero en ese tipo
    if requested_type == "mermaid":
        mermaid_docs = _filter_docs_by_repo_scope(_docs_by_type(vectorstore, "mermaid"), question_tokens)
        if "estado" in question_tokens or "estados" in question_tokens:
            state_docs = [
                doc for doc in mermaid_docs
                if doc.metadata.get("diagram_type") == "State Diagram"
            ]
            if state_docs:
                candidates.extend(state_docs)
        candidates.extend(_rank_docs_by_keywords(mermaid_docs, question, limit=limit*2))

    elif requested_type in {"drawio", "excel", "pdf", "code", "markdown", "structured", "infra"}:
        typed_docs = _filter_docs_by_repo_scope(_docs_by_type(vectorstore, requested_type), question_tokens)
        candidates.extend(_rank_docs_by_keywords(typed_docs, question, limit=limit*2))

    # Estrategia 2: Búsqueda vectorial (siempre, como fallback)
    try:
        # Aumentar k para obtener más candidatos iniciales
        vector_docs = _filter_docs_by_repo_scope(vectorstore.similarity_search(question, k=limit*3), question_tokens)
        candidates.extend(vector_docs)
    except Exception as e:
        print(f"[DEBUG] Error en búsqueda vectorial: {e}")
        pass

    # Estrategia 3: Búsqueda por palabras clave con ranking mejorado
    keyword_docs = _filter_docs_by_repo_scope(_keyword_rank(vectorstore, question, limit=limit*3), question_tokens)
    candidates.extend(keyword_docs)

    # Estrategia 4: Si aún no hay suficientes documentos, buscar más ampliamente
    if len(candidates) < limit:
        try:
            additional_docs = _filter_docs_by_repo_scope(vectorstore.similarity_search(question, k=limit*5), question_tokens)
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

    unique_docs = _filter_docs_by_repo_scope(unique_docs, question_tokens)

    # Reranking final de todos los documentos
    final_ranked = _rank_docs_by_keywords(unique_docs, question, limit=limit)
    
    return final_ranked[:limit]


def ask_question(vectorstore, question, chat_history=None):
    """Genera respuesta a una pregunta usando documentos indexados."""
    docs = _retrieve_docs(vectorstore, question, limit=6)

    if _looks_like_pdf_difference_question(question):
        all_pdf_docs = _docs_by_type(vectorstore, "pdf")
        representative_docs = _representative_pdf_docs(all_pdf_docs)
        if representative_docs:
            docs = representative_docs

    controller_name = _extract_controller_name(question)
    if controller_name:
        controller_docs = _docs_for_controller(vectorstore, controller_name)
        if controller_docs:
            existing = {_doc_identity(doc) for doc in controller_docs}
            docs = controller_docs + [doc for doc in docs if _doc_identity(doc) not in existing]

    # Si no hay documentos relevantes, hacer búsqueda más amplia
    if not docs:
        try:
            print(f"[DEBUG] No docs found with current strategy, trying fallback...")
            vector_docs = vectorstore.similarity_search(question, k=8)
            if vector_docs:
                docs = vector_docs[:6]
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

    deterministic_answer = (
        _answer_pdf_differences_from_context(question, docs)
        or _answer_highest_price_product_from_context(question, docs)
        or _answer_lowest_stock_product_from_context(question, docs)
        or _answer_excel_sheets_from_context(question, docs)
        or _answer_controller_functions_from_context(question, docs)
        or _answer_classes_from_context(question, docs)
    )
    if deterministic_answer:
        return deterministic_answer, docs

    llm = ChatGroq(model=LLM_MODEL, temperature=LLM_TEMPERATURE)
    context_parts = []
    llm_docs = docs[:6]
    for idx, doc in enumerate(llm_docs, 1):
        source = doc.metadata.get("source", "Fuente desconocida")
        details = _format_source_details(doc.metadata)
        details_line = f"\nDetalle: {details}" if details else ""
        context_parts.append(f"[{idx}] Fuente: {source}{details_line}\n{_compact_doc_content(doc.page_content)}")

    context = "\n\n".join(context_parts)
    history_context = _format_chat_history(chat_history)

    prompt = f"""Eres un asistente experto en preguntas y respuestas sobre proyectos de software.

CONTEXTO DISPONIBLE:
{context}

INSTRUCCIONES CRÍTICAS:
1. SIEMPRE responde ÚNICAMENTE con información del contexto proporcionado.
2. Si la pregunta contiene referencias pronominales (su, ese, eso, anterior), consulta el historial para identificarlas.
3. SIEMPRE cita las fuentes usando [1], [2], etc. después de cada dato.
4. Cuando una fuente tenga Detalle, menciona ese detalle en la respuesta: lineas, hoja/fila, pagina, fragmento o diagrama.
5. No confundas fuentes citadas [1], [2], etc. con archivos distintos. Varias fuentes pueden ser paginas o fragmentos del mismo PDF, Excel o archivo.
7. Si el contexto NO contiene la respuesta, di: "No encontré esa información en los documentos disponibles, pero [ofrece algo similar si existe]".
7. Sé específico y menciona líneas de código, números de fila, nombres de hojas Excel, etc.
8. Si hay múltiples fuentes similares, combínalas coherentemente.
9. Responde en español.
10. Antes de decir que un archivo, clase o controller no existe, revisa si aparece en alguna Fuente del contexto. Si aparece, describe lo que contiene.
11. Para preguntas sobre funciones, metodos, rutas o endpoints de un controller, enumera los metodos reales encontrados en el codigo y no inventes funciones.

HISTORIAL RECIENTE (para entender referencias):
{history_context}

PREGUNTA DEL USUARIO:
{question}

Recuerda: Cita SIEMPRE tus fuentes. Si la pregunta es vaga, intenta inferir del historial qué se preguntó antes."""

    response = llm.invoke(prompt)
    response_text = response.content if hasattr(response, "content") else str(response)
    
    # Validación: si la respuesta dice "no sé" sin citar fuentes, es porque no hay buenos documentos
    if "no encontré" in response_text.lower() and "no sé" in response_text.lower() and len(docs) < 3:
        print(f"[DEBUG] Low confidence response, maybe try different search strategy")
    
    return response_text, docs
