import hashlib
import hmac
import os
from dataclasses import dataclass, field

from blog.person.name import Name
from blog.uuid import UUID


@dataclass(frozen=True)
class User:
    uuid: UUID
    username: str
    hashed_password: str = field(repr=False)
    name: Name

    SCRYPT_N = 2**14
    SCRYPT_R = 8
    SCRYPT_P = 1

    @classmethod
    def _hash(
        cls,
        password: str,
        salt: bytes | None = None,
        n: int = SCRYPT_N,
        r: int = SCRYPT_R,
        p: int = SCRYPT_P,
    ) -> str:
        actual_salt = salt if salt is not None else os.urandom(16)
        digest = hashlib.scrypt(password.encode(), salt=actual_salt, n=n, r=r, p=p)
        return f"scrypt${n}${r}${p}${actual_salt.hex()}${digest.hex()}"

    @classmethod
    def create_from(cls, username: str, password: str, name: Name) -> "User":
        uuid = UUID.random()
        return cls(uuid, username, cls._hash(password), name)

    def check_password(self, password: str) -> bool:
        if self.hashed_password.startswith("scrypt$"):
            parts = self.hashed_password.split("$")
            if len(parts) != 6:
                return False
            _, raw_n, raw_r, raw_p, salt_hex, _ = parts
            recomputed = self._hash(
                password,
                salt=bytes.fromhex(salt_hex),
                n=int(raw_n),
                r=int(raw_r),
                p=int(raw_p),
            )
            return hmac.compare_digest(self.hashed_password, recomputed)

        # Обратная совместимость со старыми sha256-хешами
        legacy_hash = hashlib.sha256(f"{self.uuid}{password}".encode()).hexdigest()
        return hmac.compare_digest(self.hashed_password, legacy_hash)

    def __str__(self) -> str:
        return f"Пользователь {self.username}: {self.name}"
