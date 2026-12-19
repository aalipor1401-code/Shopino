import hashlib, secrets, hmac
def hash_password(password: str) -> str:
    salt=secrets.token_hex(16)
    digest=hashlib.pbkdf2_hmac('sha256',password.encode(),salt.encode(),310000).hex()
    return f'pbkdf2_sha256${salt}${digest}'
def verify_password(password: str, stored: str) -> bool:
    try:
        algorithm,salt,digest=stored.split('$',2)
        if algorithm!='pbkdf2_sha256': return False
        candidate=hashlib.pbkdf2_hmac('sha256',password.encode(),salt.encode(),310000).hex()
        return hmac.compare_digest(candidate,digest)
    except (ValueError,TypeError): return False
