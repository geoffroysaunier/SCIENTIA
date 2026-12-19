import argparse
import os
import sys
from pathlib import Path

from scientia.acquisition.candidates import (
    STATUSES,
    StoredCandidate,
    list_candidates,
    list_missing,
    mark_library_matches,
    refresh_availability,
    save_candidates,
)
from scientia.acquisition.download import (
    PDF_TIMEOUT,
    DownloadRefusedError,
    download_candidate,
)
from scientia.acquisition.stage import stage_candidate
from scientia.backup.backup import (
    create_backup,
    list_backups,
    restore_backup,
)
from scientia.chat.answers import answer_question
from scientia.chat.conversations import (
    add_chat_message,
    create_conversation,
    delete_conversation,
    list_chat_messages,
    list_conversations,
)
from scientia.chat.generation import get_generation_backend
from scientia.chat.generation_models import fetch_generation_model
from scientia.chat.profiles import PROFILES, detect_hardware, recommend_profile
from scientia.chat.repl import run_repl
from scientia.citations.citations import (
    count_citations,
    create_citation,
    delete_citation,
    export_citations_bibtex,
    get_citation,
    list_citations,
    update_citation,
)
from scientia.core.config import AppConfig, default_data_dir
from scientia.core.offline import NetworkDisabledError, OfflinePolicy
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.ingest.embeddings import fetch_embedding_model, get_backend
from scientia.ingest.pipeline import process_queue_item, reindex_queue_item
from scientia.ingest.queue import list_queue, validate_queue_item
from scientia.ingest.reindex import (
    REINDEX_PERMISSIONS,
    purge_other_models,
    reindex_stale_documents,
    stale_document_ids,
)
from scientia.library.documents import (
    add_document_version,
    archive_document,
    delete_document,
    get_document_history,
    get_document_metadata,
    import_directory,
    import_document,
    list_document_versions,
    search_documents,
)
from scientia.library.import_errors import list_import_errors
from scientia.search.rerank import fetch_reranker, get_reranker
from scientia.taxonomy.domains import (
    assign_document_to_domains,
    create_domain,
    delete_domain,
    list_document_domains,
    list_domains,
    merge_domains,
    rename_domain,
)
from scientia.taxonomy.tree import (
    build_domain_tree,
    flatten_domain_tree,
)
from scientia.web.fetch import (
    DEFAULT_MAX_BYTES,
    DEFAULT_TIMEOUT,
    FetchFailedError,
    FetchRefusedError,
    fetch_page,
)
from scientia.web.openalex import (
    OpenAlexError,
    search_works,
)

