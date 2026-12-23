import re

URL_RE = re.compile(
    r"(?i)\b(?:https?://|www\.)[^\s<>\"']+"
    r"|\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:com|in|net|org|xyz|top|info|link|co|ae|sa|click|online)\b(?:/[^\s]*)?"
)
UPI_RE = re.compile(r"\b[a-zA-Z0-9.\-_]{2,}@[a-zA-Z]{2,}\b")
PHONE_RE = re.compile(r"(?:\+?\d{1,3}[\s-]?)?\b\d{10}\b")


def extract_entities(message: str) -> dict:
    urls = URL_RE.findall(message)
    upi_ids = [u for u in UPI_RE.findall(message) if not any(u in url for url in urls)]
    phones = PHONE_RE.findall(message)
    return {
        "urls": sorted(set(urls)),
        "upi_ids": sorted(set(upi_ids)),
        "phones": sorted(set(phones)),
    }