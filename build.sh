#!/bin/bash
# Script de build para Linux/macOS
# Cria um executável único do BlockDNS

echo "Construindo executável BlockDNS..."
echo

# Verificar se PyInstaller está instalado
if ! python3 -c "import PyInstaller" 2>/dev/null; then
    echo "PyInstaller não encontrado. Instalando..."
    pip3 install pyinstaller
fi

# Criar executável usando python3 -m PyInstaller
echo "Criando executável..."
python3 -m PyInstaller --onefile --windowed --name BlockDNS --clean blockdns_test.py

if [ $? -eq 0 ]; then
    echo
    echo "Executável criado com sucesso!"
    echo "Localização: dist/BlockDNS"
    echo
else
    echo
    echo "Erro ao criar executável!"
    exit 1
fi