SCIENTIA_VERSION = "0.1.0"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="scientia",
        description="Assistant scientifique local et auditable",
    )

    parser.add_argument(
        "--data-dir",
        type=Path,
        default=None,
        help="Répertoire de données SCIENTIA",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"SCIENTIA {SCIENTIA_VERSION}",
    )

    subparsers = parser.add_subparsers(dest="command")

    chat_parser = subparsers.add_parser(
        "chat",
        help="Gérer les conversations scientifiques",
    )

    chat_subparsers = chat_parser.add_subparsers(dest="chat_command")

    create_parser = chat_subparsers.add_parser(
        "create",
        help="Créer une conversation",
    )
    create_parser.add_argument(
        "--title",
        required=True,
        help="Titre de la conversation",
    )

    chat_subparsers.add_parser(
        "list",
        help="Lister les conversations",
    )

    delete_parser = chat_subparsers.add_parser(
        "delete",
        help="Supprimer une conversation",
    )
    delete_parser.add_argument(
        "--id",
        type=int,
        required=True,
        help="Identifiant de la conversation",
    )

    messages_parser = chat_subparsers.add_parser(
        "messages",
        help="Afficher les messages d’une conversation",
    )
    messages_parser.add_argument(
        "--id",
        type=int,
        required=True,
        help="Identifiant de la conversation",
    )

    message_parser = chat_subparsers.add_parser(
        "message",
        help="Ajouter un message à une conversation",
    )
    message_parser.add_argument(
        "--id",
        type=int,
        required=True,
        help="Identifiant de la conversation",
    )
    message_parser.add_argument(
        "--role",
        required=True,
        choices=["utilisateur", "assistant"],
        help="Rôle du message",
    )
    message_parser.add_argument(
        "--content",
        required=True,
        help="Contenu du message",
    )

    repl_parser = chat_subparsers.add_parser(
        "repl",
        help="Poser plusieurs questions dans une conversation",
    )
    repl_target = repl_parser.add_mutually_exclusive_group(required=True)
    repl_target.add_argument(
        "--id",
        type=int,
        help="Identifiant d’une conversation existante",
    )
    repl_target.add_argument(
        "--title",
        help="Titre d’une nouvelle conversation",
    )
    repl_parser.add_argument(
        "--limit",
        type=int,
        default=3,
        help="Nombre de passages cités",
    )
    repl_parser.add_argument(
        "--extract",
        action="store_true",
        help="Répondre avec un extrait, sans génération",
    )

    backup_parser = subparsers.add_parser(
        "backup",
        help="Gérer les sauvegardes de la base",
    )

    backup_subparsers = backup_parser.add_subparsers(
        dest="backup_command"
    )

    backup_subparsers.add_parser(
        "create",
        help="Créer une sauvegarde",
    )

    backup_subparsers.add_parser(
        "list",
        help="Lister les sauvegardes",
    )

    restore_parser = backup_subparsers.add_parser(
        "restore",
        help="Restaurer une sauvegarde",
    )
    restore_parser.add_argument(
        "--path",
        type=Path,
        required=True,
        help="Chemin de la sauvegarde à restaurer",
    )

    ask_parser = subparsers.add_parser(
        "ask",
        help="Poser une question à partir des documents indexés",
    )
    ask_parser.add_argument(
        "--question",
        required=True,
        help="Question scientifique",
    )
    ask_parser.add_argument(
        "--limit",
        type=int,
        default=3,
        help="Nombre maximum de passages utilisés",
    )
    ask_parser.add_argument(
        "--extract",
        action="store_true",
        help="Afficher l'extrait brut sans génération",
    )

    document_parser = subparsers.add_parser(
        "document",
        help="Gérer les documents de la bibliothèque",
    )

    document_subparsers = document_parser.add_subparsers(
        dest="document_command"
    )

    import_parser = document_subparsers.add_parser(
        "import",
        help="Importer un document PDF",
    )

    import_parser.add_argument(
        "--file",
        type=Path,
        required=True,
        help="Chemin du fichier PDF à importer",
    )

    list_parser = document_subparsers.add_parser(
        "list",
        help="Lister les documents",
    )
    list_parser.add_argument(
        "--query",
        default=None,
        help="Rechercher dans le titre ou le chemin",
    )
    list_parser.add_argument(
        "--file-type",
        default=None,
        help="Filtrer par type de fichier",
    )
    list_parser.add_argument(
        "--status",
        default=None,
        help="Filtrer par statut",
    )
    show_parser = document_subparsers.add_parser(
        "show",
        help="Afficher les métadonnées d’un document",
    )
    show_parser.add_argument(
        "--id",
        type=int,
        required=True,
        help="Identifiant du document",
    )
    history_parser = document_subparsers.add_parser(
        "history",
        help="Afficher l’historique d’un document",
    )
    history_parser.add_argument(
        "--id",
        type=int,
        required=True,
        help="Identifiant du document",
    )

    assign_domains_parser = document_subparsers.add_parser(
        "assign-domains",
        help="Remplacer les domaines assignés à un document",
    )
    assign_domains_parser.add_argument(
        "--id",
        type=int,
        required=True,
        help="Identifiant du document",
    )

    assign_domains_parser.add_argument(
        "--domain-id",
        type=int,
        action="append",
        default=None,
        help="Identifiant d’un domaine à assigner",
    )
    assign_domains_parser.add_argument(
        "--clear",
        action="store_true",
        help="Supprimer toutes les assignations du document",
    )

    document_domains_parser = document_subparsers.add_parser(
        "domains",
        help="Afficher les domaines assignés à un document",
    )
    document_domains_parser.add_argument(
        "--id",
        type=int,
        required=True,
        help="Identifiant du document",
    )

    archive_document_parser = document_subparsers.add_parser(
        "archive",
        help="Archiver un document",
    )
    archive_document_parser.add_argument(
        "--id",
        type=int,
        required=True,
        help="Identifiant du document",
    )

    delete_document_parser = document_subparsers.add_parser(
        "delete",
        help="Supprimer un document",
    )
    delete_document_parser.add_argument(
        "--id",
        type=int,
        required=True,
        help="Identifiant du document",
    )

    versions_document_parser = document_subparsers.add_parser(
        "versions",
        help="Afficher les versions d'un document",
    )
    versions_document_parser.add_argument(
        "--id",
        type=int,
        required=True,
        help="Identifiant du document",
    )

    add_version_parser = document_subparsers.add_parser(
        "add-version",
        help="Ajouter une version à un document",
    )
    add_version_parser.add_argument(
        "--id",
        type=int,
        required=True,
        help="Identifiant du document",
    )
    add_version_parser.add_argument(
        "--file",
        type=Path,
        required=True,
        help="Fichier de la nouvelle version",
    )

    import_directory_parser = document_subparsers.add_parser(
        "import-dir",
        help="Importer tous les fichiers d'un répertoire",
    )
    import_directory_parser.add_argument(
        "--directory",
        type=Path,
        required=True,
        help="Répertoire à importer",
    )

    document_subparsers.add_parser(
        "import-errors",
        help="Afficher les erreurs d'import",
    )

    citation_parser = subparsers.add_parser(
        "citation",
        help="Gérer les citations",
    )
    citation_subparsers = citation_parser.add_subparsers(
        dest="citation_command",
        required=True,
    )

    create_citation_parser = citation_subparsers.add_parser(
        "create",
        help="Créer une citation",
    )
    create_citation_parser.add_argument(
        "--document-id",
        type=int,
        required=True,
        help="Identifiant du document",
    )

    create_citation_parser.add_argument(
        "--page",
        type=int,
        default=None,
        help="Numéro de page",
    )

    list_citation_parser = citation_subparsers.add_parser(
        "list",
        help="Lister les citations",
    )
    list_citation_parser.add_argument(
        "--document-id",
        type=int,
        default=None,
        help="Filtrer par identifiant de document",
    )

    list_citation_parser.add_argument(
        "--query",
        default=None,
        help="Filtrer les citations par texte",
    )

    delete_citation_parser = citation_subparsers.add_parser(
        "delete",
        help="Supprimer une citation",
    )
    delete_citation_parser.add_argument(
        "--id",
        type=int,
        required=True,
        help="Identifiant de la citation",
    )

    show_citation_parser = citation_subparsers.add_parser(
        "show",
        help="Afficher une citation",
    )
    show_citation_parser.add_argument(
        "--id",
        type=int,
        required=True,
        help="Identifiant de la citation",
    )

    update_citation_parser = citation_subparsers.add_parser(
        "update",
        help="Mettre à jour une citation",
    )
    update_citation_parser.add_argument(
        "--id",
        type=int,
        required=True,
        help="Identifiant de la citation",
    )
    update_citation_parser.add_argument(
        "--page",
        type=int,
        required=True,
        help="Nouvelle page",
    )

    citation_subparsers.add_parser(
        "export-all",
        help="Exporter toutes les citations",
    )

    count_citation_parser = citation_subparsers.add_parser(
        "count",
        help="Compter les citations",
    )
    count_citation_parser.add_argument(
        "--document-id",
        type=int,
        default=None,
        help="Filtrer par identifiant de document",
    )
    count_citation_parser.add_argument(
        "--query",
        default=None,
        help="Filtrer les citations par texte",
    )

    export_citation_parser = citation_subparsers.add_parser(
        "export",
        help="Exporter une citation",
    )
    export_citation_parser.add_argument(
        "--id",
        type=int,
        required=True,
        help="Identifiant de la citation",
    )

    export_citation_parser.add_argument(
        "--page",
        type=int,
        default=None,
        help="Numéro de page",
    )

    domain_parser = subparsers.add_parser(
        "domain",
        help="Gérer les domaines scientifiques",
    )
    domain_subparsers = domain_parser.add_subparsers(
        dest="domain_command",
        required=True,
    )

    domain_subparsers.add_parser(
        "list",
        help="Lister les domaines",
    )

    create_domain_parser = domain_subparsers.add_parser(
        "create",
        help="Créer un domaine",
    )
    create_domain_parser.add_argument(
        "--name",
        required=True,
        help="Nom du domaine",
    )
    create_domain_parser.add_argument(
        "--parent-id",
        type=int,
        default=None,
        help="Identifiant du domaine parent",
    )

    domain_subparsers.add_parser(
        "tree",
        help="Afficher l’arborescence des domaines",
    )

    rename_domain_parser = domain_subparsers.add_parser(
        "rename",
        help="Renommer un domaine",
    )
    rename_domain_parser.add_argument(
        "--id",
        type=int,
        required=True,
        help="Identifiant du domaine",
    )
    rename_domain_parser.add_argument(
        "--name",
        required=True,
        help="Nouveau nom du domaine",
    )

    delete_domain_parser = domain_subparsers.add_parser(
        "delete",
        help="Supprimer un domaine",
    )
    delete_domain_parser.add_argument(
        "--id",
        type=int,
        required=True,
        help="Identifiant du domaine",
    )

    merge_domains_parser = domain_subparsers.add_parser(
        "merge",
        help="Fusionner un domaine source dans un domaine cible",
    )
    merge_domains_parser.add_argument(
        "--source-id",
        type=int,
        required=True,
        help="Identifiant du domaine source",
    )
    merge_domains_parser.add_argument(
        "--target-id",
        type=int,
        required=True,
        help="Identifiant du domaine cible",
    )

    web_parser = subparsers.add_parser(
        "web",
        help="Accès web contrôlé",
    )
    web_subparsers = web_parser.add_subparsers(dest="web_command")

    acquire_parser = subparsers.add_parser(
        "acquire",
        help="Gérer la liste de suggestions d'acquisition",
    )
    acquire_subparsers = acquire_parser.add_subparsers(dest="acquire_command")
    models_parser = subparsers.add_parser(
        "models", help="Gérer les modèles locaux"
    )
    models_subparsers = models_parser.add_subparsers(dest="models_command")
    models_fetch_parser = models_subparsers.add_parser(
        "fetch", help="Télécharger le modèle d'embeddings (réseau requis)"
    )
    models_fetch_parser.add_argument(
        "--online",
        action="store_true",
        help="Autoriser l'accès réseau pour cet appel",
    )
    models_fetch_parser.add_argument(
        "--profile",
        choices=[profile.key for profile in PROFILES],
        help="Télécharger ce modèle de génération au lieu du modèle d'embeddings",
    )
    models_fetch_parser.add_argument(
        "--reranker",
        action="store_true",
        help="Télécharger le modèle de reclassement des passages",
    )
    models_subparsers.add_parser(
        "recommend",
        help="Afficher le matériel détecté et le modèle de génération conseillé",
    )
    ingest_parser = subparsers.add_parser(
        "ingest",
        help="Gérer la salle d'attente et l'indexation des documents",
    )
    ingest_subparsers = ingest_parser.add_subparsers(dest="ingest_command")
    ingest_list_parser = ingest_subparsers.add_parser(
        "list", help="Lister la salle d'attente"
    )
    ingest_list_parser.add_argument(
        "--status", default=None, help="Filtrer par statut"
    )
    ingest_validate_parser = ingest_subparsers.add_parser(
        "validate", help="Valider ou rejeter un élément de la salle d'attente"
    )
    ingest_validate_parser.add_argument("id", type=int, help="Numéro de l'élément")
    ingest_validate_parser.add_argument("decision", choices=["validé", "rejeté"])
    ingest_process_parser = ingest_subparsers.add_parser(
        "process", help="Extraire, découper et indexer un élément validé"
    )
    ingest_process_parser.add_argument("id", type=int, help="Numéro de l'élément")
    ingest_reindex_parser = ingest_subparsers.add_parser(
        "reindex", help="Réindexer un élément déjà indexé avec le modèle courant"
    )
    ingest_reindex_parser.add_argument("id", type=int, help="Numéro de l'élément")
    ingest_reindex_all_parser = ingest_subparsers.add_parser(
        "reindex-all",
        help="Indexer tous les documents périmés pour le modèle courant",
    )
    ingest_reindex_all_parser.add_argument(
        "--check",
        action="store_true",
        help="Lister les documents à réindexer sans rien modifier",
    )
    ingest_reindex_all_parser.add_argument(
        "--purge-other",
        action="store_true",
        help="Supprimer les index des autres modèles (documents déjà réindexés)",
    )

    acquire_list_parser = acquire_subparsers.add_parser(
        "list",
        help="Lister les suggestions enregistrées",
    )
    acquire_subparsers.add_parser(
        "missing",
        help="Lister les suggestions absentes de la bibliothèque",
    )
    acquire_stage_parser = acquire_subparsers.add_parser(
        "stage",
        help="Transmettre une suggestion téléchargée à la salle d'attente",
    )
    acquire_stage_parser.add_argument("id", type=int, help="Numéro de la suggestion")
    acquire_download_parser = acquire_subparsers.add_parser(
        "download",
        help="Télécharger le PDF d'une suggestion (hôte approuvé à chaque appel)",
    )
    acquire_download_parser.add_argument("id", type=int, help="Numéro de la suggestion")
    acquire_download_parser.add_argument(
        "--allow-domain",
        action="append",
        required=True,
        help="Domaine autorisé pour ce téléchargement (répétable)",
    )
    acquire_download_parser.add_argument(
        "--online",
        action="store_true",
        help="Autoriser l'accès réseau pour cet appel",
    )
    acquire_download_parser.add_argument(
        "--timeout",
        type=_positive_float,
        default=None,
        metavar="SECONDES",
        help=f"Délai maximal du téléchargement en secondes (défaut : {PDF_TIMEOUT:g})",
    )
    acquire_list_parser.add_argument(
        "--status",
        choices=STATUSES,
        default=None,
        help="Filtrer par statut",
    )

    fetch_parser = web_subparsers.add_parser(
        "fetch",
        help="Récupérer le texte d'une page web autorisée",
    )
    fetch_parser.add_argument("url", help="URL https de la page")
    fetch_parser.add_argument(
        "--allow-domain",
        dest="allow_domains",
        action="append",
        required=True,
        metavar="DOMAINE",
        help="Domaine autorisé (option répétable, obligatoire)",
    )
    fetch_parser.add_argument(
        "--online",
        action="store_true",
        help="Autoriser l'accès réseau pour cet appel",
    )
    fetch_parser.add_argument(
        "--max-bytes",
        type=int,
        default=DEFAULT_MAX_BYTES,
        help="Taille maximale de la page en octets",
    )
    fetch_parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT,
        help="Délai maximal en secondes",
    )

    find_parser = web_subparsers.add_parser(
        "find",
        help="Chercher les ouvrages et articles de référence sur un sujet",
    )
    find_parser.add_argument("query", help="Sujet de la recherche")
    find_parser.add_argument(
        "--type",
        choices=["article", "book"],
        default=None,
        help="Limiter à un type de document",
    )
    find_parser.add_argument(
        "--limit",
        type=int,
        default=10,
        help="Nombre de résultats (1 à 25)",
    )
    find_parser.add_argument(
        "--include-closed",
        action="store_true",
        help="Inclure les documents sans version en libre accès",
    )
    find_parser.add_argument(
        "--online",
        action="store_true",
        help="Autoriser l'accès réseau pour cet appel",
    )

    find_parser.add_argument(
        "--sort",
        choices=["citations", "relevance"],
        default="citations",
        help="Trier par citations (défaut) ou par pertinence",
    )

    find_parser.add_argument(
        "--save",
        action="store_true",
        help="Enregistrer les résultats dans la liste de suggestions",
    )

    return parser

