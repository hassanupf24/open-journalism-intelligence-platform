"""Tests for core security module."""

import pytest
from core.security import encrypt_data, decrypt_data, hash_data, generate_key


class TestEncryption:
    """Test encryption functionality."""
    
    def test_encrypt_decrypt_roundtrip(self):
        key, salt = generate_key("test_password")
        original = b"This is sensitive data"
        
        encrypted = encrypt_data(original, key)
        decrypted = decrypt_data(encrypted, key)
        
        assert decrypted == original
        assert encrypted != original
    
    def test_different_keys_produce_different_ciphertext(self):
        key1, _ = generate_key("password1")
        key2, _ = generate_key("password2")
        
        data = b"Test data"
        encrypted1 = encrypt_data(data, key1)
        encrypted2 = encrypt_data(data, key2)
        
        assert encrypted1 != encrypted2


class TestHashing:
    """Test hashing functionality."""
    
    def test_sha256_hash(self):
        data = b"test data"
        hash1 = hash_data(data, "sha256")
        hash2 = hash_data(data, "sha256")
        
        assert hash1 == hash2
        assert len(hash1) == 64  # SHA256 hex digest length
    
    def test_different_data_different_hash(self):
        hash1 = hash_data(b"data1")
        hash2 = hash_data(b"data2")
        
        assert hash1 != hash2
    
    def test_sha512_hash(self):
        data = b"test data"
        hash_result = hash_data(data, "sha512")
        
        assert len(hash_result) == 128  # SHA512 hex digest length
