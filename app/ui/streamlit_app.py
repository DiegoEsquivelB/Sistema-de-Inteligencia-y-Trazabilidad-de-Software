import streamlit as st
import sys
import os
from io import BytesIO

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from app.rag.build_index import build_index
from app.rag.query_engine import ask_question

try:
    import speech_recognition as sr
except ImportError:
    sr = None

try:
    from gtts import gTTS
except ImportError:
    gTTS = None

# Configuración de la página
st.set_page_config(
    page_title="Sistema de Inteligencia y Trazabilidad",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="collapsed"
)


st.markdown("""
<style>
    * {
        margin: 0;
        padding: 0;
    }
    
    html, body, [data-testid="stAppViewContainer"] {
        background: #e8e8e8;
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', sans-serif;
        color: #000000;
    }
    
    [data-testid="stMainBlockContainer"] {
        background: transparent;
        padding: 0 !important;
    }
    
    .header-chat {
        position: sticky;
        top: 0;
        z-index: 100;
        background: #ffffff;
        border-bottom: 1px solid #d1d5db;
        padding: 60px 12px 16px 12px;
        text-align: center;
        box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
    }
    
    .header-chat h1 {
        font-size: 1.5em;
        font-weight: 700;
        margin: 0;
        color: #0d0d0d;
        letter-spacing: 0.5px;
    }
    
    .header-chat p {
        font-size: 0.85em;
        color: #565869;
        margin-top: 6px;
        font-weight: 400;
    }
    
    .chat-wrapper {
        display: flex;
        flex-direction: column;
        max-width: 800px;
        margin: 0 auto;
        height: 100vh;
        width: 100%;
    }
    
    .messages-container {
        flex: 1;
        overflow-y: auto;
        padding: 16px 8px;
        display: flex;
        flex-direction: column;
        gap: 12px;
    }
    
    .message-row {
        display: flex;
        margin-bottom: 8px;
        animation: fadeIn 0.3s ease-out;
    }
    
    @keyframes fadeIn {
        from {
            opacity: 0;
            transform: translateY(8px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .message-user {
        justify-content: flex-end;
    }
    
    .message-bot {
        justify-content: flex-start;
    }
    
    .message-content {
        padding: 12px 16px;
        border-radius: 12px;
        max-width: 85%;
        word-wrap: break-word;
        line-height: 1.5;
    }
    
    .user-bubble {
        background-color: #0d8e6d;
        color: #000000;
        border-radius: 18px;
        padding: 12px 16px;
        font-weight: 500;
    }
    
    .bot-bubble {
        background-color: #ffffff;
        color: #0d0d0d;
        border: 1px solid #d1d5db;
        border-radius: 12px;
        padding: 12px 16px;
        line-height: 1.6;
        white-space: pre-wrap;
        word-wrap: break-word;
        overflow-wrap: break-word;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
    }
    
    .bot-bubble p {
        margin: 8px 0;
    }
    
    .bot-bubble br {
        display: block;
        content: "";
        margin: 8px 0;
    }
    
    .bot-bubble ul, .bot-bubble ol {
        margin: 12px 0 12px 20px;
    }
    
    .bot-bubble li {
        margin: 6px 0;
    }
    
    .sources-container {
        background-color: #f5f5f5;
        border: 1px solid #d1d5db;
        border-radius: 8px;
        padding: 12px 14px;
        margin-top: 10px;
        max-width: 100%;
        font-size: 0.9em;
    }
    
    .source-item {
        padding: 10px 0;
        font-size: 0.85em;
        border-bottom: 1px solid #e5e5e5;
    }
    
    .source-item:last-child {
        border-bottom: none;
        padding-bottom: 0;
        margin-bottom: 0;
    }
    
    .source-number {
        display: inline-block;
        background-color: #0d8e6d;
        color: white;
        border-radius: 50%;
        width: 20px;
        height: 20px;
        text-align: center;
        line-height: 20px;
        font-size: 0.75em;
        font-weight: bold;
        margin-right: 8px;
    }
    
    .source-text {
        color: #565869;
        font-size: 0.8em;
        margin-top: 6px;
        line-height: 1.4;
        word-wrap: break-word;
        white-space: normal;
    }
    
    .input-container {
        position: sticky;
        bottom: 0;
        background: linear-gradient(180deg, transparent 0%, #ffffff 30%, #ffffff 100%);
        padding: 16px 8px 12px 8px;
        border-top: 1px solid #d1d5db;
        max-width: 800px;
        margin: 0 auto;
        width: 100%;
    }
    
    .input-wrapper {
        display: flex;
        gap: 8px;
        align-items: flex-end;
    }
    
    .stTextInput > div > div > input {
        border-radius: 24px;
        border: 1px solid #d1d5db;
        padding: 12px 16px;
        font-size: 0.95em;
        background-color: #ffffff;
        color: #000000;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #0d8e6d;
        box-shadow: 0 0 0 2px rgba(13, 142, 109, 0.1);
    }
    
    .stButton > button {
        background-color: #0d8e6d;
        color: white;
        border: none;
        border-radius: 12px;
        width: 100%;
        min-height: 42px;
        padding: 8px 12px !important;
        font-size: 0.9em;
        font-weight: 600;
        transition: all 0.2s;
    }
    
    .stButton > button:hover {
        background-color: #0a6b54;
    }

    [data-testid="stPopoverBody"] .stButton > button {
        border-radius: 8px;
        width: 100%;
        height: auto;
        min-height: 38px;
        padding: 8px 12px !important;
        font-size: 0.9em;
    }

    [data-testid="stPopoverBody"] {
        min-width: 280px;
    }

    [data-testid="stPopoverBody"] label,
    [data-testid="stPopoverBody"] p {
        color: #0d0d0d !important;
    }

    .voice-hint {
        color: #565869;
        font-size: 0.78em;
        line-height: 1.35;
        margin-bottom: 8px;
    }
    
    .loading-tex00000
        color: #8e8ea0;
        font-size: 0.9em;
        font-style: italic;
    }
    
    .error-message {
        background-color: #fecaca;
        color: #991b1b;
        padding: 12px 16px;
        border-radius: 12px;
        border-left: 3px solid #dc2626;
    }
    
    /* Ocultar elementos de Streamlit innecesarios */
    .stDeployButton {
        display: none;
    }
    
    #MainMenu {
        display: none;
    }
    
    header {
        display: none;
    }
    
    footer {
        display: none;
    }
    
    /* Cambiar color de todo el texto de Streamlit a negro */
    .stMarkdown, .stText, .stCaption {
        color: #000000 !important;
    }
    
    /* Spinner y loading */
    .stSpinner {
        color: #000000 !important;
    }
    
    /* Tooltips y ayudas */
    .tooltip {
        color: #000000 !important;
    }
    
    /* Selectores y dropdowns */
    select, option {
        color: #000000 !important;
        background-color: #ffffff !important;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="header-chat">
    <h1>PROYECTO IA</h1>
    <p>Sistema de Inteligencia y Trazabilidad de Software</p>
</div>
""", unsafe_allow_html=True)

