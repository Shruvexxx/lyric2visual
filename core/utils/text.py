from slugify import slugify


def to_slug(s: str) -> str:
    return slugify(s or "untitled")[:60]
