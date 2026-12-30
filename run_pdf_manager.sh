#!/bin/bash

# PDF Manager by GaLlaKk - Unix/Linux launcher script

set -e

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

cd "$SCRIPT_DIR"

APP_PATH="$SCRIPT_DIR/pdf_manager.py"
REQ_PATH="$SCRIPT_DIR/requirements.txt"
VENV_PYTHON="$SCRIPT_DIR/../.venv/bin/python3"

# Determine which Python executable to use
if [ -f "$VENV_PYTHON" ]; then
    PYTHON_EXE="$VENV_PYTHON"
elif command -v python3 &> /dev/null; then
    PYTHON_EXE="python3"
elif command -v python &> /dev/null; then
    PYTHON_EXE="python"
else
    echo "Python introuvable."
    echo "Installez Python 3 puis relancez ce script."
    exit 1
fi

# Check Python version (require 3.11+)
PYTHON_VERSION=$("$PYTHON_EXE" -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
REQUIRED_VERSION="3.11"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" = "$REQUIRED_VERSION" ]; then
    # Version is acceptable
    true
else
    echo "PDF Manager nécessite Python 3.11 ou plus récent."
    echo "Version trouvée : Python $PYTHON_VERSION"
    exit 1
fi

# Check and install missing dependencies
if [ -f "$REQ_PATH" ]; then
    # Check if all required modules are available
    MODULES_MISSING=$("$PYTHON_EXE" -c "import importlib.util, sys; modules=['pypdf', 'cryptography', 'pymupdf', 'tkinterdnd2', 'PIL']; print('yes' if not all(importlib.util.find_spec(m) for m in modules) else '')")
    
    if [ -n "$MODULES_MISSING" ]; then
        echo "Installation des dépendances manquantes..."
        
        # Try to install with --user flag first (works on externally-managed environments)
        "$PYTHON_EXE" -m pip install --user -r "$REQ_PATH" 2>/dev/null || {
            # If that fails, try without --user flag
            "$PYTHON_EXE" -m pip install -r "$REQ_PATH"
        }
        
        if [ $? -ne 0 ]; then
            echo ""
            echo "Échec de l'installation des dépendances."
            echo ""
            echo "Solutions :"
            echo "1. Créer un environnement virtuel :"
            echo "   python3 -m venv .venv"
            echo "   source .venv/bin/activate"
            echo "   pip install -r requirements.txt"
            echo ""
            echo "2. Installer les dépendances système (Ubuntu/Debian) :"
            echo "   sudo apt install python3-tk python3-pil python3-cryptography"
            echo "   pip install --user pymupdf pypdf tkinterdnd2"
            echo ""
            exit 1
        fi
    fi
fi

# Check if application file exists
if [ ! -f "$APP_PATH" ]; then
    echo "Fichier d'application introuvable : $APP_PATH"
    exit 1
fi

# Launch the application
echo "Lancement de PDF Manager by GaLlaKk..."
"$PYTHON_EXE" "$APP_PATH"

exit $?
