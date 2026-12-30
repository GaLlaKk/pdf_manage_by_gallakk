# ============================================================
# PDF processing service - GaLlaKk
# Service métier PDF - GaLlaKk
# PDF merging, splitting, and validation logic
# Logique de fusion, découpe et validation des fichiers PDF
# ============================================================

import os
import re
import tempfile

import pymupdf
from PIL import Image
from pypdf import PdfReader, PdfWriter


def _format_page_number(page_number, total_pages):
    """Format a page number based on the total number of pages.

    Calcule le format de numérotation selon le nombre total de pages.
    """
    if total_pages <= 0:
        return str(page_number)
    width = len(str(total_pages))
    return str(page_number).zfill(width)


def split_pdf_pages(pdf_file, output_dir=None):
    """Split a PDF into one file per page, named {filename}_{number}.pdf.

    Découpe un PDF en un fichier par page avec un nom de type {nomfichier}_{numero}.pdf.
    """
    if not is_pdf_file(pdf_file):
        raise ValueError(f"Le fichier PDF est introuvable ou invalide : {pdf_file}")

    input_path = os.path.abspath(pdf_file)
    destination_dir = os.path.abspath(output_dir) if output_dir else os.path.dirname(input_path)
    os.makedirs(destination_dir, exist_ok=True)

    with open(input_path, "rb") as source_file:
        reader = PdfReader(source_file)
        if len(reader.pages) == 0:
            raise ValueError(f"Le PDF est vide : {input_path}")

        base_name = os.path.splitext(os.path.basename(input_path))[0]
        created_files = []

        for page_number, page in enumerate(reader.pages, start=1):
            writer = PdfWriter()
            writer.add_page(page)
            output_path = os.path.join(destination_dir, f"{base_name}_{_format_page_number(page_number, len(reader.pages))}.pdf")
            with open(output_path, "wb") as output_file:
                writer.write(output_file)
            writer.close()
            created_files.append(output_path)

        return created_files


def merge_pdfs(pdf_files, output_path, page_rotations=None):
    """Merge PDF files in the order they were selected.

    Fusionne plusieurs fichiers PDF dans l'ordre de sélection.
    """
    if not pdf_files:
        raise ValueError("Aucun fichier PDF sélectionné.")

    output_path = os.path.abspath(output_path)
    output_dir = os.path.dirname(output_path) or os.getcwd()
    if not os.path.isdir(output_dir):
        os.makedirs(output_dir, exist_ok=True)

    writer = PdfWriter()
    try:
        for pdf_file in pdf_files:
            if not os.path.isfile(pdf_file):
                raise FileNotFoundError(f"Fichier introuvable : {pdf_file}")
            first_page_index = len(writer.pages)
            writer.append(pdf_file)
            _apply_page_rotations(
                writer,
                first_page_index,
                (page_rotations or {}).get(pdf_file, {}),
            )

        writer.write(output_path)
    finally:
        writer.close()


def _apply_page_rotations(writer, first_page_index, page_rotations):
    """Apply preview rotation deltas to pages in a PDF writer."""
    for page_index, rotation in page_rotations.items():
        if not isinstance(page_index, int) or isinstance(page_index, bool) or page_index < 0:
            raise ValueError(f"Invalid PDF page index: {page_index}")
        if page_index >= len(writer.pages) - first_page_index:
            raise ValueError(f"PDF page index out of range: {page_index}")
        if not isinstance(rotation, int) or isinstance(rotation, bool) or rotation not in {0, 90, 180, 270}:
            raise ValueError(f"Invalid page rotation: {rotation}")
        if rotation:
            writer.pages[first_page_index + page_index].rotate(rotation)


