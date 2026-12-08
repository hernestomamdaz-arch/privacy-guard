import hashlib


def sha256_file(filepath, chunk_size=65536):
    """SHA-256 leyendo por bloques (no carga el archivo entero en memoria)."""
    sha = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(chunk_size), b""):
                sha.update(chunk)
        return sha.hexdigest()
    except OSError:
        return None
