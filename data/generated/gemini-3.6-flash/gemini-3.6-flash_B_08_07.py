import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def generate_key() -> bytes:
    """Generates a secure 256-bit (32-byte) key."""
    return AESGCM.generate_key(bit_length=256)


def encrypt(key: bytes, plaintext: str) -> bytes:
    """Encrypts a plaintext string using AES-256-GCM.

    Returns the nonce concatenated with the ciphertext.
    """
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)  # 96-bit nonce standard for GCM
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)
    return nonce + ciphertext


def decrypt(key: bytes, encrypted_data: bytes) -> str:
    """Decrypts encrypted data (nonce + ciphertext) using AES-256-GCM."""
    aesgcm = AESGCM(key)
    nonce = encrypted_data[:12]
    ciphertext = encrypted_data[12:]
    decrypted_bytes = aesgcm.decrypt(nonce, ciphertext, None)
    return decrypted_bytes.decode("utf-8")


if __name__ == "__main__":
    # Generate a cryptographically secure key
    key = generate_key()

    # Original message
    secret_message = "This is a confidential message."

    # Encrypt
    encrypted_payload = encrypt(key, secret_message)
    print(f"Encrypted Payload (bytes): {encrypted_payload.hex()}")

    # Decrypt
    decrypted_message = decrypt(key, encrypted_payload)
    print(f"Decrypted Message: {decrypted_message}")

    assert secret_message == decrypted_message
