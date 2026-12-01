import bcrypt
from app.crud.users import get_user,create_user,update_user,delete_user
from app.redis_client.redis_client import stream_add_user

DUMMY_HASH = bcrypt.hashpw(b"dummy_password", bcrypt.gensalt())

class UserNotFoundError(Exception):
    pass

def authenticate_user(session,username:str,password:str):
    user = get_user(session,username)

    if user is None:
        bcrypt.checkpw(password.encode("utf-8"),DUMMY_HASH)
        return None

    if bcrypt.checkpw(password.encode("utf-8"),user.password.encode("utf-8")):
        return user.id
    else:
        return None


def create_user_service(session,username:str,password:str):
    password = bcrypt.hashpw(password.encode("utf-8"),bcrypt.gensalt()).decode("utf-8")
    user = create_user(session,username,password)
    if user is None:
        return None
    stream_add_user({"user_id":user.id,"username":user.username,"password":user.password,"type":"create"})
    return user.id

def update_user_service(session,user_id:int,new_username:str,new_password:str):
    if new_password is not None:
        new_password = bcrypt.hashpw(new_password.encode(),bcrypt.gensalt()).decode()
    user = update_user(session=session,user_id=user_id,new_username=new_username,new_password=new_password)

    if user is None:
        raise UserNotFoundError("User cannot found")
    
    stream_add_user({"user_id":user.id,"username":user.username,"password":user.password,"type":"update"})
    return user.id


def delete_user_service(session,user_id:int):
    result = delete_user(session,user_id=user_id)
    if result:
        stream_add_user({"user_id":user_id,"username":"None","password":"None","type":"delete"})
    return result



