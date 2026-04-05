import requests
from bs4 import BeautifulSoup


def parse_file(file_path):
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception:
        return "file could not be read"


def parse_url(url):
    try:
        res = requests.get(url, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")
        return soup.get_text(separator="\n")
    except Exception:
        return "url could not be parsed"


def parse_text(text):
    return text.strip()