import pytest
from unittest.mock import MagicMock, patch

from gmina_sync.transport.parse import parse_cell, parse_pdf

file = "tests/samples/1.-Czestochowa-Pilsudskiego.pdf"
emptyfile = "tests/samples/empty.pdf"


@pytest.mark.parametrize("text", [
    "Przystanek: Częstochowa Piłsudskiego",
    "Kierunek: Rędziny",
])
def test_parse_pdf_missing_metadata(text):
    page = MagicMock()
    page.extract_text.return_value = text
    page.extract_tables.return_value = [
        [["5", "05", "10", "15", "20"]]
    ]

    pdf = MagicMock()
    pdf.pages = [page]

    with patch("gmina_sync.transport.parse.pdfplumber.open") as mock_open:
        mock_open.return_value.__enter__.return_value = pdf

        with pytest.raises(ValueError):
            parse_pdf("fake.pdf")


def test_parse_pdf_returns_departures():
    rows = parse_pdf(file)
    assert len(rows) > 0
    assert set(rows[0]) == {"stop", "direction", "day_type", "time", "code"}


def test_parse_pdf_file_not_found():
    with pytest.raises(FileNotFoundError):
        parse_pdf("nonexistent.pdf")


def test_parse_pdf_empty_page():
    with pytest.raises(ValueError):
        parse_pdf(emptyfile)


def test_parse_pdf_without_pages():
    pdf = MagicMock()
    pdf.pages = []
    with patch("gmina_sync.transport.parse.pdfplumber.open") as mock_open:
        mock_open.return_value.__enter__.return_value = pdf

        with pytest.raises(ValueError, match="PDF contains no pages"):
            parse_pdf("nonexistent.pdf")


@pytest.mark.parametrize("row", [
    (["5", "10", "15", "25"]),
    (["5", "10", "15", "25", "35", "45"]),
])
def test_parse_pdf_invalid_row_length(row):
    page = MagicMock()
    page.extract_text.return_value = (
        "Przystanek: Częstochowa Piłsudskiego\n"
        "Kierunek: Rędziny")
    page.extract_tables.return_value = [row]

    pdf = MagicMock()
    pdf.pages = [page]

    with patch("gmina_sync.transport.parse.pdfplumber.open") as mock_open:
        mock_open.return_value.__enter__.return_value = pdf
        with pytest.raises(ValueError):
            parse_pdf("nonexistent.pdf")


def test_parse_cell_with_codes():
    assert parse_cell("05 RL 32 45") == [("05", "RL"), ("32", ""), ("45", "")]


def test_parse_cell_multiline():
    assert parse_cell("05\n32") == [("05", ""), ("32", "")]


def test_parse_cell_empty():
    assert parse_cell("") == []


def test_parse_cell_none():
    with pytest.raises(AttributeError):
        parse_cell(None)


def test_parse_cell_without_minutes():
    assert parse_cell("RL*") == []


def test_parse_cell_star_variant():
    assert parse_cell("10 RL*") == [("10", "RL*")]
