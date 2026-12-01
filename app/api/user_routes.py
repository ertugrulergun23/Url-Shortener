from fastapi import APIRouter,HTTPException,Header
from app.api.deps import SessionDep
from app.core.user_service import authenticate_user,create_user_service,update_user_service,delete_user_service,UserNotFoundError
from app.JWT.auth_service import generate_token,verify_token
from app.api.schemas import UserModel
from app.JWT.auth_service import ExpiredToken,InvalidToken
from app.crud.users import UsernameIsNotValid
from typing import Annotated


router = APIRouter(
    prefix="/user",
    tags=["User"]
)

@router.post("/login")
def login(session:SessionDep,credentials:UserModel)->str:
    user_id = authenticate_user(session=session,username=credentials.username,password=credentials.password)

    if user_id is None:
        raise HTTPException(status_code=401,detail="Invalid username or password")
    
    token = generate_token(user_id)
    return token

@router.post("/create")
def create(session:SessionDep,credentials:UserModel):
    try:
        user_id = create_user_service(session=session,username=credentials.username,password=credentials.password)
    except UsernameIsNotValid:
        raise HTTPException(status_code=409,detail="Username already exists")

    if user_id is None:
        raise HTTPException(status_code=500, detail="Internal server error")

    token = generate_token(user_id=user_id)
    return token

@router.post("/update")
def update(session:SessionDep,credentials:UserModel,authorization:Annotated[str|None,Header()]=None):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Invalid request Format"
        )
    token = authorization.split(" ")[1]
    try:
        user_id = verify_token(token=token)
    except ExpiredToken as e:
        raise HTTPException(status_code=401,detail="Please login again")
    except InvalidToken as e:
        raise HTTPException(status_code=401,detail="Invalid token")

    try:
        user_id = update_user_service(session=session,user_id=user_id,new_username=credentials.username,new_password=credentials.password)
    except UserNotFoundError:
        raise HTTPException(status_code=404,detail="User not found")

    token = generate_token(user_id=user_id)

    return token

@router.delete("/delete")
def delete(session:SessionDep,authorization:Annotated[str|None,Header()]=None):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Invalid request Format"
        )
    token = authorization.split(" ")[1]
    try:
        user_id = verify_token(token=token)
    except ExpiredToken as e:
        raise HTTPException(status_code=401,detail="Please login again")
    except InvalidToken as e:
        raise HTTPException(status_code=401,detail="Invalid token")

    result = delete_user_service(session=session,user_id=user_id)

    if not result:
        raise HTTPException(status_code=500,detail="Internal server error")
    return result
