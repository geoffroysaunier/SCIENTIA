from dataclasses import dataclass, field

from scientia.core.permissions import Permissions, check_permission
from scientia.taxonomy.domains import Domain, list_domains


@dataclass
class DomainNode:
    domain: Domain
    children: list["DomainNode"] = field(default_factory=list)


def build_domain_tree(
    config=None,
    permissions: Permissions | None = None,
) -> list[DomainNode]:
    check_permission(permissions or Permissions(), "taxonomy:read")

    domains = list_domains(config)
    domains_by_id = {domain.id: domain for domain in domains}

    nodes_by_id = {
        domain.id: DomainNode(domain=domain)
        for domain in domains
    }

    root_nodes: list[DomainNode] = []

    for domain in domains:
        node = nodes_by_id[domain.id]

        if domain.parent_id is None:
            root_nodes.append(node)
            continue

        parent_node = nodes_by_id.get(domain.parent_id)

        if parent_node is not None:
            parent_node.children.append(node)

    return root_nodes


def flatten_domain_tree(
    nodes: list[DomainNode],
    depth: int = 0,
) -> list[tuple[Domain, int]]:
    flattened: list[tuple[Domain, int]] = []

    for node in nodes:
        flattened.append((node.domain, depth))
        flattened.extend(
            flatten_domain_tree(node.children, depth + 1)
        )

    return flattened
