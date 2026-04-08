import re

def parse_markdown(raw: str) -> str:
    """
    Clean markdown for LLM
    """

    # Remove HTML tags
    cleaned=re.sub(r"<[^>]+>", "", raw)

    # Remove excessive newlines
    cleaned=re.sub(r"\n{3,}", "\n\n", cleaned)

    return cleaned.strip()