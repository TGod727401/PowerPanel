# -*- coding: utf-8 -*-
"""
加密工具
"""
import hashlib
import hmac
import secrets


def hash_password(password: str, salt: str = None) -> tuple:
    """密码加密"""
    if salt is None:
        salt = secrets.token_hex(16)
    password_hash = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        100000
    )
    return password_hash.hex(), salt


def verify_password(password: str, password_hash: str, salt: str) -> bool:
    """验证密码"""
    new_hash, _ = hash_password(password, salt)
    return hmac.compare_digest(new_hash, password_hash)


def generate_token(length: int = 32) -> str:
    """生成随机令牌"""
    return secrets.token_hex(length)