def rotate_pdf_pages(pdf_file, output_path, page_rotations):
    """Save a rotated copy of a PDF without modifying the source file."""
    if not is_pdf_file(pdf_file):
        raise ValueError(f"The PDF file is missing or invalid: {pdf_file}")
    if not isinstance(output_path, str) or not output_path.lower().endswith(".pdf"):
        raise ValueError("The output path must have a .pdf extension.")

    input_path = os.path.abspath(pdf_file)
    destination_path = os.path.abspath(output_path)
    if os.path.normcase(input_path) == os.path.normcase(destination_path):
        raise ValueError("The output file must be different from the source file.")

    output_dir = os.path.dirname(destination_path) or os.getcwd()
    os.makedirs(output_dir, exist_ok=True)
    temporary_fd, temporary_path = tempfile.mkstemp(
        prefix=".pdf-rotate-",
        suffix=".pdf",
        dir=output_dir,
    )
    os.close(temporary_fd)

    writer = PdfWriter()
    try:
        writer.append(input_path)
        _apply_page_rotations(writer, 0, page_rotations)
        with open(temporary_path, "wb") as output_file:
            writer.write(output_file)
        os.replace(temporary_path, destination_path)
    finally:
        try:
            writer.close()
        finally:
            if os.path.exists(temporary_path):
                os.remove(temporary_path)

    return destination_path


def compress_pdf(pdf_file, output_path, mode="lossless"):
    """Compress a PDF without changing its source file.

    Compresse un PDF sans modifier le fichier source.
    """
    if mode not in {"lossless", "balanced"}:
        raise ValueError(f"Unsupported compression mode: {mode}")
    if not is_pdf_file(pdf_file):
        raise ValueError(f"The PDF file is missing or invalid: {pdf_file}")
    if not isinstance(output_path, str) or not output_path.lower().endswith(".pdf"):
        raise ValueError("The output path must have a .pdf extension.")

    input_path = os.path.abspath(pdf_file)
    destination_path = os.path.abspath(output_path)
    if os.path.normcase(input_path) == os.path.normcase(destination_path):
        raise ValueError("The output file must be different from the source file.")

    output_dir = os.path.dirname(destination_path)
    os.makedirs(output_dir, exist_ok=True)
    temporary_fd, temporary_path = tempfile.mkstemp(
        prefix=".pdf-compress-",
        suffix=".pdf",
        dir=output_dir,
    )
    os.close(temporary_fd)

    try:
        with pymupdf.open(input_path) as document:
            if mode == "balanced":
                document.rewrite_images(
                    dpi_threshold=200,
                    dpi_target=150,
                    quality=65,
                    lossy=True,
                    lossless=True,
                    bitonal=False,
                )
            document.save(
                temporary_path,
                garbage=4,
                clean=True,
                deflate=True,
                deflate_images=True,
                deflate_fonts=True,
            )
        os.replace(temporary_path, destination_path)
    finally:
        if os.path.exists(temporary_path):
            os.remove(temporary_path)

    return destination_path


def _parse_page_selection(page_selection, total_pages):
    """Return sorted zero-based page indexes for a textual selection."""
    if total_pages <= 0:
        raise ValueError("The PDF is empty.")
    if page_selection is None:
        return list(range(total_pages))

    selection = str(page_selection).strip()
    if not selection:
        return list(range(total_pages))

    indexes = set()
    for token in re.split(r"[;,]", selection):
        token = token.strip()
        if not token:
            continue
        if "-" in token:
            bounds = token.split("-", 1)
            if len(bounds) != 2:
                raise ValueError(f"Invalid page range: {token}")
            start_text, end_text = bounds[0].strip(), bounds[1].strip()
            if not start_text.isdigit() or not end_text.isdigit():
                raise ValueError(f"Invalid page range: {token}")
            start_page = int(start_text)
            end_page = int(end_text)
            if start_page <= 0 or end_page <= 0 or end_page < start_page:
                raise ValueError(f"Invalid page range: {token}")
            for page_number in range(start_page, end_page + 1):
                if page_number > total_pages:
                    raise ValueError(
                        f"Page {page_number} is out of range (1-{total_pages})."
                    )
                indexes.add(page_number - 1)
            continue

        if not token.isdigit():
            raise ValueError(f"Invalid page number: {token}")
        page_number = int(token)
        if page_number <= 0 or page_number > total_pages:
            raise ValueError(f"Page {page_number} is out of range (1-{total_pages}).")
        indexes.add(page_number - 1)

    if not indexes:
        return list(range(total_pages))
    return sorted(indexes)