def requests_online(argv: list[str] | None = None) -> bool:
    args = build_parser().parse_args(argv)
    online = bool(getattr(args, "online", False))
    if args.command == "web":
        return online
    if args.command == "acquire":
        return online and getattr(args, "acquire_command", None) == "download"
    if args.command == "models":
        return online and getattr(args, "models_command", None) == "fetch"
    return False

def _silence_stdout() -> None:
    try:
        fd = sys.stdout.fileno()
    except (AttributeError, OSError, ValueError):
        return
    devnull = os.open(os.devnull, os.O_WRONLY)
    os.dup2(devnull, fd)
    os.close(devnull)

def _run_web_fetch(args: argparse.Namespace) -> int:
    online = args.online
    data_dir = args.data_dir or default_data_dir()
    try:
        page = fetch_page(
            args.url,
            args.allow_domains,
            create_permissions("web:fetch"),
            OfflinePolicy(offline_only=not online),
            AppConfig(data_dir=data_dir, offline_only=not online),
            max_bytes=args.max_bytes,
            timeout=args.timeout,
        )
    except (
        PermissionDenied,
        NetworkDisabledError,
        FetchRefusedError,
        FetchFailedError,
    ) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 1

    print(
        f"URL finale : {page.final_url} | type : {page.content_type} "
        f"| {len(page.text)} caractères",
        file=sys.stderr,
    )
    try:
        print(page.text)
        sys.stdout.flush()
    except BrokenPipeError:
        _silence_stdout()
    return 0

