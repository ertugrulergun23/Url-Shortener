from fastapi import APIRouter,HTTPException,Header,Body
from fastapi.responses import RedirectResponse
from app.core.link_service import redirect_link_service,add_link_service,update_link_service,delete_link_service
from app.api.deps import SessionDep
from app.JWT.auth_service import verify_token
from app.api.schemas import LinkModel
from typing import Annotated

router = APIRouter(
    prefix="/link",
    tags=["Link"]
)

@router.get("/{alias}")
def redirect(session:SessionDep,alias:str):
    url = redirect_link_service(session=session,alias=alias)

    return RedirectResponse(url=url,status_code=302)

@router.post("/create")
def create(session:SessionDep,link:LinkModel,authorization:Annotated[str|None,Header()]=None):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Invalid request Format"
        )
    token = authorization.split(" ")[1]
    user_id = verify_token(token=token)

    link = add_link_service(session=session,alias=link.alias,link=link.url,user_id=user_id)
    if link is None:
        return False
    return True

@router.post("/update")
def update(session:SessionDep,link:LinkModel,authorization:Annotated[str|None,Header()]=None,alias:Annotated[str|None,Body()]=None):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Invalid request Format"
        )
    token = authorization.split(" ")[1]
    user_id = verify_token(token=token)

    link = update_link_service(session=session,alias=alias,new_url=link.url,new_alias=link.alias,user_id=user_id)

    if link is None:
        return False
    return True

@router.delete("/delete")
def delete(session:SessionDep,authorization:Annotated[str|None,Header()]=None,alias:Annotated[str|None,Body()]=None):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Invalid request Format"
        )
    token = authorization.split(" ")[1]
    user_id = verify_token(token=token)

    result = delete_link_service(session=session,alias=alias,user_id=user_id)

    if not result:
        raise HTTPException(500,"Internal server error")
    return result