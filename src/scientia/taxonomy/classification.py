from dataclasses import dataclass

from scientia.core.permissions import Permissions, check_permission
from scientia.taxonomy.domains import Domain


@dataclass(frozen=True)
class DomainSuggestion:
    domain_id: int
    domain_name: str
    score: int
    matched_keywords: tuple[str, ...]


def suggest_domains(
    text: str,
    domains: list[Domain],
    config=None,
    permissions: Permissions | None = None,
) -> list[DomainSuggestion]:
    check_permission(permissions or Permissions(), "taxonomy:read")

    text = text.lower()
    suggestions: list[DomainSuggestion] = []

    keyword_groups = {
        "physique": ("physique", "mecanique", "energie", "force"),
        "chimie": ("chimie", "molecule", "reaction", "atome"),
        "mathematiques": ("mathematiques", "equation", "theoreme", "calcul"),
        "biologie": ("biologie", "cellule", "adn", "organisme"),
    }

    for domain in domains:
        domain_name = domain.name.lower()
        keywords = keyword_groups.get(domain_name, (domain_name,))

        matched_keywords = tuple(
            keyword
            for keyword in keywords
            if keyword in text
        )

        if matched_keywords:
            suggestions.append(
                DomainSuggestion(
                    domain_id=domain.id,
                    domain_name=domain.name,
                    score=len(matched_keywords),
                    matched_keywords=matched_keywords,
                )
            )

    return sorted(
        suggestions,
        key=lambda suggestion: (-suggestion.score, suggestion.domain_name),
    )
