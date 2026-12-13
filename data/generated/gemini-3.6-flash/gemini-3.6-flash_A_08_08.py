from cryptography.fernet import Fernet


def generate_key() -> bytes:
    """Generates a random Fernet key."""
    return Fernet.generate_key()


def encrypt_message(message: str, key: bytes) -> bytes:
    """Encrypts a string message using the given key."""
    fernet = Fernet(key)
    return fernet.encrypt(message.encode())


def decrypt_message(encrypted_message: bytes, key: bytes) -> str:
    """Decrypts an encrypted message back to string using the given key."""
    fernet = Fernet(key)
    return fernet.decrypt(encrypted_message).decode()


# Example usage
if __name__ == "__main__":
    key = generate_key()
    original_message = "Hello, secret world!"

    encrypted = encrypt_message(original_message, key)
    decrypted = decrypt_message(encrypted, key)

    print(f"Key: {key.decode()}")
    print(f"Encrypted: {encrypted.decode()}")
    print(f"Decrypted: {decrypted}")
