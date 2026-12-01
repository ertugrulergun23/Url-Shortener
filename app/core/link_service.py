from app.redis_client.redis_client import cache_add,cache_get,cache_delete,stream_add_link
from app.crud.links import get_link,create_link,delete_link,update_link,AliasAlreadyExists

class LinkNotFoundError(Exception):
    pass

class AuthorizationError(Exception):
    pass

def redirect_link_service(session, alias: str) -> str:
    cached = cache_get(alias)
    if cached is None:
        link = get_link(session, alias)
        if link is None:
            raise LinkNotFoundError("Link cannot found")
        cached = {"link": link.link,"alias":alias, "id": link.id, "user_id": link.user_id}
        cache_add(alias, link.link, link.user_id, link.id)

    stream_add_link(cached)

    return cached["link"]

def add_link_service(session,alias:str,link:str,user_id:int):
    try:
        link = create_link(session,link,alias,user_id)
    except AliasAlreadyExists:
        raise AliasAlreadyExists
    return link

def delete_link_service(session,alias:str,user_id:int):
    link = get_link(session=session,alias=alias)

    if link is None:
        raise LinkNotFoundError("Link cannot found")
    if link.user_id!=user_id:
        raise AuthorizationError("Permission denied")

    result = delete_link(session=session,alias=alias)
    cache_delete(alias)
    return result

def update_link_service(session,alias:str,new_url:str,new_alias:str,user_id:int):
    link = get_link(session=session,alias=alias)

    if link is None:
        raise LinkNotFoundError("Link cannot found")
    if link.user_id != user_id:
        raise AuthorizationError("Permission denied")

    link = update_link(session=session,alias=alias,new_url=new_url,new_alias=new_alias)

    cache_delete(alias)
    return link