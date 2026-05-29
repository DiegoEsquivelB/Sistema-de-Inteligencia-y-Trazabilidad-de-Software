# Sistema de Inteligencia y Trazabilidad de Software

Proyecto de Inteligencia Artificial para construir un sistema RAG capaz de centralizar conocimiento tecnico de codigo fuente, diagramas, diccionarios de datos, documentacion e infraestructura.

El sistema permite consultar informacion tecnica del proyecto, analizar trazabilidad entre campos de base de datos y archivos de codigo, explicar arquitectura a partir de diagramas y evaluar impacto ante cambios de negocio.

## Datos Generales

Universidad Mariano Galvez de Guatemala  
Sede Portales  
Ingenieria en Sistemas de Informacion  
Noveno Ciclo, Seccion A  
Curso: Inteligencia Artificial  
Docente: Ing. Carlos Jose Martinez Bolanos  
Proyecto: Sistema de Inteligencia y Trazabilidad de Software

## Objetivo

Desarrollar un asistente tipo Arquitecto de Software Senior usando Generacion Aumentada por Recuperacion (RAG), capaz de responder preguntas tecnicas usando documentos cargados como fuente principal de conocimiento.

El sistema prioriza la informacion indexada localmente y cita las fuentes utilizadas en cada respuesta para reducir alucinaciones.

## Stack Tecnologico

- Python 3.10+
- Streamlit para la interfaz de usuario
- LangChain para orquestacion RAG
- ChromaDB como base vectorial local
- Groq como proveedor del modelo LLM
- Hugging Face Sentence Transformers para embeddings locales
- openpyxl y pandas para archivos Excel
- pypdf para documentos PDF
- XML parser para diagramas Draw.io
- SpeechRecognition para voz a texto opcional
- gTTS para texto a voz opcional
- Docker y Kubernetes para infraestructura de despliegue

## Estructura del Proyecto

```text
Proyecto FINAL IA/
  app/
    config.py
    ingest/
      drawio_ingest.py
      excel_ingest.py
      git_ingest.py
      infra_ingest.py
      markdown_ingest.py
      mermaid_ingest.py
      pdf_ingest.py
      structured_ingest.py
    rag/
      build_index.py
      embeddings.py
      query_engine.py
      vector_store.py
    ui/
      streamlit_app.py
  data/
    drawio/
    excel/
    mermaid/
    pdf/
    repos/
  k8s/
  vectordb/
  main.py
  requirements.txt
  Dockerfile
  docker-compose.yaml
  ARQUITECTURA_TECNICA.md
  INFRAESTRUCTURA.md
  test_casos_uso.py
```

## Fuentes de Datos Soportadas

El sistema indexa los siguientes tipos de artefactos:

- Repositorios locales de codigo fuente en `data/repos/`
- Repositorios remotos de GitHub configurados en `.env`
- Diagramas Draw.io en `data/drawio/`
- Diagramas Mermaid en `data/mermaid/`
- Diccionarios de datos y hojas Excel en `data/excel/`
- Documentos PDF en `data/pdf/`
- Archivos Markdown
- Archivos CSV y JSON
- Archivos de infraestructura como `Dockerfile`, `docker-compose.yaml` y manifiestos Kubernetes

## Requisitos Previos

Instalar Python 3.10 o superior.

Crear una API key de Groq desde:

```text
https://console.groq.com/
```

La primera vez que se construye el indice, el modelo de embeddings de Hugging Face se descarga automaticamente.

## Instalacion

Crear y activar un entorno virtual:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Instalar dependencias:

```bash
pip install -r requirements.txt
```


## Variables de Entorno

Ejemplo de configuracion esperada:

```env
GROQ_API_KEY=tu_groq_api_key
LLM_MODEL=llama-3.1-8b-instant
LLM_TEMPERATURE=0
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
VECTORDB_DIR=vectordb
DATA_DIR=data
PDF_DIR=data/pdf
EXCEL_DIR=data/excel
DRAWIO_DIR=data/drawio
MERMAID_DIR=data/mermaid
REPOS_DIR=data/repos
LOCAL_REPOS=data/repos/banco,data/repos/inventario,data/repos/tareas,data/repos/contactos,data/repos/tienda
REMOTE_REPOS=DiegoEsquivelB/ReplicacionTuring
```

## Ejecucion

Ejecutar la interfaz web:

```bash
python -m streamlit run app/ui/streamlit_app.py
```

Tambien se puede ejecutar el modo consola:

```bash
python main.py
```

