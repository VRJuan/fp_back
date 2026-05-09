import jwt
from datetime import datetime, timedelta, timezone
from app.core.config import config
from fastapi import HTTPException, status


def create_local_jwt(user_db):
    """
    Genera un JWT local, firmándolo con la SECRET_KEY y con una expiración de 60 minutos.
    """
    secret_key = config.JWT_SECRET_KEY  # en .env
    algorithm = config.JWT_ALGORITHM   # en .env
    expire_minutes = int(config.JWT_EXPIRE_MINUTES)  #  60 min en env

    
    expire = datetime.now(timezone.utc) + timedelta(minutes=expire_minutes)

    payload = {        
        "email": user_db.email,        
        "exp": int(expire.timestamp())  #  JWT usa timestamps en UNIX para la expiración
    }

    token = jwt.encode(payload, secret_key, algorithm=algorithm)
    return token

def decode_jwt(token: str):
    """
    Decodifica un token JWT y lanza excepciones si está expirado o es inválido.
    """
    secret_key = config.JWT_SECRET_KEY
    algorithm = config.JWT_ALGORITHM

    try:
        decoded_payload = jwt.decode(token, secret_key, algorithms=[algorithm])

        if "joining_date" in decoded_payload:
            decoded_payload["joining_date"] = datetime.fromisoformat(decoded_payload["joining_date"])

        return decoded_payload

    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expirado")

    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido")

    except jwt.DecodeError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Error al decodificar el token")

    except KeyError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Campo faltante en el token: {e}")