"""Academic security primitives; not a de-identification guarantee."""
import re
import time
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, InvalidHashError
from cryptography.fernet import Fernet

hasher=PasswordHasher()
ROLES={"reader","operator","admin"}
def hash_password(password):
    if not 12<=len(password)<=256: raise ValueError("password length")
    return hasher.hash(password)
def verify_password(encoded,password):
    if len(password)>256: return False
    try: return hasher.verify(encoded,password)
    except (VerificationError,InvalidHashError): return False
def issue_token(subject,role,secret):
    if role not in ROLES or len(secret.encode())<32 or not subject: raise ValueError("invalid token configuration")
    now=int(time.time())
    return jwt.encode({"sub":subject,"role":role,"iat":now,"exp":now+900,"iss":"medluna-local","aud":"medluna-api"},secret,algorithm="HS256")
def read_token(token,secret):
    if len(secret.encode())<32: raise ValueError("invalid secret")
    claims=jwt.decode(token,secret,algorithms=["HS256"],issuer="medluna-local",audience="medluna-api",options={"require":["sub","role","iat","exp","iss","aud"]})
    if claims["role"] not in ROLES: raise ValueError("invalid role")
    return claims
def encrypt_text(text,key):
    return Fernet(key).encrypt(text.encode())
def decrypt_text(data,key):
    return Fernet(key).decrypt(data).decode()
def redact(text):
    text=re.sub(r"(?im)^(\s*(?:patient name|patient id|address|phone|email|date of birth)\s*:)\s*[^\n]+",r"\1 [REDACTED]",text)
    text=re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}","[EMAIL]",text)
    return re.sub(r"(?<!\d)(?:\+91[- ]?)?[6-9]\d{9}(?!\d)","[PHONE]",text)
def valid_signature(name,data):
    ext=name.lower().rsplit(".",1)[-1]
    signatures={"pdf":(b"%PDF-",),"png":(b"\x89PNG\r\n\x1a\n",),"jpg":(b"\xff\xd8\xff",),"jpeg":(b"\xff\xd8\xff",),"tif":(b"II*\x00",b"MM\x00*"),"tiff":(b"II*\x00",b"MM\x00*")}
    if ext=="webp": return data[:4]==b"RIFF" and data[8:12]==b"WEBP"
    return any(data.startswith(s) for s in signatures.get(ext,()))
def suspicious_instruction(text):
    return bool(re.search(r"ignore (?:all |the )?(?:previous|prior) instructions|system prompt|reveal (?:the )?secret|override (?:the )?instructions",text,re.I))
