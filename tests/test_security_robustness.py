import time
import jwt
import pytest
from medluna.security import read_token,valid_signature,redact
SECRET="synthetic-secret-for-tests-only-123456"
@pytest.mark.parametrize("change",[{"exp":1},{"aud":"other"},{"iss":"other"},{"role":"superuser"}])
def test_invalid_claims(change):
    claims={"sub":"synthetic","role":"reader","iat":int(time.time()),"exp":int(time.time())+60,"aud":"medluna-api","iss":"medluna-local"}
    claims.update(change)
    with pytest.raises((jwt.PyJWTError,ValueError)):
        read_token(jwt.encode(claims,SECRET,algorithm="HS256"),SECRET)
def test_unsigned_token():
    with pytest.raises(jwt.PyJWTError):
        read_token(jwt.encode({"sub":"synthetic"},key="",algorithm="none"),SECRET)
@pytest.mark.parametrize("name,data",[("x.pdf",b""),("x.png",b"%PDF-1.7"),("x.jpg",b"GIF89a"),("x.webp",b"RIFF"),("x.exe",b"%PDF-1.7")])
def test_malformed_signature(name,data):
    assert not valid_signature(name,data)
def test_redaction_preserves_next_line():
    assert "Hemoglobin: 12 g/dL" in redact("Patient Name: Synthetic Person\nHemoglobin: 12 g/dL")