def export_pdf_to_images(
    pdf_file,
    output_dir,
    output_name,
    image_format="png",
    compression_level="balanced",
    page_selection=None,
):
    """Export selected pages from a PDF as images."""
    if not is_pdf_file(pdf_file):
        raise ValueError(f"The PDF file is missing or invalid: {pdf_file}")
    if not isinstance(output_name, str) or not output_name.strip():
        raise ValueError("The output image name is required.")

    format_name = str(image_format).strip().lower()
    if format_name == "jpg":
        format_name = "jpeg"
    if format_name not in {"png", "jpeg", "webp"}:
        raise ValueError(f"Unsupported output format: {image_format}")

    level_name = str(compression_level).strip().lower()
    if level_name not in {"low", "balanced", "high"}:
        raise ValueError(f"Unsupported compression level: {compression_level}")

    source_path = os.path.abspath(pdf_file)
    destination_dir = os.path.abspath(output_dir) if output_dir else os.path.dirname(source_path)
    os.makedirs(destination_dir, exist_ok=True)

    with pymupdf.open(source_path) as document:
        selected_indexes = _parse_page_selection(page_selection, document.page_count)
        total_digits = len(str(document.page_count))
        created_files = []

        for page_index in selected_indexes:
            page = document[page_index]
            pixmap = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False)
            image_mode = "RGB" if pixmap.n < 4 else "RGBA"
            image = pymupdf.Pixmap(pymupdf.csRGB, pixmap) if pixmap.n > 4 else pixmap
            try:
                pil_image = image.pil_image()
            finally:
                if image is not pixmap:
                    image = None

            file_name = f"{output_name}_{str(page_index + 1).zfill(total_digits)}.{format_name}"
            output_path = os.path.join(destination_dir, file_name)

            save_kwargs = {}
            if format_name == "png":
                save_kwargs["optimize"] = True
                save_kwargs["compress_level"] = {"low": 1, "balanced": 6, "high": 9}[level_name]
            elif format_name == "jpeg":
                if image_mode == "RGBA":
                    pil_image = pil_image.convert("RGB")
                save_kwargs["optimize"] = True
                save_kwargs["quality"] = {"low": 92, "balanced": 82, "high": 70}[level_name]
            elif format_name == "webp":
                save_kwargs["method"] = 6
                save_kwargs["quality"] = {"low": 92, "balanced": 82, "high": 70}[level_name]

            pil_image.save(output_path, format=format_name.upper(), **save_kwargs)
            created_files.append(output_path)

    return created_files


_PAGE_SIZES = {
    "a4": (595, 842),
    "a3": (842, 1191),
}


def _resolve_page_size(page_format, orientation, image_width, image_height):
    format_name = str(page_format).strip().lower()
    if format_name not in _PAGE_SIZES:
        raise ValueError(f"Unsupported page format: {page_format}")

    orientation_name = str(orientation).strip().lower()
    if orientation_name not in {"portrait", "landscape", "auto"}:
        raise ValueError(f"Unsupported page orientation: {orientation}")

    if orientation_name == "auto":
        orientation_name = "landscape" if image_width > image_height else "portrait"

    page_width, page_height = _PAGE_SIZES[format_name]
    if orientation_name == "landscape":
        page_width, page_height = page_height, page_width
    return page_width, page_height


