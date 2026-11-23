from cryptography.fernet import Fernet


def generate_key() -> bytes:
    """Generates a secure symmetric key."""
    return Fernet.generate_key()


def encrypt_message(message: str, key: bytes) -> bytes:
    """Encrypts a string message using the provided key."""
    fernet = Fernet(key)
    return fernet.encrypt(message.encode())


def decrypt_message(token: bytes, key: bytes) -> str:
    """Decrypts an encrypted token back into a string message using the provided key."""
    fernet = Fernet(key)
    return fernet.decrypt(token).decode()


# Example usage:
if __name__ == "__main__":
    # Generate a key
    key = generate_key()

    # Original message
    original_text = "Secret Message 123"

    # Encrypt
    encrypted_text = encrypt_message(original_text, key)

    # Decrypt
    decrypted_text = decrypt_message(encrypted_text, key)

    print(f"Original : {original_text}")
    print(f"Encrypted: {encrypted_text}")
    print(f"Decrypted: {decrypted_text}")
