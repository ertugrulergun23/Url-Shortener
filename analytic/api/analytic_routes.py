from fastapi import APIRouter,HTTPException,Header
from analytic.api.deps import SessionDep
from analytic.JWT.auth_service import verify_token
from analytic.core.analytic_service import get_link_by_alias_service,get_user_links_service,delete_link_service
from analytic.JWT.auth_service import InvalidToken,ExpiredToken
from typing import Annotated

router = APIRouter(
    prefix="/analytic",
    tags=["Analytic"]
)

@router.get("/my-links")
def get_my_link(session:SessionDep,authorization:Annotated[str|None,Header()]=None):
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

    links = get_user_links_service(session=session,user_id=user_id)

    if links is None:
        raise HTTPException(status_code=404,detail="Links cannot found")

    return links

@router.get("/{alias}")
def get_link(session:SessionDep,alias:str,authorization:Annotated[str|None,Header()]=None):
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

    link = get_link_by_alias_service(session=session,alias=alias)

    if link is None:
        raise HTTPException(status_code=404,detail="Link cannot found")

    if link.user_id != user_id:
        raise HTTPException(status_code=401,detail="Unauthorized user")

    return link

@router.delete("/delete/{alias}")
def delete_link(session:SessionDep,alias:str,authorization:Annotated[str|None,Header()]=None):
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

    link = get_link_by_alias_service(session=session,alias=alias)
    if link is None:
        raise HTTPException(status_code=404,detail="Links cannot found")
    
    if link.user_id != user_id:
        raise HTTPException(status_code=401,detail="Unauthorized user")

    delete_link_service(session=session,alias=alias)