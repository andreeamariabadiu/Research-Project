from cryptography.fernet import Fernet


def generate_key() -> bytes:
    """Generates a fresh secret key for encryption."""
    return Fernet.generate_key()


def encrypt_message(message: str, key: bytes) -> bytes:
    """Encrypts a string message using the provided key."""
    cipher = Fernet(key)
    return cipher.encrypt(message.encode("utf-8"))


def decrypt_message(encrypted_message: bytes, key: bytes) -> str:
    """Decrypts an encrypted message using the provided key."""
    cipher = Fernet(key)
    return cipher.decrypt(encrypted_message).decode("utf-8")


# Example usage:
if __name__ == "__main__":
    key = generate_key()
    original_message = "Hello, World! Secret Message."

    encrypted = encrypt_message(original_message, key)
    decrypted = decrypt_message(encrypted, key)

    print(f"Key: {key.decode()}")
    print(f"Encrypted: {encrypted.decode()}")
    print(f"Decrypted: {decrypted}")
