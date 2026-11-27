from fastapi import HTTPException
from sqlmodel import Session, select

from app.models.user import User

class UsernameIsNotValid(Exception):
    pass

# User model CRUD functions

def create_user(session: Session,username:str,password:str) -> User:
    user = get_user(session=session,username=username)

    if user is not None:
        raise UsernameIsNotValid("Kullanici adi uygun degil")

    user = User(username=username,password=password)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def get_user(session: Session, username:str) -> User:
    statement = select(User).where(User.username == username)
    user = session.exec(statement=statement).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user

def get_user_by_id(session:Session,user_id:int)->User:
    user = session.get(User,user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user

def update_user(session: Session, user_id: int,new_username:str|None = None,new_password:str|None = None) -> User:
    user = get_user_by_id(session,user_id=user_id)

    if user is None:
        return None

    if new_username is not None :
        user.username = new_username

    if new_password is not None :
        user.password = new_password

    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def delete_user(session: Session, user_id:int) -> User:
    user = get_user_by_id(session, user_id=user_id)
    if user is None:
        return False
    session.delete(user)
    session.commit()
    return True

