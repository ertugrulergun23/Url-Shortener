from fastapi import HTTPException
from sqlmodel import Session, select
from sqlalchemy.exc import IntegrityError

from app.models.link import Link

class AliasAlredyExists(Exception):
    pass

# Link model CRUD functions

def create_link(session: Session,url:str,alias:str,user_id:int) -> Link:
    link = Link(link=url,alias=alias,user_id=user_id)
    session.add(link)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise AliasAlredyExists(alias)
    session.refresh(link)
    return link

def get_link(session: Session, alias:str) -> Link:
    statement = select(Link).where(Link.alias==alias)
    link = session.exec(statement).first()
    if link is None:
        raise HTTPException(status_code=404, detail="Link not found")
    return link

def get_user_links(session:Session,user_id:int):
    statement = select(Link).where(Link.user_id==user_id)
    user_links = session.exec(statement=statement).all()
    return user_links

def update_link(session:Session, alias:str, new_url:str|None = None, new_alias:str|None = None) -> Link:
    link = get_link(session, alias)

    if new_url is not None :
        link.link = new_url

    if new_alias is not None :
        link.alias = new_alias
        
    session.add(link)

    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise AliasAlredyExists(new_alias)
    
    session.refresh(link)
    return link


def delete_link(session: Session, alias: str) -> Link:
    link = get_link(session, alias)
    if link is None:
        return False
    session.delete(link)
    session.commit()
    return True