def _run_web_find(args: argparse.Namespace) -> int:
    online = args.online
    data_dir = args.data_dir or default_data_dir()
    config = AppConfig(data_dir=data_dir, offline_only=not online)
    try:
        found = search_works(
            args.query,
            create_permissions("web:fetch"),
            OfflinePolicy(offline_only=not online),
            config,
            work_type=args.type,
            open_access_only=not args.include_closed,
            limit=args.limit,
            sort=args.sort,
        )
    except (
        PermissionDenied,
        NetworkDisabledError,
        FetchRefusedError,
        FetchFailedError,
        OpenAlexError,
    ) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 1

    if not found:
        print("Aucun résultat", file=sys.stderr)
        return 0

    for index, item in enumerate(found, start=1):
        authors = ", ".join(item.authors) or "auteurs inconnus"
        if item.author_count > len(item.authors):
            authors += " et al."
        print(f"{index}. {item.title} ({item.year or 's.d.'}) - {authors}")
        print(
            f"   {item.work_type} | {item.citations} citations"
            f" | accès : {item.oa_status or 'inconnu'}"
            f" | licence : {item.license or 'non précisée'}"
            f" | version : {item.version or 'inconnue'}"
        )
        print(f"   DOI : {item.doi or '-'}")
        if item.pdf_url:
            print(f"   PDF : {item.pdf_url}")
        else:
            print(f"   Page : {item.landing_url or 'aucun lien'} (pas de PDF direct)")

    if args.save:
        permissions = create_permissions("acquisition:suggest")
        try:
            result = save_candidates(found, config, permissions)
            matched = mark_library_matches(config, permissions)
            refresh_availability(config, permissions)
        except PermissionDenied as exc:
            print(f"Erreur : {exc}", file=sys.stderr)
            return 1
        print(
            f"Suggestions : {result.added} ajoutée(s), "
            f"{result.skipped} déjà connue(s)"
        )
        if matched:
            print(f"{matched} déjà en bibliothèque")
    return 0

