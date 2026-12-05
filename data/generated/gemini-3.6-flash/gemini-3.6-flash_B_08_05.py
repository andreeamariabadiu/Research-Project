from cryptography.fernet import Fernet


def generate_key() -> bytes:
    """Generates a secure key using a cryptographically secure random number generator."""
    return Fernet.generate_key()


def encrypt_message(message: str, key: bytes) -> bytes:
    """Encrypts a string message using AES-128 in CBC mode with HMAC authentication."""
    fernet = Fernet(key)
    return fernet.encrypt(message.encode("utf-8"))


def decrypt_message(token: bytes, key: bytes) -> str:
    """Decrypts the ciphertext back to the original string message."""
    fernet = Fernet(key)
    return fernet.decrypt(token).decode("utf-8")


# Demonstration
if __name__ == "__main__":
    # 1. Generate a secure key
    key = generate_key()

    # 2. Define secret message
    original_message = "Confidential Data: AES Encryption with HMAC Verification"

    # 3. Encrypt the message
    encrypted_msg = encrypt_message(original_message, key)

    # 4. Decrypt the message
    decrypted_msg = decrypt_message(encrypted_msg, key)

    print(f"Key: {key.decode()}")
    print(f"Encrypted Token: {encrypted_msg.decode()}")
    print(f"Decrypted Message: {decrypted_msg}")
