import pytest

from scientia.core.config import AppConfig
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.library.documents import import_document
from scientia.validation.claims import flag_unverified_claim, list_claims


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


@pytest.fixture
def document(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    return import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )


def test_flag_unverified_claim_stores_claim(config, document):
    claim = flag_unverified_claim(
        document.id,
        "L'eau bout à 100 degrés Celsius au niveau de la mer.",
        config=config,
        permissions=create_permissions("validation:write"),
    )

    assert claim.id == 1
    assert claim.document_id == document.id
    assert claim.status == "non_verifie"


def test_flag_unverified_claim_rejects_empty_claim(config, document):
    with pytest.raises(ValueError):
        flag_unverified_claim(
            document.id,
            "   ",
            config=config,
            permissions=create_permissions("validation:write"),
        )


def test_list_claims_filters_by_status(config, document):
    permissions = create_permissions("validation:write")

    flag_unverified_claim(
        document.id,
        "Premiere affirmation.",
        config=config,
        permissions=permissions,
    )

    claims = list_claims(config, status="non_verifie")

    assert len(claims) == 1
    assert claims[0].status == "non_verifie"


def test_flag_unverified_claim_requires_existing_document(config):
    with pytest.raises(ValueError):
        flag_unverified_claim(
            999,
            "Affirmation",
            config=config,
            permissions=create_permissions("validation:write"),
        )


def test_flag_unverified_claim_requires_permission(config, document):
    with pytest.raises(PermissionDenied):
        flag_unverified_claim(
            document.id,
            "Affirmation",
            config=config,
        )
