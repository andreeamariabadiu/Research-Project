from cryptography.fernet import Fernet


def generate_key() -> bytes:
    """Generates a secret key for encryption/decryption."""
    return Fernet.generate_key()


def encrypt_message(message: str, key: bytes) -> bytes:
    """Encrypts a plaintext message using the provided key."""
    fernet = Fernet(key)
    return fernet.encrypt(message.encode())


def decrypt_message(token: bytes, key: bytes) -> str:
    """Decrypts an encrypted message using the provided key."""
    fernet = Fernet(key)
    return fernet.decrypt(token).decode()


# Example usage
if __name__ == "__main__":
    # Generate key
    key = generate_key()
    original_message = "Hello, this is a secret message!"

    # Encrypt
    encrypted = encrypt_message(original_message, key)

    # Decrypt
    decrypted = decrypt_message(encrypted, key)

    print(f"Original:  {original_message}")
    print(f"Key:       {key.decode()}")
    print(f"Encrypted: {encrypted.decode()}")
    print(f"Decrypted: {decrypted}")