# Inicializar session state
if "vectorstore" not in st.session_state:
    with st.spinner("Cargando sistema..."):
        st.session_state.vectorstore = build_index()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


def transcribe_audio(audio_file):
    if sr is None:
        raise RuntimeError("SpeechRecognition no esta instalado.")

    recognizer = sr.Recognizer()
    audio_file.seek(0)
    with sr.AudioFile(audio_file) as source:
        audio = recognizer.record(source)

    return recognizer.recognize_google(audio, language="es-GT")


@st.cache_data(show_spinner=False)
def synthesize_speech(text):
    if gTTS is None:
        return None

    clean_text = str(text).replace("[", "").replace("]", "")
    clean_text = clean_text[:1200]
    audio_buffer = BytesIO()
    gTTS(text=clean_text, lang="es").write_to_fp(audio_buffer)
    audio_buffer.seek(0)
    return audio_buffer.read()


def format_source_name(metadata):
    source_name = metadata.get("source", "Fuente desconocida")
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
        start_line = metadata.get("start_line")
        end_line = metadata.get("end_line")
        if diagram_type:
            details.append(f"tipo {diagram_type}")
        if diagram_number:
            details.append(f"diagrama #{diagram_number}")
        if start_line and end_line:
            details.append(f"lineas {start_line}-{end_line}")

    if source_type == "drawio":
        diagram_name = metadata.get("diagram_name")
        if diagram_name:
            details.append(f"diagrama {diagram_name}")

    if source_type == "structured":
        data_format = metadata.get("format")
        data_row = metadata.get("data_row")
        if data_format:
            details.append(f"formato {data_format}")
        if data_row:
            details.append(f"fila {data_row}")

    if details:
        return f"{source_name} ({', '.join(details)})"

    return source_name


# Contenedor de mensajes
st.markdown('<div class="messages-container">', unsafe_allow_html=True)

