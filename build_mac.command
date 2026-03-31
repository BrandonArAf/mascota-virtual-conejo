#!/bin/bash
echo "=== Preparando Súper Mascota Virtual para Mac ==="

# Instalar dependencias necesarias
echo "Instalando PyQt5 y PyInstaller..."
pip3 install PyQt5 pyinstaller

# Compilar para Mac (.app) usando el separador ':' para add-data
echo "Compilando aplicación nativa..."
python3 -m PyInstaller --clean --noconfirm --onefile --windowed --add-data "frames:frames" --icon="mascota_icon.ico" -n "MascotaVirtual" mascota_virtual_main.py

echo "=== ¡Compilación terminada Exitosamente! ==="
echo "Tu aplicación MascotaVirtual.app se encuentra ahora en la carpeta 'dist/'."
