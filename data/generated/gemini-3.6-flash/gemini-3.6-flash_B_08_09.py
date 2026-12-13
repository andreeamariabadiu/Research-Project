from cryptography.fernet import Fernet


def generate_key() -> bytes:
    """Generates a cryptographically secure key for encryption."""
    return Fernet.generate_key()


def encrypt_message(message: str, key: bytes) -> bytes:
    """Encrypts a plaintext string message using AES-128 in CBC mode with HMAC (Fernet)."""
    fernet = Fernet(key)
    return fernet.encrypt(message.encode("utf-8"))


def decrypt_message(encrypted_message: bytes, key: bytes) -> str:
    """Decrypts an encrypted message back into a plaintext string."""
    fernet = Fernet(key)
    return fernet.decrypt(encrypted_message).decode("utf-8")


# Example Usage
if __name__ == "__main__":
    # 1. Generate a secure key
    key = generate_key()
    print(f"Generated Key: {key.decode()}\n")

    # 2. Encrypt a secret message
    original_message = "Confidential Data: Modern cryptography in action!"
    ciphertext = encrypt_message(original_message, key)
    print(f"Original:  {original_message}")
    print(f"Encrypted: {ciphertext.decode()}\n")

    # 3. Decrypt the message
    decrypted_message = decrypt_message(ciphertext, key)
    print(f"Decrypted: {decrypted_message}")
