import hashlib
from io import BytesIO

import pytest
from pypdf import PdfWriter

from scientia.acquisition.candidates import (
    list_candidates,
    refresh_availability,
    save_candidates,
)
from scientia.acquisition.download import (
    DOWNLOAD_DIR,
    DownloadRefusedError,
    download_candidate,
)
from scientia.core.config import AppConfig
from scientia.core.database import connect
from scientia.core.offline import OfflinePolicy
from scientia.core.permissions import (
    PermissionDenied,
    create_permissions,
)
from scientia.web.fetch import FetchRefusedError
from scientia.web.openalex import Candidate

PERMS = create_permissions("web:fetch", "acquisition:download", "acquisition:suggest")
URL = "https://repo.example.org/a.pdf"
DOMAINS = ["repo.example.org"]


class _Headers:
    def __init__(self, content_type):
        self._content_type = content_type

    def get_content_type(self):
        return self._content_type

    def get_content_charset(self):
        return None


class _Response:
    def __init__(self, url, content_type, body):
        self._url = url
        self.headers = _Headers(content_type)
        self._body = body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def geturl(self):
        return self._url

    def read(self, size=-1):
        return self._body if size < 0 else self._body[:size]


class _Opener:
    def __init__(self, response):
        self._response = response
        self.requested = []

    def open(self, request, data=None, timeout=None):
        self.requested.append(request.full_url)
        return self._response


def _pdf_bytes(pages=2):
    writer = PdfWriter()
    for _ in range(pages):
        writer.add_blank_page(width=72, height=72)
    buffer = BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def _candidate(**overrides):
    values = {
        "openalex_id": "https://openalex.org/W1",
        "title": "Open Paper",
        "authors": ("Auteur Un",),
        "year": 2020,
        "work_type": "article",
        "doi": "https://doi.org/10.1/open",
        "citations": 10,
        "oa_status": "green",
        "license": None,
        "version": "acceptedVersion",
        "pdf_url": URL,
        "landing_url": None,
    }
    values.update(overrides)
    return Candidate(**values)


def _ready(tmp_path, **overrides):
    config = AppConfig(data_dir=tmp_path, offline_only=False)
    save_candidates([_candidate(**overrides)], config, PERMS)
    refresh_availability(config, PERMS)
    return config


def _opener(body, content_type="application/pdf"):
    return _Opener(_Response(URL, content_type, body))


def _download(config, opener, domains=DOMAINS, permissions=PERMS, **kwargs):
    return download_candidate(
        1,
        domains,
        permissions,
        OfflinePolicy(offline_only=False),
        config,
        opener=opener,
        **kwargs,
    )


def _status(config):
    return list_candidates(config=config)[0].status


def test_download_stores_pdf_and_records_metadata(tmp_path):
    config = _ready(tmp_path)
    content = _pdf_bytes(2)
    opener = _opener(content)

    result = _download(config, opener)

    assert result.page_count == 2
    assert result.size_bytes == len(content)
    assert result.sha256 == hashlib.sha256(content).hexdigest()
    assert result.path.read_bytes() == content
    assert result.path.parent == tmp_path / DOWNLOAD_DIR
    assert opener.requested == [URL]
    assert _status(config) == "téléchargé"


def test_download_refuses_content_without_pdf_signature(tmp_path):
    config = _ready(tmp_path)

    with pytest.raises(DownloadRefusedError, match="pas un PDF"):
        _download(config, _opener(b"<html>login</html>"))

    assert _status(config) == "ouvert disponible"


def test_download_refuses_unreadable_pdf(tmp_path):
    config = _ready(tmp_path)

    with pytest.raises(DownloadRefusedError, match="illisible"):
        _download(config, _opener(b"%PDF-1.4\nnot a real pdf"))

    assert _status(config) == "ouvert disponible"


def test_download_refuses_html_content_type(tmp_path):
    config = _ready(tmp_path)

    with pytest.raises(FetchRefusedError):
        _download(config, _opener(_pdf_bytes(), "text/html"))


def test_download_refuses_unknown_candidate(tmp_path):
    config = AppConfig(data_dir=tmp_path, offline_only=False)

    with pytest.raises(DownloadRefusedError, match="introuvable"):
        _download(config, _opener(_pdf_bytes()))


def test_download_refuses_candidate_without_open_status(tmp_path):
    config = _ready(tmp_path, pdf_url=None)

    with pytest.raises(DownloadRefusedError, match="Statut"):
        _download(config, _opener(_pdf_bytes()))


def test_download_refuses_unapproved_domain(tmp_path):
    config = _ready(tmp_path)

    with pytest.raises(FetchRefusedError):
        _download(config, _opener(_pdf_bytes()), domains=["other.example.org"])


def test_download_refuses_oversized_file(tmp_path):
    config = _ready(tmp_path)

    with pytest.raises(FetchRefusedError):
        _download(config, _opener(_pdf_bytes()), max_bytes=10)


def test_download_refuses_document_already_in_library(tmp_path):
    config = _ready(tmp_path)
    content = _pdf_bytes()
    connection = connect(config)
    connection.execute(
        "INSERT INTO documents (title, file_path, file_hash, file_type) "
        "VALUES (?, ?, ?, ?)",
        ("Open Paper", "/tmp/x.pdf", hashlib.sha256(content).hexdigest(), "pdf"),
    )
    connection.commit()
    connection.close()

    with pytest.raises(DownloadRefusedError, match="déjà dans la bibliothèque"):
        _download(config, _opener(content))

    assert _status(config) == "ouvert disponible"


def test_download_requires_both_permissions(tmp_path):
    config = _ready(tmp_path)

    with pytest.raises(PermissionDenied):
        _download(config, _opener(_pdf_bytes()), permissions=create_permissions("web:fetch"))
    with pytest.raises(PermissionDenied):
        _download(
            config,
            _opener(_pdf_bytes()),
            permissions=create_permissions("acquisition:download"),
        )
