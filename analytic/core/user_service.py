import bcrypt
from analytic.crud.user_crud import get_user,create_user,update_user,delete_user
from analytic.db.database import session_scope

DUMMY_HASH = bcrypt.hashpw(b"dummy_password", bcrypt.gensalt())

def authenticate_user(session,username:str,password:str):
    user = get_user(session,username)

    if user is None:
        bcrypt.checkpw(password.encode("utf-8"),DUMMY_HASH)
        return None

    if bcrypt.checkpw(password.encode("utf-8"),user.password.encode("utf-8")):
        return user.id
    else:
        return None


def create_user_service(data:dict):
    with session_scope() as session:
        user = create_user(session=session,username=data["username"],password=data["password"],user_id=data["user_id"])
        return user

def update_user_service(data:dict):
    with session_scope() as session:
        user = update_user(session=session,new_username=data["username"],new_password=data["password"],user_id=data["user_id"])
        return user

def delete_user_service(data:dict):
    with session_scope() as session:
        delete_user(session=session,user_id=data["user_id"])

def user_handler(data:dict):
    if data["type"] == "create":
        create_user_service(data=data)
    elif data["type"] == "update":
        update_user_service(data=data)
    elif data["type"] == "delete":
        delete_user_service(data=data)