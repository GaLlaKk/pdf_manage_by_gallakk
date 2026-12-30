# Spécification Technique - PDF Manager by GaLlaKk

**Version:** 1.0  
**Langue:** Français  
**Dernière mise à jour:** 30 décembre 2024

## Table des matières

1. [Architecture générale](#architecture-générale)
2. [Structure du projet](#structure-du-projet)
3. [Stack technologique](#stack-technologique)
4. [Couche métier (Service)](#couche-métier-service)
5. [Couche présentation (UI)](#couche-présentation-ui)
6. [Gestion des traductions](#gestion-des-traductions)
7. [Versioning](#versioning)
8. [Construction et déploiement](#construction-et-déploiement)
9. [Patterns et conventions](#patterns-et-conventions)
10. [Considérations de performance](#considérations-de-performance)

---

## Architecture générale

PDF Manager suit une **architecture en couches** séparant la logique métier de l'interface utilisateur :

```
┌─────────────────────────────────────────┐
│   Interface Utilisateur (Tkinter)       │
│   ├─ pdf_manager.py (orchestration)     │
│   ├─ pdf_manager_ui/ (mixins par tab)   │
│   └─ pdf_manager_translations.py        │
├─────────────────────────────────────────┤
│   Couche Métier (Services)              │
│   └─ pdf_manager_service.py             │
├─────────────────────────────────────────┤
│   Dépendances externes                  │
│   ├─ PyPDF (manipulation PDF)           │
│   ├─ PyMuPDF (rendu, export images)     │
│   ├─ PIL (traitement images)            │
│   └─ Tkinter (interface)                │
└─────────────────────────────────────────┘
```

**Avantages de cette architecture :**
- Séparation des responsabilités
- Facilité de test (service indépendant de l'UI)
- Réutilisabilité du code métier
- Maintenabilité améliorée

---

## Structure du projet

```
pdf_manage_by_gallakk/
├── pdf_manager.py                    # Point d'entrée, orchestration principale
├── pdf_manager_service.py            # Logique métier (fonctions PDF)
├── pdf_manager_ui/                   # Comportements UI par fonctionnalité
│   ├── __init__.py
│   ├── merge.py                      # Mixin pour fusion
│   ├── split.py                      # Mixin pour découpage
│   ├── compress.py                   # Mixin pour compression
│   ├── export_images.py              # Mixin pour export images
│   ├── images_to_pdf.py              # Mixin pour images vers PDF
│   ├── watermark.py                  # Mixin pour filigrane
│   └── preview.py                    # Mixin pour aperçu et rotation
├── pdf_manager_translations.py       # Traductions (11 langues)
├── pdf_manager_version.py            # Détection de version
├── assets/
│   └── icons/                        # Sources d'icônes
├── scripts/
│   ├── build_application.py          # Construction autonome
│   ├── package_release.py            # Empaquetage pour release
│   └── export_android_strings.py     # Export traductions Android
├── tests/
│   ├── test_pdf_service.py           # Tests unitaires (service)
│   ├── test_translations.py          # Tests de traductions
│   └── test_app_behavior.py          # Tests d'intégration
├── docs/
│   └── android-handoff/              # Spécifications pour port Android
├── .github/
│   └── workflows/
│       ├── ci.yml                    # Pipeline CI (tests)
│       └── cd.yml                    # Pipeline CD (build + release)
├── run_pdf_manager.sh                # Launcher Unix/Linux/macOS
├── run_pdf_manager.bat               # Launcher Windows
├── requirements.txt                  # Dépendances application
├── requirements-build.txt            # Dépendances build/test
├── README.md                         # Readme principal
├── README.fr.md                      # Readme français
├── SPECIFICATION_FONCTIONNELLE.md    # Spécification fonctionnelle
├── SPECIFICATION_TECHNIQUE.md        # Spécification technique (ce fichier)
└── AGENTS.md                         # Directives pour agents IA
```

---

## Stack technologique

### Langages et runtime

| Composant | Version | Rôle |
|-----------|---------|------|
| **Python** | 3.11+ | Runtime principal |
| **Tkinter** | (stdlib) | Interface graphique |

### Dépendances principales

| Paquet | Version | Rôle |
|--------|---------|------|
| **PyPDF** | 4.0+ | Manipulation structurée des PDFs |
| **PyMuPDF (fitz)** | 1.23+ | Rendu, extraction et export (images, watermark) |
| **Pillow (PIL)** | 10.0+ | Traitement d'images, conversion formats |
| **cryptography** | 41.0+ | Chiffrement (utile pour PDFs protégés) |
| **tkinterdnd2** | 0.3+ | Drag & drop Tkinter (fusion, images vers PDF) |

### Dépendances de build

| Paquet | Version | Rôle |
|--------|---------|------|
| **PyInstaller** | 6.0+ | Compilation en exécutable autonome |
| **pytest** | 7.0+ | Framework de test |

### Plateformes supportées

- 🖥️ **Windows** : 10, 11+ (exécutable .exe)
- 🐧 **Linux** : Ubuntu 20.04+, Debian 11+, Fedora (AppImage ou script)
- 🍎 **macOS** : 10.14+ (application .app)

---

## Couche métier (Service)

Le fichier `pdf_manager_service.py` contient toutes les opérations PDF réutilisables.

### Fonctions principales

#### 1. `merge_pdfs(pdf_files, output_path, page_rotations=None)`

Fusionne plusieurs PDFs en un seul document.

**Paramètres :**
- `pdf_files` (list[str]) : Liste des chemins des fichiers PDF
- `output_path` (str) : Chemin du fichier PDF de sortie
- `page_rotations` (dict, optionnel) : Rotations de pages {(file_idx, page_num): rotation_degrees}

**Retour :** `str` - Chemin du fichier de sortie

**Algorithme :**
1. Valider que tous les fichiers existent
2. Créer un fichier temporaire
3. Itérer sur chaque PDF et chaque page
4. Appliquer les rotations si nécessaire
5. Ajouter les pages au PDF de sortie
6. Atomiquement remplacer le fichier final

**Gestion d'erreurs :**
- Vérifier que les fichiers PDF sont valides
- Refuser de surcharger un fichier source

---

#### 2. `split_pdf_pages(pdf_file, output_dir, page_range=None)`

Découpe un PDF en pages individuelles ou en plages.

**Paramètres :**
- `pdf_file` (str) : Chemin du fichier PDF source
- `output_dir` (str) : Répertoire de sortie
- `page_range` (str, optionnel) : Plage de pages (e.g., "1,3-5,10")

**Retour :** `str` - Répertoire de sortie

**Format des plages :**
- `"1,3,5"` : Pages 1, 3 et 5
- `"1-5"` : Pages 1 à 5
- `"1,3-5,10-12"` : Combinaison (pages 1, 3-5, 10-12)

**Algorithme :**
1. Parser la plage de pages (ou utiliser toutes les pages)
2. Valider les numéros de page
3. Créer le répertoire de sortie si nécessaire
4. Itérer sur chaque page
5. Exporter chaque page en fichier séparé (pdf_1.pdf, pdf_2.pdf, etc.)

---

#### 3. `compress_pdf(pdf_file, output_path, mode='balanced')`

Compresse un PDF selon un mode donné.

**Paramètres :**
- `pdf_file` (str) : Chemin du PDF source
- `output_path` (str) : Chemin du PDF compressé
- `mode` (str) : Mode de compression ('lossless', 'balanced', 'maximum')

**Retour :** `str` - Chemin du fichier compressé

**Modes de compression :**

| Mode | Qualité | Taille | Cas d'usage |
|------|---------|--------|------------|
| **lossless** | Excellente | Moyenne | Documents texte importants |
| **balanced** | Bonne | Réduite | Utilisation générale (défaut) |
| **maximum** | Acceptable | Très réduite | Email, archivage |

**Algorithme :**
1. Charger le PDF
2. Selon le mode, appliquer différents niveaux de compression :
   - Compression des flux
   - Réduction de la résolution des images
   - Suppression des métadonnées optionnelles
3. Exporter le PDF compressé
4. Vérifier que la compression a eu effet

---

#### 4. `rotate_pdf_pages(pdf_file, output_path, rotations)`

Fait pivoter les pages d'un PDF.

**Paramètres :**
- `pdf_file` (str) : Chemin du PDF source
- `output_path` (str) : Chemin du PDF pivotée
- `rotations` (dict) : {page_num: rotation_degrees (90, 180, 270)}

**Retour :** `str` - Chemin du fichier pivoté

**Algorithme :**
1. Charger le PDF
2. Pour chaque page à pivoter :
   - Appliquer la rotation (90°, 180° ou 270°)
   - Ajuster les dimensions de la page si nécessaire
3. Exporter le PDF pivoté

---

#### 5. `export_pdf_to_images(pdf_file, output_dir, image_format='png', page_range=None, dpi=150, jpeg_quality=90)`

Exporte les pages d'un PDF en images.

**Paramètres :**
- `pdf_file` (str) : Chemin du PDF source
- `output_dir` (str) : Répertoire de sortie
- `image_format` (str) : Format ('png', 'jpeg', 'webp')
- `page_range` (str, optionnel) : Plage de pages
- `dpi` (int) : Résolution (100-2400 par défaut 150)
- `jpeg_quality` (int) : Qualité JPEG (0-100, défaut 90)

**Retour :** `list[str]` - Liste des chemins des fichiers créés

**Algorithme :**
1. Charger le PDF avec PyMuPDF
2. Itérer sur chaque page
3. Rendre la page en bitmap à la résolution demandée
4. Exporter en format choisi (page_1.png, page_2.png, etc.)

---

#### 6. `convert_images_to_pdf(image_files, output_path, paper_format='A4', orientation='portrait')`

Crée un PDF à partir d'images.

**Paramètres :**
- `image_files` (list[str]) : Liste des chemins des fichiers image
- `output_path` (str) : Chemin du PDF de sortie
- `paper_format` (str) : 'A4' ou 'A3'
- `orientation` (str) : 'portrait', 'landscape' ou 'auto'

**Retour :** `str` - Chemin du PDF créé

**Dimensions des formats :**
- A4 : 210 × 297 mm (portrait) ou 297 × 210 mm (paysage)
- A3 : 297 × 420 mm (portrait) ou 420 × 297 mm (paysage)

**Algorithme :**
1. Charger chaque image avec PIL
2. Déterminer les dimensions finales selon orientation auto
3. Redimensionner/adapter chaque image
4. Créer un PDF et ajouter les images
5. Exporter le PDF

---

#### 7. `add_watermark_to_pdf(pdf_file, output_path, watermark_text, opacity=0.3, page_selection=None)`

Ajoute un texte en filigrane sur un PDF.

**Paramètres :**
- `pdf_file` (str) : Chemin du PDF source
- `output_path` (str) : Chemin du PDF avec filigrane
- `watermark_text` (str) : Texte du filigrane
- `opacity` (float) : Opacité (0.1-1.0)
- `page_selection` (str, optionnel) : Plage de pages (défaut : toutes)

**Retour :** `str` - Chemin du fichier avec filigrane

**Algorithme :**
1. Charger le PDF
2. Pour chaque page sélectionnée :
   - Créer une couche de texte transparent en diagonale (45°)
   - Appliquer l'opacité
   - Fusionner avec le contenu original
3. Exporter le PDF

---

#### 8. `is_pdf_file(file_path)` / `is_image_file(file_path)`

Utilitaires de validation de fichiers.

**Paramètres :**
- `file_path` (str) : Chemin du fichier

**Retour :** `bool` - True si le fichier est valide

**Validation :**
- Vérifier l'extension
- Vérifier la signature du fichier (magic bytes)
- Pour les PDFs : tenter l'ouverture pour détecter les corruptions

---

### Gestion des fichiers temporaires

**Stratégie :**
1. Créer un fichier temporaire avec `tempfile.NamedTemporaryFile`
2. Effectuer l'opération PDF
3. Remplacer atomiquement le fichier de destination
4. Nettoyer le fichier temporaire automatiquement

**Avantages :**
- Prévention de la corruption lors d'interruptions
- Protection contre les surcharges accidentelles
- Nettoyage automatique en cas d'erreur

**Code type :**
```python
import tempfile
import shutil

with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
    tmp_path = tmp.name

try:
    # Effectuer l'opération sur tmp_path
    # ...
    # Remplacer atomiquement
    shutil.move(tmp_path, output_path)
except Exception as e:
    if os.path.exists(tmp_path):
        os.remove(tmp_path)
    raise
```

---

## Couche présentation (UI)

L'interface utilise **Tkinter** avec une architecture basée sur des **mixins** pour chaque onglet.

### Structure générale

**Fichier principal :** `pdf_manager.py`

```python
class PdfManagerApp(
    MergeMixin,
    SplitMixin,
    CompressMixin,
    ExportImagesMixin,
    ImagesToPdfMixin,
    WatermarkMixin,
    PreviewMixin,
    tk.Tk
):
    def __init__(self):
        # Initialisation Tkinter
        self.notebook = ttk.Notebook()
        
        # Créer chaque tab
        self.merge_tab = tk.Frame(self.notebook)
        self.build_merge_tab()
        # ... etc
```

### Pattern des mixins

Chaque fonctionnalité est implémentée dans un mixin :

```python
# pdf_manager_ui/merge.py
class MergeMixin:
    def build_merge_tab(self):
        """Construire l'interface de fusion."""
        # Créer les widgets
        # Lier les callbacks
        pass
    
    def choose_merge_source(self):
        """Callback : sélectionner un PDF."""
        pass
    
    def merge_pdfs_selected(self):
        """Callback : fusionner les PDFs sélectionnés."""
        self.run_with_loading(
            lambda: pdf_manager_service.merge_pdfs(...)
        )
```

**Avantages :**
- Chaque mixin = une responsabilité
- Facile à tester et déboguer
- Réutilisable dans d'autres contextes

### Gestion des tâches longues

Les opérations PDF peuvent être longues (seconds à minutes). Elles sont exécutées dans un **thread séparé** avec une fenêtre de chargement :

```python
def run_with_loading(self, func):
    """Exécuter func dans un thread avec dialogue de chargement."""
    loading_window = LoadingWindow(self)
    
    def run():
        try:
            result = func()
            self.after(0, lambda: loading_window.close())
            self.show_success(result)
        except Exception as e:
            self.after(0, lambda: loading_window.close())
            self.show_error(e)
    
    thread = threading.Thread(target=run, daemon=True)
    thread.start()
```

### Variables d'état

Les états UI sont gérés avec des **StringVar**, **DoubleVar**, etc. de Tkinter :

```python
class PdfManagerApp:
    def __init__(self):
        # Variables d'état
        self.merge_source_var = tk.StringVar()
        self.merge_output_var = tk.StringVar()
        self.watermark_opacity_var = tk.DoubleVar(value=0.3)
        
        # Lier aux widgets
        self.source_entry = tk.Entry(textvariable=self.merge_source_var)
        self.opacity_scale = ttk.Scale(variable=self.watermark_opacity_var)
```

### Dialogue de chargement

Classe spécialisée pour afficher la progression :

```python
class LoadingWindow(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Opération en cours...")
        tk.Label(self, text="Veuillez patienter...").pack()
        self.progress = ttk.Progressbar(self, mode='indeterminate')
        self.progress.pack()
        self.progress.start()
```

### Application de la langue

Chaque mixin met à jour ses libellés quand la langue change :

```python
def apply_language(self):
    """Mettre à jour tous les libellés selon la langue sélectionnée."""
    self.merge_title_label.config(text=self.t("merge_title"))
    self.merge_input_label.config(text=self.t("merge_input_label"))
    self.notebook.tab(0, text=self.t("merge_tab"))
    # ... etc
```

---

## Gestion des traductions

**Fichier :** `pdf_manager_translations.py`

### Structure

```python
TRANSLATIONS = {
    "fr": {
        "merge_tab": "Fusionner",
        "merge_title": "Fusion de PDFs",
        "merge_input_label": "Fichiers sources :",
        # ... 129+ clés par langue
    },
    "en": {
        "merge_tab": "Merge",
        "merge_title": "PDF Merge",
        "merge_input_label": "Source files:",
        # ...
    },
    # ... 11 langues
}

LANG_ORDER = ["fr", "en", "de", "es", "pt", "zh", "ja", "ru", "ar", "ko", "hi"]
```

### Conventions

1. **Clés identiques** dans toutes les langues
2. **Paramètres de format identiques** (e.g., `{0}`, `{file_size}`)
3. **Validation** via test `test_translations.py`

### Ajout de nouvelles clés

Exemple : ajouter une traduction pour le filigrane :

```python
# 1. Ajouter la clé à TOUTES les langues
"fr": {
    # ...
    "watermark_tab": "Filigrane",
    "watermark_title": "Ajout de filigrane",
}

"en": {
    # ...
    "watermark_tab": "Watermark",
    "watermark_title": "Add Watermark",
}

# 2. Mettre à jour le mixin
watermark_title_label = tk.Label(text=self.t("watermark_tab"))

# 3. Ajouter au apply_language()
self.watermark_title_label.config(text=self.t("watermark_title"))

# 4. Lancer les tests
pytest tests/test_translations.py
```

---

## Versioning

### Schéma de version

Utilise le **Git tagging** avec format `v{MAJOR}.{MINOR}.{PATCH}` :

- `v1.0.0` : Release 1.0
- `v1.0.1` : Correctif pour 1.0
- `v1.1.0` : Nouvelle fonctionnalité

### Détection de version

**Fichier :** `pdf_manager_version.py`

```python
def get_version():
    """Obtenir la version depuis le tag Git ou _build_version.py."""
    try:
        # 1. Essayer de charger depuis _build_version.py (généré au build)
        from _build_version import __version__
        return __version__
    except ImportError:
        # 2. Essayer git describe
        output = subprocess.check_output(['git', 'describe', '--tags']).decode()
        return output.strip().lstrip('v')
```

### Affichage dans l'application

La version s'affiche dans le titre de la fenêtre :

```python
root.title(f"PDF Manager by GaLlaKk - {get_version()}")
```

---

## Construction et déploiement

### Scripts de build

#### 1. `scripts/build_application.py`

Crée l'exécutable autonome :

```bash
python scripts/build_application.py --platform windows --version v1.0.0
```

Options :
- `--platform` : windows, linux, macos
- `--version` : Tag de version (optionnel)

Processus :
1. Préparer les icônes
2. Compiler avec PyInstaller
3. Générer `_build_version.py`
4. Placer dans `dist/`

#### 2. `scripts/package_release.py`

Empaquète l'exécutable pour la distribution :

```bash
python scripts/package_release.py --platform windows
```

Génère :
- `pdf-manager-v1.0.0-windows-x64.zip` (ou .dmg, .tar.gz)
- `SHA256SUMS.txt`

### Pipeline CI/CD

**Fichier :** `.github/workflows/ci.yml` et `.github/workflows/cd.yml`

**CI (Continuous Integration) :**
- Lancé sur : PR, push sur main
- Tests : `pytest tests/`
- Linting : contrôle de syntaxe

**CD (Continuous Deployment) :**
- Lancé sur : tag `v*`
- Vérifier que le tag est sur `main`
- Lancer CI
- Builder pour : Windows, Linux, macOS
- Créer release GitHub avec assets

### Prérequis de build

```bash
pip install -r requirements-build.txt
# Contient: pytest, PyInstaller, et requirements.txt
```

---

## Patterns et conventions

### Code Style

- **Python** : PEP 8 (120 caractères max)
- **Noms** :
  - Classes : `CamelCase` (e.g., `LoadingWindow`)
  - Fonctions : `snake_case` (e.g., `merge_pdfs`)
  - Constantes : `UPPER_SNAKE_CASE` (e.g., `TRANSLATIONS`)
  - Variables privées : `_leading_underscore` (e.g., `_tmp_file`)

### Gestion des erreurs

Pattern recommandé :

```python
def operation(self, param):
    """Effectuer une opération."""
    # 1. Valider les paramètres
    if not param:
        raise ValueError("Paramètre manquant")
    
    # 2. Essayer l'opération
    try:
        result = do_something(param)
    except IOError as e:
        raise OperationError(f"Erreur E/S : {e}") from e
    
    # 3. Retourner le résultat
    return result
```

### Documentation

Utiliser les **docstrings** au format Google/NumPy :

```python
def merge_pdfs(pdf_files, output_path, page_rotations=None):
    """Fusionner plusieurs PDFs en un seul.
    
    Args:
        pdf_files (list[str]): Chemins des fichiers PDF
        output_path (str): Chemin du PDF de sortie
        page_rotations (dict, optional): Rotations de pages
    
    Returns:
        str: Chemin du fichier de sortie
    
    Raises:
        FileNotFoundError: Si un fichier source n'existe pas
        ValueError: Si output_path est un fichier source
    """
```

### Tests

Organisation des tests :

```
tests/
├── test_pdf_service.py      # Tests du service (unitaires)
├── test_translations.py     # Tests de cohérence des traductions
└── test_app_behavior.py     # Tests d'intégration (UI simulée)
```

Exécution :

```bash
pytest tests/                      # Tous les tests
pytest tests/test_pdf_service.py   # Un fichier spécifique
pytest -v                          # Verbose
pytest -x                          # S'arrêter au premier échec
```

---

## Considérations de performance

### Optimisations implémentées

1. **Threading** : Opérations longues dans un thread séparé (UI responsive)
2. **Lazy loading** : Les aperçus PDF ne sont rendus qu'au besoin
3. **Caching** : Les métadonnées PDF sont mises en cache si possible
4. **Compression** : PyMuPDF optimise automatiquement le rendu

### Recommandations de configuration

| Ressource | Minimum | Recommandé |
|-----------|---------|------------|
| **RAM** | 2 GB | 4+ GB |
| **CPU** | Dual-core | Quad-core+ |
| **Disque libre** | 500 MB | 2+ GB |
| **Python** | 3.11 | 3.12+ |

### Profiling

Pour profiler une opération :

```python
import cProfile
import pstats

cProfile.run('merge_pdfs(...)', 'stats')
p = pstats.Stats('stats')
p.sort_stats('cumulative').print_stats(20)
```

### Limitations connues

1. **PDFs très volumineux** (>500 pages) : Ralentissement du rendu
2. **Résolution très élevée** (>1200 DPI) : Consommation mémoire importante
3. **Images haute résolution** : Ralentissement de la conversion

### Axes d'amélioration future

- Pool de threads pour le traitement parallèle
- Pagination pour les grands PDFs
- Cache LRU pour les aperçus rendus

---

## Dépannage du développement

### Problèmes courants

| Problème | Cause | Solution |
|----------|-------|----------|
| Import error : PyMuPDF | Dépendance non installée | `pip install -r requirements.txt` |
| Tkinter non trouvé | Tkinter non installé | Voir README (dépendances système) |
| Test de traduction échoue | Clé manquante dans une langue | Vérifier `TRANSLATIONS` |
| Fenêtre freeze | Opération PDF en main thread | Utiliser `run_with_loading()` |

### Debugging

Activer le logging :

```python
import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
logger.debug("Message de debug")
```

Lancer en debug Tkinter :

```python
root.tk.call('wm', 'attributes', '.', '-topmost', True)  # Toujours au-dessus
```

---

## Ressources externes

- **PyPDF** : https://github.com/py-pdf/pypdf
- **PyMuPDF** : https://pymupdf.io/
- **Pillow** : https://python-pillow.org/
- **Tkinter** : https://docs.python.org/3/library/tkinter.html
- **PyInstaller** : https://pyinstaller.org/

---

**Fin de la spécification technique**