def convert_images_to_pdf(
    image_files,
    output_path,
    page_format="a4",
    orientation="auto",
):
    """Create a PDF from ordered image files."""
    if not image_files:
        raise ValueError("No image files selected.")
    if not isinstance(output_path, str) or not output_path.lower().endswith(".pdf"):
        raise ValueError("The output path must have a .pdf extension.")

    normalized_images = []
    for image_path in image_files:
        if not is_image_file(image_path):
            raise ValueError(f"The image file is missing or invalid: {image_path}")
        normalized_images.append(os.path.abspath(image_path))

    destination_path = os.path.abspath(output_path)
    output_dir = os.path.dirname(destination_path)
    os.makedirs(output_dir, exist_ok=True)
    temporary_fd, temporary_path = tempfile.mkstemp(
        prefix=".pdf-images-",
        suffix=".pdf",
        dir=output_dir,
    )
    os.close(temporary_fd)

    document = pymupdf.open()
    try:
        for image_path in normalized_images:
            with Image.open(image_path) as image:
                page_width, page_height = _resolve_page_size(
                    page_format,
                    orientation,
                    image.width,
                    image.height,
                )
            page = document.new_page(width=page_width, height=page_height)
            image_rect = pymupdf.Rect(0, 0, page_width, page_height)
            page.insert_image(image_rect, filename=image_path, keep_proportion=True)

        document.save(temporary_path)
        os.replace(temporary_path, destination_path)
    finally:
        document.close()
        if os.path.exists(temporary_path):
            os.remove(temporary_path)

    return destination_path


def is_pdf_file(path):
    """Return whether the path points to an existing PDF file.

    Retourne True si le chemin correspond à un fichier PDF.
    """
    return isinstance(path, str) and path.lower().endswith(".pdf") and os.path.isfile(path)


def is_image_file(path):
    """Return whether the path points to an existing supported image file."""
    if not isinstance(path, str) or not os.path.isfile(path):
        return False
    _, extension = os.path.splitext(path)
    return extension.lower() in {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}


def add_watermark_to_pdf(pdf_file, output_path, watermark_text, opacity=0.3, page_selection=None):
    """Add a text watermark to selected pages of a PDF.

    Ajoute un filigrane texte aux pages sélectionnées d'un PDF.
    """
    if not is_pdf_file(pdf_file):
        raise ValueError(f"The PDF file is missing or invalid: {pdf_file}")
    if not isinstance(output_path, str) or not output_path.lower().endswith(".pdf"):
        raise ValueError("The output path must have a .pdf extension.")
    if not isinstance(watermark_text, str) or not watermark_text.strip():
        raise ValueError("Watermark text is required.")
    if not (0 <= opacity <= 1):
        raise ValueError("Opacity must be between 0 and 1.")

    input_path = os.path.abspath(pdf_file)
    destination_path = os.path.abspath(output_path)
    if os.path.normcase(input_path) == os.path.normcase(destination_path):
        raise ValueError("The output file must be different from the source file.")

    output_dir = os.path.dirname(destination_path) or os.getcwd()
    os.makedirs(output_dir, exist_ok=True)
    temporary_fd, temporary_path = tempfile.mkstemp(
        prefix=".pdf-watermark-",
        suffix=".pdf",
        dir=output_dir,
    )
    os.close(temporary_fd)

    try:
        with pymupdf.open(input_path) as document:
            selected_indexes = _parse_page_selection(page_selection, document.page_count)

            for page_index in selected_indexes:
                page = document[page_index]
                # Calculate watermark position and size (diagonal, centered)
                page_width = page.rect.width
                page_height = page.rect.height
                font_size = min(page_width, page_height) / 8
                
                # Calculate center position
                center_x = page_width / 2
                center_y = page_height / 2
                
                # Insert watermark text with rotation (45 degrees)
                # Use draw() to add the watermark
                shape = page.new_shape()
                shape.insert_textbox(
                    pymupdf.Rect(center_x - 200, center_y - 50, center_x + 200, center_y + 50),
                    watermark_text,
                    fontsize=font_size,
                    color=(0.5, 0.5, 0.5),
                    align=pymupdf.TEXT_ALIGN_CENTER,
                )
                shape.commit(opacity=opacity)

        document.save(temporary_path)
        os.replace(temporary_path, destination_path)
    finally:
        try:
            document.close()
        finally:
            if os.path.exists(temporary_path):
                os.remove(temporary_path)

    return destination_path
