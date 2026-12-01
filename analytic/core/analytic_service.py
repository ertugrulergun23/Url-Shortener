from analytic.db.database import session_scope
from analytic.crud.analytic_crud import increment_link,get_link_by_alias,get_user_links,delete_link


def process_click_link(data:dict):
    with session_scope() as session:
        increment_link(
            session=session,
            alias=data["alias"],
            link=data["link"],
            user_id=data["user_id"]
        )

def get_user_links_service(session,user_id:int):
    links = get_user_links(session=session,user_id=user_id)
    return links


def get_link_by_alias_service(session,alias:str):
    link = get_link_by_alias(session=session,alias=alias)
    return link

def delete_link_service(session,alias:str):
    result = delete_link(session=session,alias=alias)
    return result



