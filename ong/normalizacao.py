import unicodedata


def normalizar_nome(nome: str) -> str:
    """Minúsculas, sem acentos e sem espaços repetidos. Usado para detectar duplicidade (RF03)."""
    sem_acento = unicodedata.normalize("NFKD", nome or "").encode("ascii", "ignore").decode("ascii")
    return " ".join(sem_acento.lower().split())
