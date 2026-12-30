# PDF Manager par GaLlaKk

Une application de bureau Python pour fusionner, séparer, compresser, faire pivoter et réorganiser les pages de fichiers PDF, exporter un PDF en images et transformer un lot d'images en PDF. L'application fonctionne localement : vous pouvez gérer vos PDF sans téléverser ni partager vos documents privés avec un service en ligne.

## Lire dans une autre langue

[English](README.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Português](README.pt.md) · [中文](README.zh.md) · [日本語](README.ja.md) · [Русский](README.ru.md) · [العربية](README.ar.md) · [한국어](README.ko.md) · [हिन्दी](README.hi.md)

## Fonctionnalités

- Fusionner plusieurs PDF en un seul document.
- Séparer un PDF en pages individuelles.
- Compresser les PDF en mode sans perte ou équilibré.
- Faire pivoter et réorganiser les pages avant l'enregistrement.
- Exporter un PDF en images (PNG, JPEG, WebP).
- Transformer un lot d'images en un PDF unique avec format A4/A3 et orientation portrait/paysage/automatique.
- Suivre la progression des opérations longues.

## Téléchargements

Pour chaque version publiée avec une étiquette `v*`, GitHub Actions crée des packages autonomes pour Windows, Linux et macOS. Téléchargez le package correspondant à votre système dans la section **Assets** de la page [GitHub Releases](https://github.com/GaLlaKk/pdf_manage_by_gallakk/releases) ; Python n'a pas besoin d'être installé.

La version de l'application est affichée dans le titre de la fenêtre. L'icône est incluse dans l'exécutable Windows et le bundle macOS ; elle est également utilisée dans la fenêtre de l'application, la boîte de dialogue de chargement et la barre des tâches.

Sur macOS, le premier lancement peut nécessiter une autorisation dans **Réglages Système → Confidentialité et sécurité**, car l'application n'est ni signée ni notariée. Les packages Linux ciblent l'architecture indiquée dans leur nom et nécessitent un environnement de bureau graphique avec prise en charge de Tk.

## Versions et publications

La version affichée par l'application est déduite de l'étiquette Git préfixée par `v` ; aucun fichier de version n'est à modifier. Pour publier une version, créez et poussez l'étiquette. Par exemple, pour la version `1.0.0` :

```bash
git tag v1.0.0
git push origin v1.0.0
```

Le même workflow peut être lancé manuellement depuis l'onglet **Actions** du dépôt ; les packages créés sont alors disponibles comme artefacts du workflow.

## Lancer depuis les sources

Installez Python 3.11 ou une version ultérieure ainsi que les dépendances, puis lancez l'application :

```bash
python -m pip install -r requirements.txt
python pdf_manager.py
```

### Lancement rapide sur Unix/Linux/macOS

Utilisez le script de lancement fourni :

```bash
./run_pdf_manager.sh
```

Voir [USAGE_UNIX.md](USAGE_UNIX.md) pour plus d'informations.

Pour lancer les tests :

```bash
python -m pip install -r requirements-build.txt
python -m pytest -q
```

## Documentation

- **[SPECIFICATION_FONCTIONNELLE.md](SPECIFICATION_FONCTIONNELLE.md)** : Fonctionnalités et workflows visibles par l'utilisateur.
- **[SPECIFICATION_TECHNIQUE.md](SPECIFICATION_TECHNIQUE.md)** : Architecture, conception et détails d'implémentation.
- **[AGENTS.md](AGENTS.md)** : Directives pour les agents de développement et contexte du projet.
- **[USAGE_UNIX.md](USAGE_UNIX.md)** : Guide d'installation et d'utilisation pour Unix/Linux/macOS.

## Organisation du projet

- `pdf_manager.py` : point d'entrée de l'application et orchestration de la fenêtre principale.
- `pdf_manager_ui/` : interface regroupée par fonctions de fusion, séparation, compression, export en images, conversion images vers PDF, filigrane et aperçu.
- `assets/icons/` : fichiers source des icônes de l'application.
- `scripts/` : scripts autonomes de compilation et de création des packages de publication.
- `tests/` : tests de l'application et du service PDF.
- `run_pdf_manager.sh` : script de lancement pour Unix/Linux/macOS.
- `run_pdf_manager.bat` : script de lancement pour Windows.