def _print_stored_candidates(items: list[StoredCandidate]) -> None:
    for item in items:
        print(
            f"{item.id}. [{item.status}] {item.title} "
            f"({item.year or 's.d.'}) - {item.authors or 'auteurs inconnus'}"
        )
        print(
            f"   {item.work_type} | {item.citations} citations"
            f" | accès : {item.oa_status or 'inconnu'}"
            f" | licence : {item.license or 'non précisée'}"
            f" | version : {item.version or 'inconnue'}"
        )
        print(f"   DOI : {item.doi or '-'}")
        if item.pdf_url:
            print(f"   PDF : {item.pdf_url}")
        else:
            print(f"   Page : {item.landing_url or 'aucun lien'} (pas de PDF direct)")


def _run_acquire_list(args: argparse.Namespace) -> int:
    data_dir = args.data_dir or default_data_dir()
    items = list_candidates(args.status, AppConfig(data_dir=data_dir))

    if not items:
        print("Aucune suggestion", file=sys.stderr)
        return 0

    _print_stored_candidates(items)
    return 0


def _run_acquire_missing(args: argparse.Namespace) -> int:
    data_dir = args.data_dir or default_data_dir()
    items = list_missing(AppConfig(data_dir=data_dir))

    if not items:
        print("Rien à acquérir", file=sys.stderr)
        return 0

    _print_stored_candidates(items)
    return 0

SHORT_PDF_PAGES = 4


def _positive_float(value: str) -> float:
    try:
        number = float(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"nombre attendu : {value}") from error

    if not 0 < number < float("inf"):
        raise argparse.ArgumentTypeError("le délai doit être un nombre positif fini")

    return number


def _run_acquire_download(args: argparse.Namespace) -> int:
    online = args.online
    data_dir = args.data_dir or default_data_dir()
    config = AppConfig(data_dir=data_dir, offline_only=not online)
    requested = getattr(args, "timeout", None)
    timeout = PDF_TIMEOUT if requested is None else requested
    try:
        result = download_candidate(
            args.id,
            args.allow_domain,
            create_permissions("web:fetch", "acquisition:download"),
            OfflinePolicy(offline_only=not online),
            config,
            timeout=timeout,
        )
    except (
        PermissionDenied,
        NetworkDisabledError,
        FetchRefusedError,
        FetchFailedError,
        DownloadRefusedError,
    ) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 1

    print(f"Téléchargé : {result.path}")
    print(
        f"   {result.page_count} pages | {result.size_bytes} octets"
        f" | SHA-256 {result.sha256}"
    )
    if result.page_count <= SHORT_PDF_PAGES:
        print("   Attention : document très court (extrait ou table des matières ?)")
    print(f"   Pour l'envoyer à la salle d'attente : scientia acquire stage {args.id}")
    return 0

def _run_acquire_stage(args: argparse.Namespace) -> int:
    data_dir = args.data_dir or default_data_dir()
    config = AppConfig(data_dir=data_dir)
    try:
        result = stage_candidate(
            args.id,
            config,
            create_permissions("library:import", "ingest:write"),
        )
    except (PermissionDenied, ValueError) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 1

    print(
        f"Transmis : suggestion {result.candidate_id} -> document "
        f"{result.document_id} (salle d'attente n° {result.queue_id})"
    )
    return 0


def _run_ingest_list(args: argparse.Namespace) -> int:
    config = AppConfig(data_dir=args.data_dir or default_data_dir())
    items = list_queue(config, args.status)

    if not items:
        print("Salle d'attente vide")
        return 0

    for item in items:
        print(
            f"{item.id}. [{item.status}] document {item.document_id}"
            f" ({item.created_at})"
        )
    return 0


