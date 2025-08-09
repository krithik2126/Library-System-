from passlib.context import CryptContext

# -------------------------------
# Password Hashing Context
# -------------------------------
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# -------------------------------
# Password Hasher Utility
# -------------------------------
class Hash:
    @staticmethod
    def bcrypt(password: str) -> str:
        """
        Hash a plain-text password using bcrypt.
        """
        return pwd_context.hash(password)

    @staticmethod
    def verify(hashed: str, plain: str) -> bool:
        """
        Verify that a plain-text password matches the hashed password.
        """
        return pwd_context.verify(plain, hashed)
