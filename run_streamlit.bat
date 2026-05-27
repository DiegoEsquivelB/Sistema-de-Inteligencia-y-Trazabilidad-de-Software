@echo off
REM Script para ejecutar la interfaz Streamlit en Windows

echo.
echo ========================================
echo   RAG Multifuente - Interfaz Streamlit
echo ========================================
echo.

REM Verificar si Ollama está corriendo
echo Verificando Ollama...
curl http://localhost:11434/ >nul 2>&1

if %errorlevel% neq 0 (
    echo.
    echo [!] Ollama no está corriendo.
    echo Inicia Ollama con: ollama serve
    echo.
    pause
    exit /b 1
)

echo [OK] Ollama está disponible
echo.

REM Ejecutar Streamlit usando python -m
echo Iniciando interfaz Streamlit...
echo.

python -m streamlit run app/ui/streamlit_app.py

pause
