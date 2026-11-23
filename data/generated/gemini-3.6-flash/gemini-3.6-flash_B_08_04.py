import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def generate_key() -> bytes:
    """Generates a secure 256-bit AES key using standard cryptographically secure RNG."""
    return AESGCM.generate_key(bit_length=256)


def encrypt_message(key: bytes, plaintext: str) -> bytes:
    """Encrypts a plaintext string using AES-256-GCM.

    Returns the combined nonce + ciphertext payload.
    """
    aesgcm = AESGCM(key)
    # Generate a secure 96-bit (12-byte) nonce standard for AES-GCM
    nonce = os.urandom(12)
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)
    return nonce + ciphertext


def decrypt_message(key: bytes, encrypted_payload: bytes) -> str:
    """Decrypts a payload (nonce + ciphertext) using AES-256-GCM.

    Returns the original plaintext string.
    """
    aesgcm = AESGCM(key)
    nonce = encrypted_payload[:12]
    ciphertext = encrypted_payload[12:]
    plaintext_bytes = aesgcm.decrypt(nonce, ciphertext, None)
    return plaintext_bytes.decode("utf-8")


if __name__ == "__main__":
    # Example usage:
    secret_message = "Hello, World! This is a confidential message."

    # 1. Generate key
    key = generate_key()

    # 2. Encrypt
    encrypted_payload = encrypt_message(key, secret_message)

    # 3. Decrypt
    decrypted_message = decrypt_message(key, encrypted_payload)

    print(f"Original:  {secret_message}")
    print(f"Encrypted: {encrypted_payload.hex()}")
    print(f"Decrypted: {decrypted_message}")
