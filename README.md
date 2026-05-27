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
- Ollama como motor LLM local
- openpyxl y pandas para archivos Excel
- pypdf para documentos PDF
- XML parser para diagramas Draw.io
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

Instalar Ollama desde:

```text
https://ollama.com/
```

Descargar los modelos requeridos:

```bash
ollama pull mistral
ollama pull nomic-embed-text
```

Verificar que Ollama este ejecutandose:

```bash
ollama list
```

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
LLM_MODEL=mistral
EMBEDDING_MODEL=nomic-embed-text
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
streamlit run app/ui/streamlit_app.py
```

Tambien se puede ejecutar el modo consola:

```bash
python main.py
```

Al iniciar, el sistema construye o carga el indice vectorial con los documentos disponibles.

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

Nota: para que las pruebas funcionen correctamente, Ollama debe estar activo y los modelos deben estar descargados.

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
- El sistema requiere que Ollama este instalado y ejecutandose para usar los modelos locales.
