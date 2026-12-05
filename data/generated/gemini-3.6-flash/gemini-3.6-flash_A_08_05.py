from cryptography.fernet import Fernet


def generate_key() -> bytes:
    """Generates a new Fernet key."""
    return Fernet.generate_key()


def encrypt_message(message: str, key: bytes) -> bytes:
    """Encrypts a text message using the provided key."""
    fernet = Fernet(key)
    return fernet.encrypt(message.encode())


def decrypt_message(encrypted_message: bytes, key: bytes) -> str:
    """Decrypts an encrypted message using the provided key."""
    fernet = Fernet(key)
    return fernet.decrypt(encrypted_message).decode()


# Example Usage:
if __name__ == "__main__":
    key = generate_key()
    original_message = "Hello, World! This is a secret message."

    # Encrypt
    encrypted = encrypt_message(original_message, key)
    print(f"Encrypted: {encrypted}")

    # Decrypt
    decrypted = decrypt_message(encrypted, key)
    print(f"Decrypted: {decrypted}")
