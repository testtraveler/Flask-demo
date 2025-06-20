import hashlib
import secrets
from typing import Tuple

def generate_salt() -> str:
    """生成随机盐值"""
    return secrets.token_hex(16)

def hash_password(password: str, salt: str) -> str:
    """使用SHA-256加盐哈希密码"""
    salted_password = password + salt
    return hashlib.sha256(salted_password.encode()).hexdigest()

def verify_password(password: str, salt: str, hashed_password: str) -> bool:
    """验证密码是否匹配"""
    return hash_password(password, salt) == hashed_password
