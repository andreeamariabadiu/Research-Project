import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def generate_key() -> bytes:
    """Generates a secure 256-bit key using cryptographically strong random bytes."""
    return AESGCM.generate_key(bit_length=256)


def encrypt_message(key: bytes, plaintext: str) -> bytes:
    """Encrypts a plaintext string using AES-256-GCM."""
    aesgcm = AESGCM(key)
    # Generate a cryptographically secure 96-bit (12-byte) nonce
    nonce = os.urandom(12)
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)
    # Prepends nonce to the ciphertext for use during decryption
    return nonce + ciphertext


def decrypt_message(key: bytes, encrypted_data: bytes) -> str:
    """Decrypts a ciphertext payload using AES-256-GCM."""
    aesgcm = AESGCM(key)
    nonce = encrypted_data[:12]
    ciphertext = encrypted_data[12:]
    plaintext = aesgcm.decrypt(nonce, ciphertext, None)
    return plaintext.decode("utf-8")


# Example Usage:
if __name__ == "__main__":
    key = generate_key()
    original_message = "Confidential message to encrypt."

    encrypted_payload = encrypt_message(key, original_message)
    decrypted_message = decrypt_message(key, encrypted_payload)

    print(f"Original : {original_message}")
    print(f"Encrypted: {encrypted_payload.hex()}")
    print(f"Decrypted: {decrypted_message}")
