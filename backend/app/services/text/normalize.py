def normalize_club_name(name: str) -> str:
    return " ".join(name.strip().lower().split())
