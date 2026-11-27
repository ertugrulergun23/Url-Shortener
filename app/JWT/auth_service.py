from dotenv import load_dotenv
import os
import jwt
import datetime

load_dotenv()
secret_key = os.getenv("SECRET_KEY")

if not secret_key:
    raise ValueError("Secret-key cannot found")

class ExpiredToken(Exception):
    pass

class InvalidToken(Exception):
    pass


def generate_token(user_id:int):
    payload = {
        "user_id": user_id,
        "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=1),
        "iat": datetime.datetime.now(datetime.timezone.utc)
    }

    token = jwt.encode(payload, secret_key, algorithm="HS256")

    return token

def verify_token(token:str):
    try:
        decoded_date = jwt.decode(token,secret_key,algorithms=["HS256"])
        return decoded_date["user_id"]
    except jwt.ExpiredSignatureError:
        raise ExpiredToken("This token is expired")
    except jwt.InvalidTokenError:
        raise InvalidToken("Invalid Token")