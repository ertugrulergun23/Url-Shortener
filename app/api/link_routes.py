from fastapi import APIRouter,HTTPException,Header,Body
from fastapi.responses import RedirectResponse
from app.core.link_service import redirect_link_service,add_link_service,update_link_service,delete_link_service
from app.api.deps import SessionDep
from app.JWT.auth_service import verify_token
from app.api.schemas import LinkModel
from app.JWT.auth_service import ExpiredToken,InvalidToken
from app.core.link_service import LinkNotFoundError,AuthorizationError,AliasAlreadyExists
from typing import Annotated

router = APIRouter(
    prefix="/link",
    tags=["Link"]
)

@router.get("/{alias}")
def redirect(session:SessionDep,alias:str):
    try:
        url = redirect_link_service(session=session,alias=alias)
    except LinkNotFoundError:
        raise HTTPException(status_code=404,detail="Link cannot found")

    return RedirectResponse(url=url,status_code=302)

@router.post("/create")
def create(session:SessionDep,link:LinkModel,authorization:Annotated[str|None,Header()]=None):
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
        link = add_link_service(session=session,alias=link.alias,link=link.url,user_id=user_id)
    except AliasAlreadyExists:
        raise HTTPException(status_code=409,detail="This alias already exists")

    return link

@router.post("/update")
def update(session:SessionDep,link:LinkModel,authorization:Annotated[str|None,Header()]=None,alias:Annotated[str|None,Body()]=None):
    if alias is None:
        raise HTTPException(status_code=400,detail="Bad request")
    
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
        link = update_link_service(session=session,alias=alias,new_url=link.url,new_alias=link.alias,user_id=user_id)
    except LinkNotFoundError:
        raise HTTPException(status_code=404,detail="Link cannot found")
    except AuthorizationError:
        raise HTTPException(status_code=401,detail="Unauthorized user")

    return link

@router.delete("/delete")
def delete(session:SessionDep,authorization:Annotated[str|None,Header()]=None,alias:Annotated[str|None,Body()]=None):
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
        result = delete_link_service(session=session,alias=alias,user_id=user_id)
    except LinkNotFoundError:
        raise HTTPException(status_code=404,detail="Link cannot found")
    except AuthorizationError:
        raise HTTPException(status_code=401,detail="Unauthorized user")

    if not result:
        raise HTTPException(500,"Internal server error")
    return result