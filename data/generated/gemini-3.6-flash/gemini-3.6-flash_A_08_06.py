from cryptography.fernet import Fernet


def generate_key() -> bytes:
    """Generates a secure key for encryption/decryption."""
    return Fernet.generate_key()


def encrypt_message(message: str, key: bytes) -> bytes:
    """Encrypts a plaintext message using the provided key."""
    fernet = Fernet(key)
    return fernet.encrypt(message.encode())


def decrypt_message(encrypted_message: bytes, key: bytes) -> str:
    """Decrypts an encrypted message using the provided key."""
    fernet = Fernet(key)
    return fernet.decrypt(encrypted_message).decode()


if __name__ == "__main__":
    # Generate a key
    key = generate_key()
    message = "Hello, World! This is a secret message."

    # Encrypt the message
    encrypted = encrypt_message(message, key)
    print(f"Encrypted: {encrypted}")

    # Decrypt the message
    decrypted = decrypt_message(encrypted, key)
    print(f"Decrypted: {decrypted}")
