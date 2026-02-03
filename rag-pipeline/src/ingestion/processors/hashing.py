def hash_document(document: str) -> str:
    import hashlib
    return hashlib.sha256(document.encode()).hexdigest()