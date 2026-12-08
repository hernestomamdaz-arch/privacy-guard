import os

from core.hashing import sha256_file
from core.paths import HASH_DB_PATH


class HashDB:
    def __init__(self, db_path=HASH_DB_PATH):
        self.hashes = set()
        if os.path.exists(db_path):
            with open(db_path, "r", encoding="utf-8") as f:
                for line in f:
                    h = line.strip().lower()
                    if h and len(h) == 64:
                        self.hashes.add(h)

    def file_sha256(self, filepath):
        return sha256_file(filepath)

    def is_known_malicious(self, filepath=None, sha256=None):
        h = sha256 or (self.file_sha256(filepath) if filepath else None)
        return h is not None and h in self.hashes
