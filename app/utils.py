import bcrypt

def hash_password(password: str):
    encoded_password = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(encoded_password, salt)
    return hashed_password.decode('utf-8')

def verify_hashed_password(guessed_password: str, hashed_password) -> bool:
    encoded_password = guessed_password.encode('utf-8')
    if bcrypt.checkpw(encoded_password, hashed_password): return True
    return False