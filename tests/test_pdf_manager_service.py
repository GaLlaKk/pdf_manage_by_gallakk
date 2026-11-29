# ============================================================
# Tests for PDF splitting and generated file naming - GaLlaKk
# Tests de découpage des PDF et de nommage des fichiers générés - GaLlaKk
# ============================================================
import os
import string

import pymupdf
import pytest
from PIL import Image
from pypdf import PdfWriter

from pdf_manager_service import (
    _parse_page_selection,
    compress_pdf,
    convert_images_to_pdf,
    export_pdf_to_images,
    merge_pdfs,
    rotate_pdf_pages,
    split_pdf_pages,
)
from pdf_manager_translations import LANG_ORDER, TRANSLATIONS


def _create_pdf(path, page_count):
    """Create a test PDF with the requested number of pages.

    Crée un PDF de test contenant le nombre de pages demandé.
    """
    writer = PdfWriter()
    for _ in range(page_count):
        writer.add_blank_page(width=100, height=200)
    with open(path, "wb") as fh:
        writer.write(fh)
    writer.close()


def _create_image_pdf(path):
    """Create a test PDF containing a high-resolution image.

    Crée un PDF de test contenant une image haute résolution.
    """
    document = pymupdf.open()
    page = document.new_page(width=200, height=200)
    pixmap = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 600, 600), 0)
    pixmap.samples_mv[:] = bytes((index * 73 + 19) % 256 for index in range(len(pixmap.samples_mv)))
    page.insert_image(page.rect, pixmap=pixmap)
    page.insert_text((20, 30), "Compression test")
    document.save(path)
    document.close()


def _create_image(path, size, color):
    image = Image.new("RGB", size=size, color=color)
    image.save(path)


def test_split_pdf_pages_names_for_single_digit_count(tmp_path):
    """Check that page numbers are not zero-padded for PDFs with fewer than ten pages.

    Vérifie que les pages d'un PDF de moins de dix pages ne sont pas complétées par zéro.
    """
    source = tmp_path / "rapport.pdf"
    _create_pdf(source, 9)

    output_dir = tmp_path / "sortie"
    created = split_pdf_pages(str(source), output_dir=str(output_dir))

    assert created == [
        str(output_dir / "rapport_1.pdf"),
        str(output_dir / "rapport_2.pdf"),
        str(output_dir / "rapport_3.pdf"),
        str(output_dir / "rapport_4.pdf"),
        str(output_dir / "rapport_5.pdf"),
        str(output_dir / "rapport_6.pdf"),
        str(output_dir / "rapport_7.pdf"),
        str(output_dir / "rapport_8.pdf"),
        str(output_dir / "rapport_9.pdf"),
    ]
    assert all(os.path.isfile(path) for path in created)


def test_compress_pdf_lossless_preserves_source_and_pages(tmp_path):
    """Check lossless compression creates a separate, readable PDF.

    Vérifie que la compression sans perte crée un PDF distinct et lisible.
    """
    source = tmp_path / "source.pdf"
    _create_pdf(source, 2)
    original_bytes = source.read_bytes()
    output = tmp_path / "compressed.pdf"

    assert compress_pdf(str(source), str(output), mode="lossless") == str(output)
    assert source.read_bytes() == original_bytes
    with pymupdf.open(output) as document:
        assert document.page_count == 2


def test_compress_pdf_balanced_reduces_high_resolution_image(tmp_path):
    """Check balanced compression reduces a high-resolution image PDF.

    Vérifie que la compression équilibrée réduit un PDF avec une image haute résolution.
    """
    source = tmp_path / "image.pdf"
    _create_image_pdf(source)
    output = tmp_path / "image_compressed.pdf"

    compress_pdf(str(source), str(output), mode="balanced")

    assert output.stat().st_size < source.stat().st_size
    with pymupdf.open(output) as document:
        assert document.page_count == 1


def test_compress_pdf_rejects_overwriting_source(tmp_path):
    """Check compression refuses to overwrite the source PDF.

    Vérifie que la compression refuse d'écraser le PDF source.
    """
    source = tmp_path / "source.pdf"
    _create_pdf(source, 1)
    original_bytes = source.read_bytes()

    with pytest.raises(ValueError, match="different from the source"):
        compress_pdf(str(source), str(source))

    assert source.read_bytes() == original_bytes


def test_compress_pdf_rejects_unknown_mode(tmp_path):
    """Check compression rejects unknown modes.

    Vérifie que la compression refuse les modes inconnus.
    """
    source = tmp_path / "source.pdf"
    _create_pdf(source, 1)

    with pytest.raises(ValueError, match="Unsupported compression mode"):
        compress_pdf(str(source), str(tmp_path / "output.pdf"), mode="unknown")


def test_rotate_pdf_pages_saves_rotated_copy_without_changing_source(tmp_path):
    """Rotate selected pages while keeping the original PDF untouched."""
    source = tmp_path / "source.pdf"
    _create_pdf(source, 2)
    original_bytes = source.read_bytes()
    output = tmp_path / "rotated.pdf"

    assert rotate_pdf_pages(str(source), str(output), {0: 90}) == str(output)
    assert source.read_bytes() == original_bytes
    with pymupdf.open(output) as document:
        assert document.page_count == 2
        assert document[0].rotation == 90
        assert document[1].rotation == 0


