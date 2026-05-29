@echo off
REM Script para ejecutar la interfaz Streamlit en Windows

echo.
echo ========================================
echo   RAG Multifuente - Interfaz Streamlit
echo ========================================
echo.

REM Ejecutar Streamlit usando python -m
echo Iniciando interfaz Streamlit...
echo.

python -m streamlit run app/ui/streamlit_app.py

pause
