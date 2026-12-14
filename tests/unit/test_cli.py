import pytest

from scientia.chat.conversations import (
    add_chat_message,
)
from scientia.cli.main import build_parser, main
from scientia.core.permissions import create_permissions
from scientia.library.documents import add_document_version


def test_cli_accepts_no_arguments():
    assert main([]) == 0


def test_cli_displays_version(capsys):
    with pytest.raises(SystemExit) as error:
        main(["--version"])

    assert error.value.code == 0
    assert "SCIENTIA" in capsys.readouterr().out


def test_cli_builds_parser():
    parser = build_parser()

    assert parser.prog == "scientia"


def test_cli_creates_conversation(tmp_path, capsys):
    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "chat",
            "create",
            "--title",
            "Photosynthese",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Conversation créée" in output


def test_cli_lists_conversations(tmp_path, capsys):
    main(
        [
            "--data-dir",
            str(tmp_path),
            "chat",
            "create",
            "--title",
            "Photosynthese",
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "chat",
            "list",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Photosynthese" in output


def test_cli_deletes_conversation(tmp_path, capsys):
    main(
        [
            "--data-dir",
            str(tmp_path),
            "chat",
            "create",
            "--title",
            "Photosynthese",
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "chat",
            "delete",
            "--id",
            "1",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Conversation supprimée : 1" in output

from scientia.backup.backup import create_backup
from scientia.core.config import AppConfig


def test_cli_creates_backup(tmp_path, capsys):
    database = tmp_path / "scientia.db"
    database.write_bytes(b"contenu de la base")

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "backup",
            "create",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Sauvegarde créée" in output
    assert (tmp_path / "backups").is_dir()


def test_cli_lists_backups(tmp_path, capsys):
    config = AppConfig(data_dir=tmp_path)
    database = tmp_path / "scientia.db"
    database.write_bytes(b"contenu de la base")

    create_backup(
        config,
        permissions=create_permissions("backup:create"),
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "backup",
            "list",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "scientia-" in output


def test_cli_restores_backup(tmp_path, capsys):
    config = AppConfig(data_dir=tmp_path)
    database = tmp_path / "scientia.db"
    _write_database(database, "contenu initial")

    backup_path = create_backup(
        config,
        permissions=create_permissions("backup:create"),
    )

    _write_database(database, "contenu modifie")

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "backup",
            "restore",
            "--path",
            str(backup_path),
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Base restaurée" in output
    assert _read_value(database) == "contenu initial"

from scientia.ingest.indexing import index_document_text
from scientia.library.documents import import_document


def test_cli_ask_returns_cited_answer(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=AppConfig(data_dir=tmp_path),
        permissions=create_permissions("library:import"),
    )

    index_document_text(
        document.id,
        "La photosynthese permet aux plantes de produire des sucres.",
        config=AppConfig(data_dir=tmp_path),
        permissions=create_permissions("ingest:index", "ingest:embed"),
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "ask",
            "--question",
            "photosynthese des plantes",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "passage indexé" in output
    assert "Source : document" in output


def test_cli_ask_refuses_without_indexed_passage(tmp_path, capsys):
    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "ask",
            "--question",
            "question sans document indexé",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Information non vérifiable" in output

def test_cli_imports_document(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(file),
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Document importé : 1" in output

def test_cli_lists_documents(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(file),
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "list",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "cours" in output


def test_cli_lists_documents_with_query_filter(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(file),
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "list",
            "--query",
            "cours",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "cours" in output

def test_cli_shows_document_metadata(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(file),
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "show",
            "--id",
            "1",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Titre : cours" in output
    assert "Type : pdf" in output
    assert "Domaines : aucun" in output

def test_cli_shows_document_history(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(file),
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "history",
            "--id",
            "1",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "import" in output

def test_cli_creates_citation_without_page(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(file),
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "create",
            "--document-id",
            "1",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Citation créée : cours." in output


def test_cli_creates_citation_with_page(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(file),
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "create",
            "--document-id",
            "1",
            "--page",
            "3",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Citation créée : cours, p. 3." in output

def test_cli_exports_citation_bibtex_without_page(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(file),
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "create",
            "--document-id",
            "1",
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "export",
            "--id",
            "1",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "@misc{citation1," in output
    assert "title = {cours}" in output
    assert "note = {Document SCIENTIA #1}" in output


def test_cli_exports_citation_bibtex_with_page(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(file),
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "create",
            "--document-id",
            "1",
            "--page",
            "3",
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "export",
            "--id",
            "1",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "@misc{citation1," in output
    assert "title = {cours, p. 3}" in output
    assert "note = {Document SCIENTIA #1}" in output

def test_cli_lists_chat_messages(tmp_path, capsys):
    main(
        [
            "--data-dir",
            str(tmp_path),
            "chat",
            "create",
            "--title",
            "Analyse",
        ]
    )

    add_chat_message(
        1,
        "utilisateur",
        "Question de test",
        config=AppConfig(data_dir=tmp_path),
        permissions=create_permissions("chat:write"),
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "chat",
            "messages",
            "--id",
            "1",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "utilisateur\tQuestion de test" in output

def test_cli_adds_chat_message(tmp_path, capsys):
    main(
        [
            "--data-dir",
            str(tmp_path),
            "chat",
            "create",
            "--title",
            "Analyse",
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "chat",
            "message",
            "--id",
            "1",
            "--role",
            "utilisateur",
            "--content",
            "Question de test",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Message ajouté : 1" in output

def test_cli_lists_domains(tmp_path, capsys):
    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "domain",
            "list",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert output == ""

def test_cli_creates_domain(tmp_path, capsys):
    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "domain",
            "create",
            "--name",
            "Biologie",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Domaine créé : 1" in output

def test_cli_shows_domain_tree(tmp_path, capsys):
    main(
        [
            "--data-dir",
            str(tmp_path),
            "domain",
            "create",
            "--name",
            "Biologie",
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "domain",
            "create",
            "--name",
            "Zoologie",
            "--parent-id",
            "1",
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "domain",
            "tree",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Biologie" in output
    assert "  Zoologie" in output

def test_cli_renames_domain(tmp_path, capsys):
    main(
        [
            "--data-dir",
            str(tmp_path),
            "domain",
            "create",
            "--name",
            "Biologie",
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "domain",
            "rename",
            "--id",
            "1",
            "--name",
            "Sciences du vivant",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Domaine renommé : 1 -> Sciences du vivant" in output

def test_cli_deletes_domain(tmp_path, capsys):
    main(
        [
            "--data-dir",
            str(tmp_path),
            "domain",
            "create",
            "--name",
            "Biologie",
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "domain",
            "delete",
            "--id",
            "1",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Domaine supprimé : 1" in output

    list_result = main(
        [
            "--data-dir",
            str(tmp_path),
            "domain",
            "list",
        ]
    )

    list_output = capsys.readouterr().out

    assert list_result == 0
    assert "Biologie" not in list_output

def test_cli_assigns_document_to_domains(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(file),
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "domain",
            "create",
            "--name",
            "Biologie",
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "domain",
            "create",
            "--name",
            "Zoologie",
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "assign-domains",
            "--id",
            "1",
            "--domain-id",
            "1",
            "--domain-id",
            "2",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Domaines assignés au document 1 : 1, 2" in output

def test_cli_merges_domains(tmp_path, capsys):
    main(
        [
            "--data-dir",
            str(tmp_path),
            "domain",
            "create",
            "--name",
            "Biologie",
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "domain",
            "create",
            "--name",
            "Zoologie",
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "domain",
            "merge",
            "--source-id",
            "2",
            "--target-id",
            "1",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Domaine 2 fusionné dans 1 (Biologie)" in output

def test_cli_clears_document_domain_assignments(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(file),
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "domain",
            "create",
            "--name",
            "Biologie",
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "assign-domains",
            "--id",
            "1",
            "--domain-id",
            "1",
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "assign-domains",
            "--id",
            "1",
            "--clear",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Aucun domaine assigné au document 1" in output

def test_cli_lists_document_domains(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(file),
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "domain",
            "create",
            "--name",
            "Biologie",
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "assign-domains",
            "--id",
            "1",
            "--domain-id",
            "1",
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "domains",
            "--id",
            "1",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "1\t1" in output

def test_cli_lists_citations(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(file),
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "create",
            "--document-id",
            "1",
            "--page",
            "3",
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "list",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "1\t1\t3\tcours, p. 3." in output

def test_cli_deletes_citation(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(file),
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "create",
            "--document-id",
            "1",
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "delete",
            "--id",
            "1",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Citation supprimée : 1" in output

    list_result = main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "list",
        ]
    )

    list_output = capsys.readouterr().out

    assert list_result == 0
    assert "cours" not in list_output

def test_cli_exports_existing_citation(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(file),
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "create",
            "--document-id",
            "1",
            "--page",
            "4",
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "export",
            "--id",
            "1",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "@misc{citation1," in output
    assert "title = {cours, p. 4}" in output
    assert "note = {Document SCIENTIA #1}" in output

def test_cli_shows_citation(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(file),
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "create",
            "--document-id",
            "1",
            "--page",
            "5",
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "show",
            "--id",
            "1",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "ID : 1" in output
    assert "Document : 1" in output
    assert "Page : 5" in output
    assert "Texte : cours, p. 5." in output

def test_cli_updates_citation_page(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(file),
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "create",
            "--document-id",
            "1",
            "--page",
            "3",
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "update",
            "--id",
            "1",
            "--page",
            "8",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Citation mise à jour : 1" in output
    assert "Page : 8" in output

    show_result = main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "show",
            "--id",
            "1",
        ]
    )

    show_output = capsys.readouterr().out

    assert show_result == 0
    assert "Page : 8" in show_output

def test_cli_exports_all_citations(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(file),
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "create",
            "--document-id",
            "1",
            "--page",
            "2",
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "create",
            "--document-id",
            "1",
            "--page",
            "5",
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "export-all",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "@misc{citation1," in output
    assert "title = {cours, p. 2}" in output
    assert "@misc{citation2," in output
    assert "title = {cours, p. 5}" in output

def test_cli_lists_citations_for_document(tmp_path, capsys):
    first = tmp_path / "cours.pdf"
    first.write_bytes(b"contenu du cours")

    second = tmp_path / "article.pdf"
    second.write_bytes(b"contenu de l'article")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(first),
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(second),
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "create",
            "--document-id",
            "1",
            "--page",
            "2",
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "create",
            "--document-id",
            "2",
            "--page",
            "7",
        ]
    )

    capsys.readouterr()

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "list",
            "--document-id",
            "1",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "1\t1\t2\tcours, p. 2." in output
    assert "article, p. 7." not in output

def test_cli_lists_citations_with_query_filter(tmp_path, capsys):
    first = tmp_path / "cours.pdf"
    first.write_bytes(b"contenu du cours")

    second = tmp_path / "article.pdf"
    second.write_bytes(b"contenu de l'article")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(first),
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(second),
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "create",
            "--document-id",
            "1",
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "create",
            "--document-id",
            "2",
        ]
    )

    capsys.readouterr()

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "list",
            "--query",
            "article",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "2\t2\t-\tarticle" in output
    assert "cours" not in output

def test_cli_counts_citations_with_filters(tmp_path, capsys):
    first = tmp_path / "cours.pdf"
    first.write_bytes(b"contenu du cours")

    second = tmp_path / "article.pdf"
    second.write_bytes(b"contenu de l'article")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(first),
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(second),
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "create",
            "--document-id",
            "1",
        ]
    )

    main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "create",
            "--document-id",
            "2",
        ]
    )

    capsys.readouterr()

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "citation",
            "count",
            "--document-id",
            "1",
            "--query",
            "cours",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Nombre de citations : 1" in output

def test_cli_archives_document(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(file),
        ]
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "archive",
            "--id",
            "1",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Document archivé : 1" in output

    show_result = main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "show",
            "--id",
            "1",
        ]
    )

    show_output = capsys.readouterr().out

    assert show_result == 0
    assert "Statut : archivé" in show_output

def test_cli_deletes_document(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(file),
        ]
    )

    capsys.readouterr()

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "delete",
            "--id",
            "1",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Document supprimé : 1" in output

    list_result = main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "list",
        ]
    )

    list_output = capsys.readouterr().out

    assert list_result == 0
    assert "cours" not in list_output

def test_cli_lists_document_versions(tmp_path, capsys):
    config = AppConfig(data_dir=tmp_path)

    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    updated = tmp_path / "cours_v2.pdf"
    updated.write_bytes(b"contenu du cours mis a jour")

    add_document_version(
        document.id,
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    add_document_version(
        document.id,
        updated,
        config=config,
        permissions=create_permissions("library:import"),
    )

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "versions",
            "--id",
            str(document.id),
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert f"1\t{file}\t" in output
    assert f"2\t{updated}\t" in output


def test_cli_lists_no_versions_message(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(file),
        ]
    )

    capsys.readouterr()

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "versions",
            "--id",
            "1",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Aucune version" in output

def test_cli_adds_document_version(tmp_path, capsys):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import",
            "--file",
            str(file),
        ]
    )

    updated = tmp_path / "cours_v2.pdf"
    updated.write_bytes(b"contenu du cours mis a jour")

    capsys.readouterr()

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "add-version",
            "--id",
            "1",
            "--file",
            str(updated),
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Version ajoutée : 1 (document 1)" in output

    versions_result = main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "versions",
            "--id",
            "1",
        ]
    )

    versions_output = capsys.readouterr().out

    assert versions_result == 0
    assert f"1\t{updated}\t" in versions_output

def test_cli_imports_directory_and_reports_skipped(tmp_path, capsys):
    directory = tmp_path / "documents"
    directory.mkdir()

    (directory / "cours_1.pdf").write_bytes(b"premier cours")
    (directory / "cours_2.pdf").write_bytes(b"deuxieme cours")
    duplicate = directory / "cours_1_copy.pdf"
    duplicate.write_bytes(b"premier cours")

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import-dir",
            "--directory",
            str(directory),
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Documents importés : 2" in output
    assert "Documents ignorés : 1" in output
    assert f"Ignoré : {duplicate}" in output


def test_cli_import_directory_rejects_missing_directory(tmp_path):
    with pytest.raises(NotADirectoryError):
        main(
            [
                "--data-dir",
                str(tmp_path),
                "document",
                "import-dir",
                "--directory",
                str(tmp_path / "inexistant"),
            ]
        )

def test_cli_lists_import_errors(tmp_path, capsys):
    directory = tmp_path / "documents"
    directory.mkdir()

    (directory / "cours_1.pdf").write_bytes(b"premier cours")
    duplicate = directory / "cours_1_copy.pdf"
    duplicate.write_bytes(b"premier cours")

    main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import-dir",
            "--directory",
            str(directory),
        ]
    )

    capsys.readouterr()

    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import-errors",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert str(duplicate) in output
    assert "duplicate" in output


def test_cli_lists_no_import_errors(tmp_path, capsys):
    result = main(
        [
            "--data-dir",
            str(tmp_path),
            "document",
            "import-errors",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert "Aucune erreur d'import" in output


def _write_database(path, value):
    import sqlite3

    connection = sqlite3.connect(path)
    try:
        connection.execute("DROP TABLE IF EXISTS notes")
        connection.execute("CREATE TABLE notes (value TEXT)")
        connection.execute("INSERT INTO notes VALUES (?)", (value,))
        connection.commit()
    finally:
        connection.close()


def _read_value(path):
    import sqlite3

    connection = sqlite3.connect(path)
    try:
        return connection.execute("SELECT value FROM notes").fetchone()[0]
    finally:
        connection.close()
