from fastapi import APIRouter,HTTPException,Header
from app.api.deps import SessionDep
from app.core.user_service import authenticate_user,create_user_service,update_user_service,delete_user_service
from app.JWT.auth_service import generate_token,verify_token
from app.api.schemas import UserModel
from typing import Annotated


router = APIRouter(
    prefix="/user",
    tags=["User"]
)

@router.post("/login")
def login(session:SessionDep,credentials:UserModel)->str:
    user = authenticate_user(session=session,username=credentials.username,password=credentials.password)

    if user is None:
        raise HTTPException(status_code=401,detail="Invalid username or password")
    
    token = generate_token(user.id)
    return token

@router.post("/creae")
def create(session:SessionDep,credentials:UserModel):
    user = create_user_service(session=session,username=credentials.username,password=credentials.password)

    if user is None:
        raise HTTPException(status_code=500, detail="Internal server error")

    token = generate_token(user_id=user.id)
    return token

@router.post("/update")
def update(session:SessionDep,credentials:UserModel,authorization:Annotated[str|None,Header()]=None):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Invalid request Format"
        )
    token = authorization.split(" ")[1]
    user_id = verify_token(token=token)

    user_id = update_user_service(session=session,user_id=user_id,new_username=credentials.username,new_password=credentials.password)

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
    user_id = verify_token(token=token)

    result = delete_user_service(session=session,user_id=user_id)

    if not result:
        raise HTTPException(status_code=500,detail="Internal server error")
    return result