def _run_ingest_validate(args: argparse.Namespace) -> int:
    config = AppConfig(data_dir=args.data_dir or default_data_dir())
    try:
        item = validate_queue_item(
            args.id,
            args.decision,
            config,
            create_permissions("ingest:validate"),
        )
    except (PermissionDenied, ValueError) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 1

    print(f"Élément {item.id} : {item.status}")
    return 0


def _run_models_fetch(args: argparse.Namespace) -> int:
    online = args.online
    data_dir = args.data_dir or default_data_dir()

    config = AppConfig(data_dir=data_dir, offline_only=not online)
    permissions = create_permissions("models:download")
    policy = OfflinePolicy(offline_only=not online)
    wanted = getattr(args, "profile", None)
    profile = next((item for item in PROFILES if item.key == wanted), None)

    try:
        if getattr(args, "reranker", False):
            path = fetch_reranker(config, permissions, policy)
            label = "Reclasseur"
        elif profile is None:
            path = fetch_embedding_model(config, permissions, policy)
            label = "Modèle d'embeddings"
        else:
            path = fetch_generation_model(profile, config, permissions, policy)
            label = f"Modèle de génération {profile.key}"
    except (
        PermissionDenied,
        NetworkDisabledError,
        OSError,
        ValueError,
        ImportError,
    ) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 1

    print(f"{label} prêt : {path}")
    return 0


def _run_models_recommend(args: argparse.Namespace) -> int:
    hardware = detect_hardware()
    profile = recommend_profile(hardware)

    print(f"Mémoire totale : {hardware.total_ram_mib} Mio")
    print(f"Mémoire disponible : {hardware.available_ram_mib} Mio")
    print(f"Cœurs : {hardware.cpu_count}")

    for candidate in PROFILES:
        fits = candidate.min_available_mib <= hardware.available_ram_mib
        verdict = "adapté" if fits else "trop lourd"
        print(f"- {candidate.key} : {candidate.min_available_mib} Mio requis ({verdict})")

    if profile is None:
        smallest = min(PROFILES, key=lambda item: item.min_available_mib)
        missing = smallest.min_available_mib - hardware.available_ram_mib
        print(
            f"Aucun profil ne tient : il manque {missing} Mio pour {smallest.key}. "
            "Les réponses restent des extraits."
        )
    else:
        print(f"Profil conseillé : {profile.key}")

    return 0


def _run_ingest_process(args: argparse.Namespace) -> int:
    config = AppConfig(data_dir=args.data_dir or default_data_dir())
    matches = [item for item in list_queue(config) if item.id == args.id]

    if not matches:
        print(f"Erreur : élément de file introuvable : {args.id}", file=sys.stderr)
        return 1
    if matches[0].status != "validé":
        print(
            f"Erreur : élément non validé : {matches[0].status}",
            file=sys.stderr,
        )
        return 1

    try:
        result = process_queue_item(
            args.id,
            config,
            create_permissions(
                "ingest:process", "ingest:extract", "ingest:index", "ingest:embed"
            ),
        )
    except (PermissionDenied, ValueError, OSError) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 1

    print(
        f"Indexé : document {result['document_id']}, "
        f"{result['chunk_count']} fragments"
    )
    return 0


def _run_ingest_reindex_all(args: argparse.Namespace) -> int:
    config = AppConfig(data_dir=args.data_dir or default_data_dir())

    try:
        model_name = get_backend(config).name

        if args.check:
            stale = stale_document_ids(config)
            print(f"Modèle courant : {model_name}")
            print(f"Documents à réindexer : {len(stale)}")

            for document_id in stale:
                print(f"- document {document_id}")

            return 0

        done = reindex_stale_documents(config, create_permissions(*REINDEX_PERMISSIONS))
        print(f"Réindexés : {done} document(s) pour le modèle {model_name}")

        if args.purge_other:
            removed = purge_other_models(config)
            print(f"Fragments d'autres modèles supprimés : {removed}")
    except (PermissionDenied, ValueError, OSError) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 1

    return 0


