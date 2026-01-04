@echo off
REM Script de build para Windows
REM Cria um executável único do BlockDNS

echo Construindo executavel BlockDNS...
echo.

REM Verificar se Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ERRO: Python nao encontrado! Por favor, instale o Python primeiro.
    pause
    exit /b 1
)

REM Verificar se PyInstaller está instalado
echo Verificando PyInstaller...
python -c "import PyInstaller" >nul 2>&1
if errorlevel 1 (
    echo PyInstaller nao encontrado. Instalando...
    python -m pip install pyinstaller
    if errorlevel 1 (
        echo ERRO: Falha ao instalar PyInstaller!
        pause
        exit /b 1
    )
    echo PyInstaller instalado com sucesso!
    echo.
)

REM Criar executável usando python -m PyInstaller
echo Criando executavel...
python -m PyInstaller --onefile --windowed --name BlockDNS --clean blockdns_test.py

if errorlevel 1 (
    echo.
    echo ERRO ao criar executavel!
    pause
    exit /b 1
)

echo.
echo Executavel criado com sucesso!
echo Localizacao: dist\BlockDNS.exe
echo.
pause

