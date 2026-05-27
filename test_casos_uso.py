"""
SCRIPT DE VALIDACIÓN DE CASOS DE USO
Valida los 3 casos de uso obligatorios de la rúbrica
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.rag.build_index import build_index
from app.rag.query_engine import ask_question
from app.config import VECTORDB_DIR

def print_test_header(case_num, case_title):
    """Imprime encabezado de prueba"""
    print("\n" + "="*80)
    print(f"CASO DE USO {case_num}: {case_title}")
    print("="*80)

def print_result(result, success):
    """Imprime resultado"""
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"\n{status}")
    print(result)

def test_case_1_traceability(vectorstore):
    """
    CASO 1: Trazabilidad de Campo de BD en Código
    
    Pregunta: ¿En qué archivos de código se usa el campo 'X' definido en tabla 'Y'?
    
    Criterios de éxito:
    1. Cita la fuente Excel del campo
    2. Identifica archivos .py que lo usan
    3. Muestra líneas específicas
    4. Explica el impacto
    """
    print_test_header(1, "Trazabilidad de Campo de BD en Código")
    
    print("\n📋 Descripción:")
    print("Encuentra dónde se usa un campo de base de datos en el código fuente")
    
    # Pregunta 1: Campo específico
    question1 = "¿En qué archivos de código se usa el campo 'saldo' de la tabla 'cuentas'?"
    print(f"\n🔍 Pregunta 1: {question1}")
    
    response1, docs1 = ask_question(vectorstore, question1)
    print(f"\n📖 Respuesta:\n{response1}")
    
    # Evaluación
    success1 = (
        "saldo" in response1.lower() and 
        ("cuentas" in response1.lower() or ".py" in response1) and
        len(docs1) > 0
    )
    
    print(f"\n✓ Encontró documentos: {len(docs1)}")
    print(f"✓ Menciona 'saldo': {'✅' if 'saldo' in response1.lower() else '❌'}")
    print(f"✓ Menciona 'cuentas': {'✅' if 'cuentas' in response1.lower() else '❌'}")
    print(f"✓ Cita fuentes: {'✅' if '[1]' in response1 or '[2]' in response1 else '⚠️'}")
    
    # Pregunta 2: Otro campo
    question2 = "¿Qué funciones usan el campo 'usuario_id'?"
    print(f"\n🔍 Pregunta 2: {question2}")
    
    response2, docs2 = ask_question(vectorstore, question2)
    print(f"\n📖 Respuesta:\n{response2}")
    
    success2 = (
        len(docs2) > 0 and 
        ("usuario" in response2.lower() or "function" in response2.lower())
    )
    
    overall_success = success1 or success2
    print_result(
        f"Caso 1 {'completado' if overall_success else 'incompleto'}",
        overall_success
    )
    
    return overall_success

def test_case_2_architecture(vectorstore):
    """
    CASO 2: Explicación de Arquitectura (Draw.io vs Código)
    
    Pregunta: ¿Cómo se comunican los módulos según la arquitectura?
    
    Criterios de éxito:
    1. Cita diagrama Draw.io
    2. Explica relaciones entre componentes
    3. Valida con código fuente
    4. Muestra componentes específicos
    """
    print_test_header(2, "Explicación de Arquitectura")
    
    print("\n📋 Descripción:")
    print("Analiza la arquitectura desde diagramas y código fuente")
    
    # Pregunta 1: Arquitectura general
    question1 = "¿Cuál es la arquitectura del sistema y cómo se comunican los módulos?"
    print(f"\n🔍 Pregunta 1: {question1}")
    
    response1, docs1 = ask_question(vectorstore, question1)
    print(f"\n📖 Respuesta:\n{response1}")
    
    success1 = (
        len(docs1) > 0 and
        ("arquitectura" in response1.lower() or "modulo" in response1.lower() or "componente" in response1.lower())
    )
    
    print(f"\n✓ Encontró documentos: {len(docs1)}")
    print(f"✓ Menciona arquitectura/módulos: {'✅' if 'arquitectura' in response1.lower() or 'modulo' in response1.lower() else '⚠️'}")
    print(f"✓ Explica relaciones: {'✅' if 'comunica' in response1.lower() or 'relación' in response1.lower() else '⚠️'}")
    print(f"✓ Cita fuentes: {'✅' if '[1]' in response1 else '⚠️'}")
    
    # Pregunta 2: Componentes específicos
    question2 = "¿Qué componentes hay en el diagrama de arquitectura?"
    print(f"\n🔍 Pregunta 2: {question2}")
    
    response2, docs2 = ask_question(vectorstore, question2)
    print(f"\n📖 Respuesta:\n{response2}")
    
    success2 = (
        len(docs2) > 0 and
        ("componente" in response2.lower() or "modulo" in response2.lower() or "capa" in response2.lower())
    )
    
    overall_success = success1 or success2
    print_result(
        f"Caso 2 {'completado' if overall_success else 'incompleto'}",
        overall_success
    )
    
    return overall_success

def test_case_3_impact_analysis(vectorstore):
    """
    CASO 3: Análisis de Impacto ante Cambios
    
    Pregunta: ¿Cuál es el impacto si cambiamos estructura de datos?
    
    Criterios de éxito:
    1. Identifica archivos afectados
    2. Muestra dependencias en código
    3. Recomienda cambios asociados
    4. Explica impacto en negocio
    """
    print_test_header(3, "Análisis de Impacto ante Cambios")
    
    print("\n📋 Descripción:")
    print("Analiza qué pasa si se cambia una estructura o lógica de negocio")
    
    # Pregunta 1: Cambio en estructura
    question1 = "¿Cuál sería el impacto si cambiamos la estructura de la tabla de transacciones?"
    print(f"\n🔍 Pregunta 1: {question1}")
    
    response1, docs1 = ask_question(vectorstore, question1)
    print(f"\n📖 Respuesta:\n{response1}")
    
    success1 = (
        len(docs1) > 0 and
        ("transaccion" in response1.lower() or "archivo" in response1.lower() or "código" in response1.lower())
    )
    
    print(f"\n✓ Encontró documentos: {len(docs1)}")
    print(f"✓ Analiza transacciones: {'✅' if 'transaccion' in response1.lower() else '⚠️'}")
    print(f"✓ Identifica archivos: {'✅' if 'archivo' in response1.lower() or '.py' in response1 else '⚠️'}")
    print(f"✓ Propone soluciones: {'✅' if 'cambiar' in response1.lower() or 'modificar' in response1.lower() else '⚠️'}")
    
    # Pregunta 2: Dependencias
    question2 = "¿Qué módulos dependen del proceso de transacciones?"
    print(f"\n🔍 Pregunta 2: {question2}")
    
    response2, docs2 = ask_question(vectorstore, question2)
    print(f"\n📖 Respuesta:\n{response2}")
    
    success2 = (
        len(docs2) > 0 and
        ("modulo" in response2.lower() or "depende" in response2.lower() or "import" in response2.lower())
    )
    
    overall_success = success1 or success2
    print_result(
        f"Caso 3 {'completado' if overall_success else 'incompleto'}",
        overall_success
    )
    
    return overall_success

def generate_report(case1, case2, case3):
    """Genera reporte final"""
    print("\n\n" + "="*80)
    print("📊 REPORTE FINAL DE VALIDACIÓN")
    print("="*80)
    
    passed = sum([case1, case2, case3])
    total = 3
    percentage = (passed / total) * 100
    
    print(f"\n✅ Casos exitosos: {passed}/{total}")
    print(f"📈 Porcentaje: {percentage:.1f}%")
    
    print("\nDetalle:")
    print(f"  Caso 1 (Trazabilidad):        {'✅ PASS' if case1 else '❌ FAIL'}")
    print(f"  Caso 2 (Arquitectura):        {'✅ PASS' if case2 else '❌ FAIL'}")
    print(f"  Caso 3 (Análisis de Impacto): {'✅ PASS' if case3 else '❌ FAIL'}")
    
    print("\n💡 Notas:")
    print("  - Cada caso debe citar sus fuentes correctamente")
    print("  - Las respuestas deben ser específicas y detalladas")
    print("  - Se evaluará la precisión y relevancia de los documentos recuperados")
    
    if percentage >= 90:
        print("\n🎉 Excelente! Cumples con todos los criterios")
    elif percentage >= 70:
        print("\n⚠️  Necesitas mejorar algunos aspectos")
    else:
        print("\n🔧 Se requieren ajustes significativos")
    
    print("\n" + "="*80)

def main():
    print("\n" + "="*80)
    print("🔬 VALIDADOR DE CASOS DE USO - SISTEMA RAG")
    print("="*80)
    
    # Cargar/construir índice
    print("\n⏳ Cargando sistema RAG...")
    if not os.path.exists(VECTORDB_DIR):
        print("   Construyendo índice vectorial (primera vez)...")
        vectorstore = build_index()
    else:
        from langchain_community.vectorstores import Chroma
        from langchain_ollama import OllamaEmbeddings
        from app.config import EMBEDDING_MODEL
        
        embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL)
        vectorstore = Chroma(persist_directory=VECTORDB_DIR, embedding_function=embeddings)
        print("   ✅ Índice cargado")
    
    # Ejecutar casos de uso
    try:
        case1_result = test_case_1_traceability(vectorstore)
        case2_result = test_case_2_architecture(vectorstore)
        case3_result = test_case_3_impact_analysis(vectorstore)
    except Exception as e:
        print(f"\n❌ Error durante validación: {e}")
        import traceback
        traceback.print_exc()
        case1_result = case2_result = case3_result = False
    
    # Generar reporte
    generate_report(case1_result, case2_result, case3_result)

if __name__ == "__main__":
    main()