def _run_ingest_reindex(args: argparse.Namespace) -> int:
    config = AppConfig(data_dir=args.data_dir or default_data_dir())

    try:
        result = reindex_queue_item(
            args.id,
            config,
            create_permissions(
                "ingest:process", "ingest:extract", "ingest:index", "ingest:embed"
            ),
        )
    except (PermissionDenied, ValueError, OSError) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 1

    print(
        f"Réindexé : document {result['document_id']}, "
        f"{result['chunk_count']} fragments"
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    config = (
        AppConfig(data_dir=args.data_dir)
        if args.data_dir is not None
        else None
    )

    if args.command == "acquire":
        if args.acquire_command == "list":
            return _run_acquire_list(args)
        if args.acquire_command == "missing":
            return _run_acquire_missing(args)
        if args.acquire_command == "download":
            return _run_acquire_download(args)
        if args.acquire_command == "stage":
            return _run_acquire_stage(args)
        parser.parse_args(["acquire", "--help"])

    if args.command == "models":
        if args.models_command == "fetch":
            return _run_models_fetch(args)
        if args.models_command == "recommend":
            return _run_models_recommend(args)
        parser.parse_args(["models", "--help"])
    if args.command == "ingest":
        if args.ingest_command == "list":
            return _run_ingest_list(args)
        if args.ingest_command == "validate":
            return _run_ingest_validate(args)
        if args.ingest_command == "process":
            return _run_ingest_process(args)
        if args.ingest_command == "reindex":
            return _run_ingest_reindex(args)
        if args.ingest_command == "reindex-all":
            return _run_ingest_reindex_all(args)
        parser.parse_args(["ingest", "--help"])

    if args.command == "web":
        if args.web_command == "fetch":
            return _run_web_fetch(args)
        if args.web_command == "find":
            return _run_web_find(args)
        parser.parse_args(["web", "--help"])

    if args.command == "chat":
        if args.chat_command == "create":
            conversation = create_conversation(
                args.title,
                config=config,
                permissions=create_permissions("chat:write"),
            )
            print(f"Conversation créée : {conversation.id}")

        elif args.chat_command == "list":
            conversations = list_conversations(
                config=config,
                permissions=create_permissions("chat:read"),
            )

            for conversation in conversations:
                print(f"{conversation.id}\t{conversation.title}")

        elif args.chat_command == "delete":
            delete_conversation(
                args.id,
                config=config,
                permissions=create_permissions("chat:delete"),
            )
            print(f"Conversation supprimée : {args.id}")

        elif args.chat_command == "messages":
            messages = list_chat_messages(
                args.id,
                config=config,
            )

            for message in messages:
                print(
                    f"{message.created_at}\t{message.role}\t{message.content}"
                )

        elif args.chat_command == "message":
            message = add_chat_message(
                args.id,
                args.role,
                args.content,
                config=config,
                permissions=create_permissions("chat:write"),
            )

            print(f"Message ajouté : {message.id}")

        elif args.chat_command == "repl":
            conversation_id = args.id

            if conversation_id is None:
                conversation_id = create_conversation(
                    args.title,
                    config=config,
                    permissions=create_permissions("chat:write"),
                ).id
                print(f"Conversation créée : {conversation_id}")

            run_repl(
                conversation_id,
                config=config,
                permissions=create_permissions(
                    "chat:answer",
                    "chat:write",
                    "chat:generate",
                    "ingest:search",
                    "ingest:embed",
                    "ingest:process",
                    "ingest:extract",
                    "ingest:index",
                ),
                generation=None if args.extract else get_generation_backend(config),
                reranker=get_reranker(config),
                limit=args.limit,
            )

    elif args.command == "backup":
        if args.backup_command == "create":
            backup_path = create_backup(
                config=config,
                permissions=create_permissions("backup:create"),
            )
            print(f"Sauvegarde créée : {backup_path}")

        elif args.backup_command == "list":
            backups = list_backups(
                config=config,
                permissions=create_permissions("backup:read"),
            )

            for backup_path in backups:
                print(str(backup_path))

        elif args.backup_command == "restore":
            database_path = restore_backup(
                args.path,
                config=config,
                permissions=create_permissions("backup:restore"),
            )
            print(f"Base restaurée : {database_path}")

    elif args.command == "ask":
        generation = None if args.extract else get_generation_backend(config)
        reranker = get_reranker(config)
        answer = answer_question(
            args.question,
            config=config,
            generation=generation,
            reranker=reranker,
            permissions=create_permissions(
                "chat:answer",
                "chat:generate",
                "ingest:search",
                "ingest:embed",
                "ingest:process",
                "ingest:extract",
                "ingest:index",
            ),
            limit=args.limit,
        )

        print(answer.text)

        for answer_citation in answer.citations:
            if answer_citation.score is None:
                detail = "contexte"
            else:
                detail = f"score {answer_citation.score:.4f}"
            print(
                f"Source : document {answer_citation.document_id}, "
                f"fragment {answer_citation.chunk_id}, {detail}"
            )

    elif args.command == "document":
        if args.document_command == "import":
            document = import_document(
                args.file,
                config=config,
                permissions=create_permissions("library:import"),
            )

            print(f"Document importé : {document.id}")
        elif args.document_command == "list":
            documents = search_documents(
                query=args.query,
                file_type=args.file_type,
                status=args.status,
                config=config,
            )

            for document in documents:
                print(
                    f"{document.id}\t{document.title}\t"
                    f"{document.file_type}\t{document.status}"
                )
        elif args.document_command == "show":
            metadata = get_document_metadata(
                args.id,
                config=config,
            )

            document = metadata.document

            print(f"Identifiant : {document.id}")
            print(f"Titre : {document.title}")
            print(f"Chemin : {document.file_path}")
            print(f"Type : {document.file_type}")
            print(f"Statut : {document.status}")
            print(f"Domaines : {', '.join(map(str, metadata.domain_ids)) or 'aucun'}")
        elif args.document_command == "history":
            events = get_document_history(
                args.id,
                config=config,
            )

            for event in events:
                print(
                    f"{event.created_at}\t{event.event_type}\t"
                    f"{event.detail or ''}"
                )

        elif args.document_command == "assign-domains":
            if args.clear:
                domain_ids = []
            elif args.domain_id is None:
                raise ValueError(
                    "Précisez au moins un --domain-id ou utilisez --clear"
                )
            else:
                domain_ids = args.domain_id

            assignments = assign_document_to_domains(
                args.id,
                domain_ids,
                config=config,
                permissions=create_permissions("taxonomy:write"),
            )

            if assignments:
                assigned_domains = ", ".join(
                    str(assignment.domain_id)
                    for assignment in assignments
                )

                print(
                    f"Domaines assignés au document {args.id} : "
                    f"{assigned_domains}"
                )
            else:
                print(
                    f"Aucun domaine assigné au document {args.id}"
                )

        elif args.document_command == "domains":
            assignments = list_document_domains(
                args.id,
                config=config,
            )

            if assignments:
                for assignment in assignments:
                    print(
                        f"{assignment.document_id}\t"
                        f"{assignment.domain_id}"
                    )
            else:
                print("Aucun domaine assigné")

        elif args.document_command == "archive":
            document = archive_document(
                args.id,
                config=config,
                permissions=create_permissions("library:archive"),
            )

            print(f"Document archivé : {document.id}")

        elif args.document_command == "delete":
            delete_document(
                args.id,
                config=config,
                permissions=create_permissions("library:delete"),
            )

            print(f"Document supprimé : {args.id}")

        elif args.document_command == "versions":
            versions = list_document_versions(
                args.id,
                config=config,
            )

            if versions:
                for version in versions:
                    print(
                        f"{version.version_number}\t{version.file_path}\t"
                        f"{version.file_hash}\t{version.created_at}"
                    )
            else:
                print("Aucune version")

        elif args.document_command == "add-version":
            version = add_document_version(
                args.id,
                args.file,
                config=config,
                permissions=create_permissions("library:import"),
            )

            print(
                f"Version ajoutée : {version.version_number} "
                f"(document {version.document_id})"
            )

        elif args.document_command == "import-dir":
            batch = import_directory(
                args.directory,
                config=config,
                permissions=create_permissions("library:import"),
            )

            print(f"Documents importés : {len(batch.imported)}")
            print(f"Documents ignorés : {len(batch.skipped)}")

            for path in batch.skipped:
                print(f"Ignoré : {path}")

        elif args.document_command == "import-errors":
            errors = list_import_errors(config=config)

            if errors:
                for error in errors:
                    print(
                        f"{error.id}\t{error.file_path}\t"
                        f"{error.error_type}\t{error.message}\t"
                        f"{error.created_at}"
                    )
            else:
                print("Aucune erreur d'import")

    elif args.command == "citation":
        if args.citation_command == "create":
            citation = create_citation(
                args.document_id,
                config=config,
                permissions=create_permissions("citations:create"),
                page=args.page,
            )
            print(f"Citation créée : {citation.text}")

        elif args.citation_command == "list":
            citations = list_citations(
                config=config,
                permissions=create_permissions("citations:read"),
                document_id=args.document_id,
                query=args.query,
            )

            for citation in citations:
                page = citation.page if citation.page is not None else "-"

                print(
                    f"{citation.id}\t{citation.document_id}\t"
                    f"{page}\t{citation.text}"
                )

        elif args.citation_command == "delete":
            delete_citation(
                args.id,
                config=config,
                permissions=create_permissions("citations:delete"),
            )

            print(f"Citation supprimée : {args.id}")

        elif args.citation_command == "show":
            citation = get_citation(
                args.id,
                config=config,
                permissions=create_permissions("citations:read"),
            )

            page = citation.page if citation.page is not None else "-"

            print(f"ID : {citation.id}")
            print(f"Document : {citation.document_id}")
            print(f"Page : {page}")
            print(f"Texte : {citation.text}")

        elif args.citation_command == "update":
            citation = update_citation(
                args.id,
                config=config,
                permissions=create_permissions("citations:update"),
                page=args.page,
            )

            print(f"Citation mise à jour : {citation.id}")
            print(f"Page : {citation.page}")

        elif args.citation_command == "export-all":
            citations = list_citations(
                config=config,
                permissions=create_permissions("citations:read"),
            )

            print(
                export_citations_bibtex(
                    citations,
                    permissions=create_permissions("citations:export"),
                )
            )

        elif args.citation_command == "count":
            total = count_citations(
                config=config,
                permissions=create_permissions("citations:read"),
                document_id=args.document_id,
                query=args.query,
            )

            print(f"Nombre de citations : {total}")

        elif args.citation_command == "export":
            citation = get_citation(
                args.id,
                config=config,
                permissions=create_permissions("citations:read"),
            )

            print(
                export_citations_bibtex(
                    [citation],
                    permissions=create_permissions("citations:export"),
                )
            )

    elif args.command == "domain":
        if args.domain_command == "list":
            domains = list_domains(config=config)

            for domain in domains:
                print(f"{domain.id}\t{domain.name}")

        elif args.domain_command == "create":
            domain = create_domain(
                args.name,
                parent_id=args.parent_id,
                config=config,
                permissions=create_permissions("taxonomy:write"),
            )

            print(f"Domaine créé : {domain.id}")

        elif args.domain_command == "tree":
            nodes = build_domain_tree(
                config=config,
                permissions=create_permissions("taxonomy:read"),
            )

            for domain, depth in flatten_domain_tree(nodes):
                print(f"{'  ' * depth}{domain.name}")

        elif args.domain_command == "rename":
            domain = rename_domain(
                args.id,
                args.name,
                config=config,
                permissions=create_permissions("taxonomy:write"),
            )

            print(f"Domaine renommé : {domain.id} -> {domain.name}")

        elif args.domain_command == "delete":
            delete_domain(
                args.id,
                config=config,
                permissions=create_permissions("taxonomy:write"),
            )

            print(f"Domaine supprimé : {args.id}")

        elif args.domain_command == "merge":
            domain = merge_domains(
                args.source_id,
                args.target_id,
                config=config,
                permissions=create_permissions("taxonomy:write"),
            )

            print(
                f"Domaine {args.source_id} fusionné dans "
                f"{domain.id} ({domain.name})"
            )

    return 0