Al iniciar, el sistema construye o carga el indice vectorial con los documentos disponibles. Si es la primera ejecucion con el modelo de embeddings actual, la descarga inicial puede tardar unos minutos.

## Funciones de Voz Opcionales

La interfaz Streamlit integra los controles de voz junto al campo de pregunta para que el flujo sea directo: escribir, usar microfono o enviar.

### Voz a texto (STT)

La entrada de voz se implemento con `SpeechRecognition`.

Flujo:

1. El usuario abre el control `Mic` junto al boton `Enviar`.
2. Graba una pregunta o sube un archivo de audio.
3. La funcion `transcribe_audio()` lee el audio.
4. `SpeechRecognition` transcribe el audio a texto en espanol.
5. El texto transcrito se agrega al historial como pregunta del usuario.
6. El sistema RAG procesa esa pregunta igual que si hubiera sido escrita manualmente.

En versiones recientes de Streamlit se usa `st.audio_input()` para grabar desde el navegador. Si esa funcion no esta disponible, la interfaz permite subir archivos `wav`, `aiff`, `aif` o `flac`.

### Texto a voz (TTS)

La lectura de respuestas se implemento con `gTTS`.

Flujo:

1. El usuario activa `Leer respuesta` debajo del campo de pregunta.
2. Cuando el asistente genera una respuesta, la funcion `synthesize_speech()` convierte el texto a audio MP3.
3. Streamlit muestra un reproductor con `st.audio()`.
4. El usuario puede reproducir la respuesta generada.

Estas funciones son opcionales. Si `SpeechRecognition` o `gTTS` no estan instalados, el chat escrito sigue funcionando y la interfaz muestra un aviso.

## Reconstruccion del Indice

Si se agregan nuevos documentos o repositorios, reconstruir el indice desde la aplicacion o ejecutando:

```bash
python main.py
```

La base vectorial se guarda en:

```text
vectordb/
```

## Casos de Uso de Validacion

### Caso 1: Trazabilidad de campo de base de datos en codigo

Pregunta sugerida:

```text
En que archivos de codigo se usa el campo saldo de la tabla cuentas?
```

Objetivo:

- Encontrar el campo en el diccionario de datos.
- Relacionarlo con archivos de codigo.
- Mostrar fuentes y lineas donde aparece.

### Caso 2: Explicacion de arquitectura basada en diagramas y codigo

Pregunta sugerida:

```text
Cual es la arquitectura del sistema y como se comunican los modulos?
```

Objetivo:

- Usar diagramas Draw.io o Mermaid como fuente.
- Relacionar componentes con archivos del sistema.
- Citar los documentos utilizados.

### Caso 3: Analisis de impacto ante cambios

Pregunta sugerida:

```text
Cual seria el impacto si cambiamos la estructura de la tabla de transacciones?
```

Objetivo:

- Identificar archivos afectados.
- Explicar dependencias.
- Recomendar puntos que deben revisarse.

## Validacion Automatizada

El archivo `test_casos_uso.py` contiene pruebas.

Ejecutar:

```bash
python test_casos_uso.py
```

Nota: para que las pruebas funcionen correctamente, `GROQ_API_KEY` debe estar configurada y el indice debe estar construido con el modelo de embeddings actual.

## Citas de Fuentes

Cada respuesta del asistente debe incluir referencias a las fuentes utilizadas.

Ejemplos de metadatos citables:

- Archivo de codigo y lineas
- Hoja y fila de Excel
- Nombre de diagrama Draw.io
- Fragmento de Markdown
- Archivo PDF
- Archivo de infraestructura

Esto permite demostrar trazabilidad y reducir respuestas inventadas.

## Infraestructura

El proyecto incluye:

- `Dockerfile`
- `docker-compose.yaml`
- `k8s/deployment.yaml`
- `k8s/service.yaml`

Ejecutar con Docker Compose:

```bash
docker compose up --build
```

La aplicacion queda disponible en:

```text
http://localhost:8501
```

## Limitaciones

- La calidad de las respuestas depende de la calidad de los documentos indexados.
- Si se agregan nuevos archivos, se debe reconstruir el indice.
- Las respuestas deben considerarse validas solamente cuando citan fuentes existentes.
- Groq requiere conexion a internet y una API key valida para generar respuestas.
- Los embeddings se ejecutan localmente con Hugging Face Sentence Transformers.

## Para correr con Docker Compose:

cd "C:\Users\Diego Esquivel\Desktop\Proyecto FINAL IA"
docker compose up --build
Luego abre:

http://localhost:8501
Asegúrate de tener .env con:

GROQ_API_KEY=tu_api_key_real