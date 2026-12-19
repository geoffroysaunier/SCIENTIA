from scientia.ingest.headers import strip_running_headers


def test_removes_alternating_headers_with_page_numbers():
    bodies = [
        "Premier paragraphe sur la chaleur.",
        "Deuxieme paragraphe sur le travail.",
        "Troisieme paragraphe sur l'entropie.",
        "Quatrieme paragraphe sur les fluctuations.",
        "Cinquieme paragraphe sur l'information.",
        "Sixieme paragraphe sur les moteurs.",
    ]
    pages = []

    for offset, body in enumerate(bodies):
        number = 10 + offset
        if number % 2 == 0:
            header = f"{number} CHAPTER 1. THE PRINCIPLES OF THERMODYNAMICS"
        else:
            header = f"1.{number}. THE ADVENT OF STOCHASTIC THERMODYNAMICS {number}"
        pages.append(f"{header}\n{body}")

    assert strip_running_headers(pages) == bodies


def test_removes_uppercase_header_even_on_short_document():
    pages = ["1.2. WORK AND HEAT 13\nTexte un.", "Texte deux."]

    assert strip_running_headers(pages) == ["Texte un.", "Texte deux."]


def test_keeps_mixed_case_first_line_ending_with_number():
    pages = ["The value is 42\nSuite du texte."]

    assert strip_running_headers(pages) == pages


def test_removes_bare_page_numbers_at_page_end():
    pages = ["Texte un.\n10", "Texte deux.\nIV", "Texte trois.\n(1.45)"]

    assert strip_running_headers(pages) == ["Texte un.", "Texte deux.", "Texte trois.\n(1.45)"]


def test_removes_repeated_running_title_on_long_documents():
    pages = [f"Quantum Thermodynamics Notes\nCorps {number}" for number in range(5)]

    assert strip_running_headers(pages) == [f"Corps {number}" for number in range(5)]


def test_keeps_repeated_title_when_document_is_short():
    pages = [f"Quantum Thermodynamics Notes\nCorps {number}" for number in range(4)]

    assert strip_running_headers(pages) == pages


def test_keeps_short_common_words_at_page_start():
    pages = [f"where\nCorps {number}" for number in range(6)]

    assert strip_running_headers(pages) == pages


def test_handles_blank_pages_and_empty_documents():
    assert strip_running_headers([]) == []
    assert strip_running_headers(["", "  \n "]) == ["", "  \n "]