def test_merge_pdfs_applies_preview_rotations(tmp_path):
    """Apply page-specific preview rotations when merging PDFs."""
    first_source = tmp_path / "first.pdf"
    second_source = tmp_path / "second.pdf"
    _create_pdf(first_source, 1)
    _create_pdf(second_source, 2)
    output = tmp_path / "merged.pdf"

    merge_pdfs(
        [str(first_source), str(second_source)],
        str(output),
        page_rotations={str(second_source): {1: 270}},
    )

    with pymupdf.open(output) as document:
        assert document.page_count == 3
        assert [page.rotation for page in document] == [0, 0, 270]


def test_merge_pdfs_supports_aes_encrypted_input(tmp_path):
    """Merge an AES-encrypted PDF with the empty user password."""
    source = tmp_path / "encrypted.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=100, height=200)
    writer.encrypt(user_password="", owner_password="owner", algorithm="AES-256")
    with source.open("wb") as output_file:
        writer.write(output_file)
    writer.close()

    output = tmp_path / "merged.pdf"
    merge_pdfs([str(source)], str(output))

    with pymupdf.open(output) as document:
        assert document.page_count == 1


def test_all_languages_have_matching_translation_keys_and_placeholders():
    """Check every language has complete strings with matching format placeholders.

    Vérifie que chaque langue contient toutes les chaînes et les mêmes paramètres.
    """
    expected_keys = set(TRANSLATIONS["fr"])
    formatter = string.Formatter()

    assert set(TRANSLATIONS) == set(LANG_ORDER)
    for language in LANG_ORDER:
        assert set(TRANSLATIONS[language]) == expected_keys
        for key in expected_keys:
            expected_fields = {
                field_name
                for _, field_name, _, _ in formatter.parse(TRANSLATIONS["fr"][key])
                if field_name
            }
            actual_fields = {
                field_name
                for _, field_name, _, _ in formatter.parse(TRANSLATIONS[language][key])
                if field_name
            }
            assert actual_fields == expected_fields, f"{language}.{key}"


def test_split_pdf_pages_names_for_double_digit_count(tmp_path):
    """Check that page numbers are zero-padded for PDFs with ten or more pages.

    Vérifie que les numéros sont complétés par zéro lorsque le PDF a dix pages ou plus.
    """
    source = tmp_path / "rapport.pdf"
    _create_pdf(source, 10)

    output_dir = tmp_path / "sortie"
    created = split_pdf_pages(str(source), output_dir=str(output_dir))

    assert created == [
        str(output_dir / "rapport_01.pdf"),
        str(output_dir / "rapport_02.pdf"),
        str(output_dir / "rapport_03.pdf"),
        str(output_dir / "rapport_04.pdf"),
        str(output_dir / "rapport_05.pdf"),
        str(output_dir / "rapport_06.pdf"),
        str(output_dir / "rapport_07.pdf"),
        str(output_dir / "rapport_08.pdf"),
        str(output_dir / "rapport_09.pdf"),
        str(output_dir / "rapport_10.pdf"),
    ]
    assert all(os.path.isfile(path) for path in created)


def test_parse_page_selection_supports_ranges_and_separators():
    assert _parse_page_selection("1,4;7-9,2,8", 10) == [0, 1, 3, 6, 7, 8]


def test_parse_page_selection_rejects_out_of_range_pages():
    with pytest.raises(ValueError, match="out of range"):
        _parse_page_selection("1,12", 10)


def test_export_pdf_to_images_exports_selected_pages(tmp_path):
    source = tmp_path / "source.pdf"
    _create_pdf(source, 4)
    original_bytes = source.read_bytes()
    output_dir = tmp_path / "images"

    created = export_pdf_to_images(
        str(source),
        output_dir=str(output_dir),
        output_name="invoice",
        image_format="jpg",
        compression_level="high",
        page_selection="1,3-4",
    )

    assert [os.path.basename(path) for path in created] == [
        "invoice_1.jpeg",
        "invoice_3.jpeg",
        "invoice_4.jpeg",
    ]
    assert all(os.path.isfile(path) for path in created)
    assert source.read_bytes() == original_bytes


def test_convert_images_to_pdf_supports_auto_orientation(tmp_path):
    first_image = tmp_path / "landscape.png"
    second_image = tmp_path / "portrait.png"
    _create_image(first_image, size=(1200, 800), color=(255, 0, 0))
    _create_image(second_image, size=(800, 1200), color=(0, 0, 255))
    output = tmp_path / "images.pdf"

    assert convert_images_to_pdf(
        [str(first_image), str(second_image)],
        str(output),
        page_format="a4",
        orientation="auto",
    ) == str(output)
    with pymupdf.open(output) as document:
        assert document.page_count == 2
        assert document[0].rect.width > document[0].rect.height
        assert document[1].rect.height > document[1].rect.width


def test_convert_images_to_pdf_rejects_invalid_page_format(tmp_path):
    source = tmp_path / "image.png"
    _create_image(source, size=(600, 600), color=(10, 20, 30))

    with pytest.raises(ValueError, match="Unsupported page format"):
        convert_images_to_pdf([str(source)], str(tmp_path / "out.pdf"), page_format="letter")
