from sqlmodel import Session, select, update

from analytic.models.analytic_model import Analytics

def get_user_links(session:Session,user_id:int):
    statement = select(Analytics).where(Analytics.user_id == user_id)
    links = session.exec(statement=statement).all()
    return links

def get_link_by_alias(session:Session,alias:str):
    statement = select(Analytics).where(Analytics.alias == alias)
    link = session.exec(statement=statement).first()
    return link

def create_link(session:Session,link:str,alias:str,user_id:int):
    analytic = Analytics(link=link,alias=alias,user_id=user_id,count=0)
    session.add(analytic)
    session.commit()
    session.refresh(analytic)
    return analytic

def increment_link(session:Session,alias:str,link:str,user_id:int):
    if get_link_by_alias(session=session,alias=alias) is None:
        create_link(session=session,link=link,alias=alias,user_id=user_id)
    statement = update(Analytics).where(Analytics.alias == alias).values(count = Analytics.count + 1)
    session.exec(statement=statement)
    session.commit()

def delete_link(session:Session,alias:str):
    link = get_link_by_alias(session=session,alias=alias)
    if link is None:
        return False
    session.delete(link)
    session.commit()
    return True
