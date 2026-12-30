# Spécification Fonctionnelle - PDF Manager by GaLlaKk

**Version:** 1.0  
**Langue:** Français (English version: [SPECIFICATION_FONCTIONNELLE.md](SPECIFICATION_FONCTIONNELLE.md) - version française only)  
**Dernière mise à jour:** 30 décembre 2024

## Table des matières

1. [Vue d'ensemble](#vue-densemble)
2. [Fonctionnalités principales](#fonctionnalités-principales)
3. [Interface utilisateur](#interface-utilisateur)
4. [Flux de travail](#flux-de-travail)
5. [Support multilingue](#support-multilingue)
6. [Gestion des erreurs](#gestion-des-erreurs)
7. [Limitations et comportements spécifiques](#limitations-et-comportements-spécifiques)

---

## Vue d'ensemble

PDF Manager est une application de bureau permettant de manipuler des fichiers PDF localement sans connectivité Internet. Elle offre une suite d'outils pour les opérations couantes sur les PDFs : fusion, séparation, compression, rotation, réorganisation, export en images et conversion images vers PDF.

**Utilisateurs cibles :**
- Utilisateurs ayant besoin de traiter des PDFs de manière sécurisée (données locales)
- Développeurs et administrateurs nécessitant des outils de manipulation PDF en ligne de commande
- Utilisateurs préférant une interface graphique simple et intuitive

**Principe fondamental :**
Tous les fichiers restent **locaux** et ne sont jamais transmis à des services externes.

---

## Fonctionnalités principales

### 1. Fusion de PDFs (Merge)

**Objectif :** Combiner plusieurs fichiers PDF en un seul document.

**Flux utilisateur :**
1. Accéder à l'onglet "Fusionner"
2. Sélectionner plusieurs fichiers PDF en utilisant le bouton "Parcourir"
3. Afficher l'aperçu de chaque page
4. Réorganiser les fichiers avec drag-and-drop
5. Modifier les rotations des pages (90°, 180°, 270°)
6. Choisir le chemin de sortie du PDF fusionné
7. Cliquer sur "Fusionner" pour exécuter l'opération

**Comportements :**
- L'ordre des fichiers sélectionnés est préservé dans le document final
- Les rotations appliquées en prévisualisation sont intégrées au PDF fusionné
- Le fichier source **n'est jamais modifié**
- Les fichiers doivent être des PDFs valides

**Validation :**
- Au minimum 1 fichier PDF doit être sélectionné
- Le chemin de sortie doit être spécifié
- Refuser de fusionner si le fichier de sortie existe déjà dans le répertoire de sortie (prévention de la surcharge)

---

### 2. Découpage de PDFs (Split)

**Objectif :** Extraire des pages d'un PDF en fichiers séparés ou par plages.

**Flux utilisateur :**
1. Accéder à l'onglet "Découper"
2. Sélectionner un fichier PDF source
3. Spécifier le mode de sortie :
   - Par page (un fichier par page)
   - Par plage (pages spécifiées)
4. Choisir le répertoire de sortie
5. Cliquer sur "Découper"

**Comportements :**
- Format des pages : "1,3,5" (pages spécifiques) ou "1-5" (plage)
- Création d'un fichier par page ou par plage selon le mode
- Numérotation automatique des fichiers de sortie (pdf_1.pdf, pdf_2.pdf, etc.)
- Le fichier source **n'est jamais modifié**

**Validation :**
- Vérifier que les numéros de page sont valides et dans la plage du PDF
- S'assurer que le répertoire de sortie existe ou peut être créé

---

### 3. Compression de PDFs (Compress)

**Objectif :** Réduire la taille des fichiers PDF.

**Flux utilisateur :**
1. Accéder à l'onglet "Compresser"
2. Sélectionner un fichier PDF
3. Choisir le mode de compression :
   - **Sans perte** : Meilleure qualité, fichier plus gros
   - **Équilibré** : Compromis qualité/taille (par défaut)
   - **Maximal** : Meilleure compression, qualité réduite
4. Choisir le chemin de sortie
5. Cliquer sur "Compresser"

**Comportements :**
- La compression ne modifie pas le contenu textuel du PDF
- Les images sont compressées selon le mode sélectionné
- Le fichier source **n'est jamais modifié**
- Affichage du ratio de compression (e.g., "50% de réduction")

**Validation :**
- Le fichier PDF doit être valide
- Refuser d'écraser le fichier source

---

### 4. Prévisualisation et Rotation (Preview)

**Objectif :** Visualiser les pages d'un PDF et appliquer des rotations temporaires.

**Flux utilisateur :**
1. Accéder à l'onglet "Aperçu"
2. Sélectionner un fichier PDF
3. Naviguer entre les pages
4. Appliquer des rotations (90°, 180°, 270°) sur une page ou plusieurs
5. Exporter une copie avec les rotations appliquées (optionnel)

**Comportements :**
- Les rotations appliquées sont **temporaires** (uniquement en prévisualisation)
- Les rotations sont enregistrées en tant que copie du PDF si l'utilisateur choisit "Enregistrer"
- Navigation fluide entre les pages
- Affichage du numéro de page et du total

**Validation :**
- Afficher un message si le fichier n'est pas lisible
- Gérer les PDFs avec un grand nombre de pages (optimisation du rendu)

---

### 5. Export en Images (Export to Images)

**Objectif :** Convertir un PDF en images (PNG, JPEG, WebP).

**Flux utilisateur :**
1. Accéder à l'onglet "Exporter en images"
2. Sélectionner un fichier PDF
3. Choisir le format de sortie (PNG, JPEG, WebP)
4. Sélectionner les pages à exporter :
   - Toutes les pages
   - Pages spécifiques (e.g., "1,3-5")
5. Régler la résolution (DPI) ou la qualité
6. Choisir le répertoire de sortie
7. Cliquer sur "Exporter"

**Comportements :**
- Un fichier image par page exportée
- Numérotation automatique des fichiers (page_1.png, page_2.png, etc.)
- Respect de la résolution demandée
- Pour JPEG, curseur de qualité (0-100 %)

**Validation :**
- Vérifier la validité des numéros de page
- S'assurer que le répertoire de sortie est accessible

---

### 6. Conversion Images vers PDF (Images to PDF)

**Objectif :** Créer un PDF à partir d'une série d'images.

**Flux utilisateur :**
1. Accéder à l'onglet "Images vers PDF"
2. Sélectionner un dossier contenant les images
3. Les images sont listées automatiquement (PNG, JPEG, WebP, BMP, etc.)
4. Réorganiser l'ordre si nécessaire
5. Choisir le format de page (A4, A3)
6. Choisir l'orientation (Portrait, Paysage, Auto)
7. Choisir le chemin du PDF de sortie
8. Cliquer sur "Créer un PDF"

**Comportements :**
- Format A4 : 210 × 297 mm
- Format A3 : 297 × 420 mm
- Orientation Auto : adapter aux dimensions de l'image
- Les images sont redimensionnées pour tenir sur la page

**Validation :**
- Au minimum 1 image doit être sélectionnée
- Les formats d'image supportés : PNG, JPEG, WebP, BMP, GIF
- Vérifier que les images sont valides

---

### 7. Ajout de Filigrane (Watermark)

**Objectif :** Ajouter un texte en filigrane sur les pages d'un PDF.

**Flux utilisateur :**
1. Accéder à l'onglet "Filigrane"
2. Sélectionner un fichier PDF
3. Entrer le texte du filigrane
4. Régler l'opacité du filigrane (0.1 à 1.0)
5. Choisir les pages :
   - Toutes les pages
   - Pages spécifiques (e.g., "1,3-5,10")
6. Choisir le chemin de sortie
7. Cliquer sur "Ajouter le filigrane"

**Comportements :**
- Le filigrane est appliqué en diagonale sur chaque page
- L'opacité contrôle la transparence (0.1 = très transparent, 1.0 = opaque)
- Le texte du filigrane est affiché en grande police
- Le fichier source **n'est jamais modifié**

**Validation :**
- Le texte du filigrane ne doit pas être vide
- Les numéros de page doivent être valides
- Refuser d'écraser le fichier source

---

## Interface utilisateur

### Structure générale

L'application utilise une interface à **onglets** (tabs) permettant d'accéder aux différentes fonctionnalités :

1. **Fusionner** - Fusion de PDFs
2. **Découper** - Découpage de PDFs
3. **Compresser** - Compression de PDFs
4. **Exporter en images** - Export en images
5. **Images vers PDF** - Conversion images vers PDF
6. **Filigrane** - Ajout de filigrane
7. **Aperçu** - Prévisualisation et rotation

### Éléments courants

**Champs de saisie de fichiers :**
- Affichage du chemin complet du fichier sélectionné
- Bouton "Parcourir" pour ouvrir le sélecteur de fichiers
- Support du drag-and-drop

**Sélecteurs de répertoire :**
- Affichage du chemin
- Bouton "Parcourir" pour ouvrir le sélecteur de dossier

**Curseurs :**
- Utilisés pour l'opacité (Filigrane) et la qualité (JPEG)
- Affichage de la valeur actuelle

**Boutons radio :**
- Sélection d'un mode parmi plusieurs options
- Exemple : Mode de découpage (par page / par plage)

**Listes :**
- Affichage des fichiers à traiter
- Support du drag-and-drop pour la réorganisation
- Sélection multiple pour certaines opérations

### Fenêtres de dialogue

**Aperçu (Preview) :**
- Affichage de la page actuelle
- Boutons de navigation (Page précédente, suivante)
- Affichage du numéro de page et du total
- Boutons de rotation (90°, 180°, 270°)

**Dialogue de chargement :**
- Affichage lors des opérations longues
- Barre de progression
- Indication de l'opération en cours
- Bouton d'annulation

**Messages de succès/erreur :**
- Dialogue modale avec le détail de l'opération
- Statistiques (nombre de pages, taille du fichier, temps écoulé, etc.)

---

## Flux de travail

### Exemple 1 : Fusionner deux PDFs et compresser le résultat

1. Ouvrir l'onglet "Fusionner"
2. Sélectionner document1.pdf et document2.pdf
3. Cliquer sur "Fusionner" → Génère merged.pdf
4. Ouvrir l'onglet "Compresser"
5. Sélectionner merged.pdf
6. Choisir le mode "Équilibré"
7. Cliquer sur "Compresser" → Génère merged_compressed.pdf

### Exemple 2 : Créer un PDF à partir d'images scannées

1. Scanner des pages en JPEG
2. Ouvrir l'onglet "Images vers PDF"
3. Sélectionner le dossier contenant les images
4. Vérifier l'ordre des pages
5. Choisir Format A4, Orientation Portrait
6. Cliquer sur "Créer un PDF" → Génère scan.pdf

### Exemple 3 : Réorganiser un PDF

1. Ouvrir l'onglet "Aperçu"
2. Sélectionner le PDF à réorganiser
3. Vérifier que les pages sont dans le bon ordre
4. Appliquer les rotations nécessaires
5. Ouvrir l'onglet "Découper"
6. Découper en pages individuelles
7. Ouvrir l'onglet "Fusionner"
8. Réorganiser les pages individuelles dans l'ordre voulu
9. Fusionner en un nouveau PDF

---

## Support multilingue

L'application supporte **11 langues** :

- 🇫🇷 Français (FR)
- 🇬🇧 English (EN)
- 🇩🇪 Deutsch (DE)
- 🇪🇸 Español (ES)
- 🇵🇹 Português (PT)
- 🇨🇳 中文 / Zhōngwén (ZH)
- 🇯🇵 日本語 / Nihongo (JA)
- 🇷🇺 Русский (RU)
- 🇸🇦 العربية / Al-ʻArabiyyah (AR)
- 🇰🇷 한국어 / Hangugeo (KO)
- 🇮🇳 हिन्दी / Hindi (HI)

**Fonctionnement :**
- La langue est sélectionnée au premier lancement
- Peut être modifiée à tout moment via le menu (si disponible)
- Toutes les étiquettes, messages et dialogues sont traduits

**Considérations de traduction :**
- Les traductions doivent conserver le nombre et le type de paramètres de format
- Les clés de traduction sont identiques dans toutes les langues
- Vérification automatique de la cohérence des traductions lors du build

---

## Gestion des erreurs

### Erreurs courantes et messages

| Situation | Message | Action |
|-----------|---------|--------|
| Fichier invalide | "Le fichier sélectionné n'est pas un PDF valide" | Demander à l'utilisateur de choisir un autre fichier |
| Fichier non trouvé | "Fichier introuvable : [chemin]" | Vérifier le chemin fourni |
| Répertoire inexistant | "Répertoire de sortie introuvable" | Créer le répertoire ou choisir un chemin valide |
| Permission refusée | "Accès refusé lors de l'écriture du fichier" | Vérifier les permissions du répertoire |
| Paramètres invalides | "Format de pages invalide : [entrée]" | Afficher le format attendu (e.g., "1,3-5") |
| Opération annulée | "Opération annulée par l'utilisateur" | Aucune action (l'utilisateur a annulé volontairement) |
| Pas assez d'espace disque | "Espace disque insuffisant" | Libérer de l'espace ou choisir un autre disque |

### Stratégie de gestion

1. **Validation en entrée** : Vérifier tous les paramètres avant de lancer l'opération
2. **Feedback utilisateur** : Afficher un dialogue avec le détail de l'erreur
3. **Logging** : Enregistrer les erreurs pour le débogage (fichiers logs optionnels)
4. **Récupération gracieuse** : Ne jamais laisser l'application dans un état incohérent

---

## Limitations et comportements spécifiques

### Limitations techniques

1. **Taille des fichiers** : Pas de limite théorique, mais la performance dépend de la RAM disponible
2. **Nombre de pages** : Testé jusqu'à 10 000 pages ; peut ralentir avec des fichiers très volumineux
3. **Résolution d'export** : Jusqu'à 2400 DPI (limité par les capacités de rendu)
4. **Formats image supportés** : PNG, JPEG, WebP, BMP, GIF (voir requirements)

### Comportements spécifiques

**Fusion :**
- Si deux fichiers ont le même nom, le second est suffixé (_1, _2, etc.)
- L'ordre des fichiers sélectionnés est conservé dans le PDF fusionné
- Les pages rotées conservent leur rotation après fusion

**Découpage :**
- Les fichiers de sortie sont numérotés à partir de 1
- Exemple : extract_1.pdf, extract_2.pdf, extract_3.pdf

**Compression :**
- Les PDFs déjà très compressés ne bénéficient que peu du traitement
- La compression ne modifie pas la résolution des images

**Export en images :**
- Une image = une page du PDF
- La résolution est appliquée uniformément à toutes les pages

**Images vers PDF :**
- Les images sont redimensionnées pour tenir sur la page (sans déformation)
- L'ordre des images dépend du tri du système de fichiers

**Filigrane :**
- Le texte est appliqué en diagonale (45°) au centre de la page
- L'opacité affecte le filigrane et non le contenu du PDF

**Prévisualisation :**
- Les rotations temporaires ne sont pas automatiquement sauvegardées
- L'utilisateur doit explicitement cliquer "Enregistrer" pour conserver les rotations

### Limitations liées à l'interface

- L'interface est en anglais ou dans la langue sélectionnée (pas de mélange de langues)
- La fenêtre principale ne peut pas être redimensionnée au-dessous d'une certaine taille
- Le drag-and-drop n'est supporté que dans les listes spécifiques (Fusion, Images vers PDF)

---

## Glossaire

| Terme | Définition |
|-------|-----------|
| **PDF** | Portable Document Format - Format de document universellement reconnu |
| **Filigrane** | Texte ou motif de fond semi-transparent appliqué sur un document |
| **DPI** | Dots Per Inch - Mesure de résolution des images |
| **Opacité** | Degré de transparence (0 = transparent, 1 = opaque) |
| **Plage de pages** | Spécification d'un ensemble de pages (e.g., "1,3-5,10") |
| **Compression** | Réduction de la taille d'un fichier en supprimant les données redondantes |
| **A4/A3** | Formats de page standard : A4 (210×297 mm), A3 (297×420 mm) |
| **Rotation** | Tournage d'une page de 90°, 180° ou 270° |
| **Aperçu** | Affichage d'une prévisualisation avant d'appliquer une action |

---

**Fin de la spécification fonctionnelle**
