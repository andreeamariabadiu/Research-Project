import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


class CryptoManager:

    @staticmethod
    def generate_key() -> bytes:
        """Generates a cryptographically secure 256-bit AES key."""
        return AESGCM.generate_key(bit_length=256)

    @staticmethod
    def encrypt(message: str, key: bytes) -> bytes:
        """Encrypts a string message using AES-256-GCM.

        Returns a single byte string containing the 12-byte nonce
        prepended to the ciphertext.
        """
        aesgcm = AESGCM(key)
        nonce = os.urandom(12)  # Secure 96-bit nonce for GCM
        ciphertext = aesgcm.encrypt(nonce, message.encode("utf-8"), None)
        return nonce + ciphertext

    @staticmethod
    def decrypt(encrypted_data: bytes, key: bytes) -> str:
        """Decrypts combined (nonce + ciphertext) back into the original string message."""
        aesgcm = AESGCM(key)
        nonce = encrypted_data[:12]
        ciphertext = encrypted_data[12:]
        decrypted_bytes = aesgcm.decrypt(nonce, ciphertext, None)
        return decrypted_bytes.decode("utf-8")


# Example Usage:
if __name__ == "__main__":
    # 1. Generate key
    key = CryptoManager.generate_key()

    # 2. Encrypt message
    original_message = "Hello, World! This is a secret message."
    encrypted_payload = CryptoManager.encrypt(original_message, key)

    # 3. Decrypt message
    decrypted_message = CryptoManager.decrypt(encrypted_payload, key)

    print(f"Original:  {original_message}")
    print(f"Encrypted: {encrypted_payload.hex()}")
    print(f"Decrypted: {decrypted_message}")
