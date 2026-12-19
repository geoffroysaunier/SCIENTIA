_COMPLETE_ENDINGS = (".", "!", "?", "…")


def format_excerpt(text: str) -> str:
    excerpt = text.strip()

    if not excerpt:
        return excerpt

    if excerpt[0].islower():
        excerpt = f"… {excerpt}"

    if not excerpt.endswith(_COMPLETE_ENDINGS):
        excerpt = f"{excerpt} …"

    return excerpt