# Mostrar historial de chat
for message in st.session_state.chat_history:
    if message["role"] == "user":
        st.markdown(f'''
            <div class="message-row message-user">
                <div class="user-bubble">{message["content"]}</div>
            </div>
        ''', unsafe_allow_html=True)
    else:
        # Mostrar respuesta del bot con formato mejorado
        # Procesar saltos de línea como párrafos
        answer_text = message["content"]
        # Convertir saltos de línea múltiples en párrafos
        paragraphs = answer_text.split('\n\n')
        formatted_answer = ""
        for para in paragraphs:
            if para.strip():
                # Reemplazar saltos de línea simples con espacios
                para_clean = para.replace('\n', ' ').strip()
                formatted_answer += f"<p style='margin: 10px 0; line-height: 1.6;'>{para_clean}</p>"
        
        st.markdown(f'''
            <div class="message-row message-bot">
                <div class="bot-bubble">{formatted_answer}</div>
            </div>
        ''', unsafe_allow_html=True)

        if st.session_state.get("enable_tts") and gTTS is not None:
            try:
                audio_bytes = synthesize_speech(answer_text)
                if audio_bytes:
                    st.audio(audio_bytes, format="audio/mp3")
            except Exception as e:
                st.caption(f"No se pudo generar audio: {e}")
        
        # Si hay fuentes, mostrarlas
        if "sources" in message:
            sources_html = '''
            <div class="message-row message-bot" style="margin-top: 14px;">
                <div class="sources-container">
                    <strong style="color: #0d0d0d; font-size: 0.9em; display: block; margin-bottom: 10px;">📚 Fuentes Consultadas:</strong>
            '''
            for idx, source_info in enumerate(message["sources"], 1):
                sources_html += f'''
                    <div class="source-item">
                        <div style="margin-bottom: 6px;">
                            <span class="source-number">{idx}</span>
                            <strong style="color: #0d0d0d; font-size: 0.9em;">{source_info["name"]}</strong>
                        </div>
                        <div class="source-text">{source_info["preview"]}</div>
                    </div>
                '''
            sources_html += '</div></div>'
            st.markdown(sources_html, unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# Input area
st.markdown('<div class="input-container">', unsafe_allow_html=True)

if st.session_state.get("clear_question_input"):
    st.session_state["question_input"] = ""
    st.session_state["clear_question_input"] = False

col1, col2, col3 = st.columns([16, 2, 2], vertical_alignment="bottom")

with col1:
    question = st.text_input(
        "Escribe tu pregunta...",
        placeholder="Que deseas saber?",
        label_visibility="collapsed",
        key="question_input",
    )

with col2:
    if sr is None:
        st.button("🗣️", disabled=True, use_container_width=True, help="Instala SpeechRecognition para usar voz a texto.")
    else:
        with st.popover("🗣️", use_container_width=True):
            st.markdown('<div class="voice-hint">Graba una pregunta o sube un audio. Luego se transcribe y se envia al chat.</div>', unsafe_allow_html=True)
            if hasattr(st, "audio_input"):
                voice_audio = st.audio_input("Grabar pregunta", label_visibility="collapsed")
            else:
                voice_audio = st.file_uploader("Subir audio", type=["wav", "aiff", "aif", "flac"], label_visibility="collapsed")

            if st.button("Transcribir y enviar", use_container_width=True):
                if voice_audio is None:
                    st.warning("Graba o sube un audio primero.")
                else:
                    try:
                        transcribed_question = transcribe_audio(voice_audio).strip()
                        if transcribed_question:
                            st.session_state.chat_history.append({
                                "role": "user",
                                "content": transcribed_question,
                            })
                            st.rerun()
                        else:
                            st.warning("No se detecto texto en el audio.")
                    except Exception as e:
                        st.error(f"No se pudo transcribir el audio: {e}")

with col3:
    send_button = st.button("➤", use_container_width=True)

tts_col, help_col = st.columns([4, 12])
with tts_col:
    st.session_state.enable_tts = st.toggle(
        "Leer respuesta",
        value=st.session_state.get("enable_tts", False),
    )
with help_col:
    if st.session_state.enable_tts and gTTS is None:
        st.caption("Instala gTTS para escuchar respuestas.")

if False:
    col1, col2 = st.columns([20, 1])
    
    with col1:
        question = st.text_input(
            "Escribe tu pregunta...",
            placeholder="¿Qué deseas saber?",
            label_visibility="collapsed"
        )
    
    with col2:
        send_button = st.form_submit_button("➤", use_container_width=True)

st.markdown('</div>', unsafe_allow_html=True)

# Procesar pregunta
if send_button and question:
    # Agregar pregunta al historial
    st.session_state.chat_history.append({
        "role": "user",
        "content": question
    })
    st.session_state["clear_question_input"] = True
    
    # Mostrar pregunta inmediatamente
    st.rerun()

# Procesar respuesta si hay pregunta sin respuesta
if st.session_state.chat_history and st.session_state.chat_history[-1]["role"] == "user":
    with st.spinner(""):
        try:
            question_text = st.session_state.chat_history[-1]["content"]
            previous_history = st.session_state.chat_history[:-1]
            answer, docs = ask_question(
                st.session_state.vectorstore,
                question_text,
                chat_history=previous_history
            )
            
            # Extraer fuentes sin duplicados
            sources = []
            seen_sources = set()  # Para rastrear fuentes ya vistas
            
            for doc in docs:
                source_name = format_source_name(doc.metadata)
                # Obtener más caracteres del contenido (200 en lugar de 80)
                content = doc.page_content.replace('\n', ' ').strip()
                if len(content) > 200:
                    preview = content[:200] + "..."
                else:
                    preview = content
                
                # Crear una clave única para evitar duplicados
                source_key = (source_name, preview)
                
                # Solo agregar si no la hemos visto antes
                if source_key not in seen_sources:
                    sources.append({
                        "name": source_name,
                        "preview": preview
                    })
                    seen_sources.add(source_key)
            
            # Agregar respuesta al historial
            st.session_state.chat_history.append({
                "role": "bot",
                "content": answer,
                "sources": sources
            })
            
            st.rerun()
            
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            st.session_state.chat_history.append({
                "role": "bot",
                "content": error_msg
            })
            st.rerun()
