# Utilisation de PDF Manager sur Unix/Linux

## Lancement rapide

### Méthode 1 : Utiliser le script de lancement (recommandé)

```bash
./run_pdf_manager.sh
```

Le script fera automatiquement :
- Vérifier la version de Python (3.11 minimum requise)
- Installer les dépendances manquantes si nécessaire
- Lancer l'application

### Méthode 2 : Lancement direct avec Python

```bash
python3 pdf_manager.py
```

### Méthode 3 : Avec un environnement virtuel

```bash
# Créer l'environnement virtuel (une seule fois)
python3 -m venv .venv

# Activer l'environnement
source .venv/bin/activate

# Installer les dépendances
pip install -r requirements.txt

# Lancer l'application
python3 pdf_manager.py
```

## Prérequis

- **Python 3.11 ou plus récent**
- **pip** (gestionnaire de paquets Python)

Vérifiez votre version de Python :
```bash
python3 --version
```

## Installation des dépendances

Si vous préférez installer les dépendances manuellement :

```bash
pip install -r requirements.txt
```

Dépendances principales :
- `pypdf` : Manipulation de PDFs
- `pymupdf` : Rendu et traitement PDF
- `PIL` : Traitement d'images
- `cryptography` : Sécurité
- `tkinterdnd2` : Drag & drop Tkinter

## Résolution de problèmes

### "Python introuvable"

Installez Python 3.11+ :
```bash
# Ubuntu/Debian
sudo apt install python3.11

# Fedora/RHEL
sudo dnf install python3.11

# macOS (avec Homebrew)
brew install python@3.11
```

### "Échec de l'installation des dépendances"

Essayez de mettre à jour pip :
```bash
python3 -m pip install --upgrade pip

# Puis relancez le script
./run_pdf_manager.sh
```

### Problèmes d'affichage sur Linux

Si l'interface Tkinter a des problèmes d'affichage, installez les paquets requis :
```bash
# Ubuntu/Debian
sudo apt install python3-tk python3-dev

# Fedora/RHEL
sudo dnf install python3-tkinter python3-devel
```

## Raccourcis de lancement

### Créer un alias shell

Ajoutez cette ligne à votre `~/.bashrc` ou `~/.zshrc` :

```bash
alias pdf-manager='~/chemin/vers/pdf_manage_by_gallakk/run_pdf_manager.sh'
```

Puis dans un nouveau terminal :
```bash
pdf-manager
```

### Créer un raccourci desktop (Linux)

Créez un fichier `~/.local/share/applications/pdf-manager.desktop` :

```ini
[Desktop Entry]
Version=1.0
Type=Application
Name=PDF Manager
Comment=Gestionnaire PDF local
Exec=/path/to/pdf_manage_by_gallakk/run_pdf_manager.sh
Icon=application-pdf
Terminal=false
Categories=Office;Utility;
```

Remplacez `/path/to/pdf_manage_by_gallakk` par le chemin complet du dossier de l'application.

## Fonctionnalités

PDF Manager vous permet de :

- **Fusionner** : Combiner plusieurs PDFs en un seul fichier
- **Découper** : Extraire des pages d'un PDF
- **Compresser** : Réduire la taille des PDFs
- **Prévisualiser** : Voir les pages et pivoter les vues
- **Exporter en images** : Convertir un PDF en PNG/JPEG/WebP
- **Images vers PDF** : Créer un PDF à partir d'images
- **Ajouter un filigrane** : Ajouter du texte en filigrane sur les pages

Toutes les opérations se font **localement** sans connexion à Internet.

## Langues supportées

L'application supporte 11 langues :
- Français (FR)
- Anglais (EN)
- Allemand (DE)
- Espagnol (ES)
- Portugais (PT)
- Chinois simplifié (ZH)
- Japonais (JA)
- Russe (RU)
- Arabe (AR)
- Coréen (KO)
- Hindi (HI)

La langue est sélectionnée au premier lancement et peut être modifiée dans les paramètres.
