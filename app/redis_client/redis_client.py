import redis
import json

# Dockera bağlanması gerekiyor sonradan
r = redis.Redis(host='localhost', port=6379, decode_responses=True)

DEFAULT_TTL = 60*60*24

def cache_add(alias:str,link:str,userId:int,Id:int,ttl:int = DEFAULT_TTL):
    value = json.dumps({"link":link,"alias":alias,"userId":userId,"id":Id})
    r.set(f"alias:{alias}",value,ex=ttl)

def cache_get(alias: str) -> dict | None:
    data = r.get(f"link:{alias}")
    return json.loads(data) if data else None

def cache_delete(alias: str) -> None:
    r.delete(f"link:{alias}")

def stream_add_link(link):
    r.xadd(
        "analytics",
        {
            "link":link["link"],
            "alias":link["alias"],
            "userId":link["user_id"],
            "id":link["id"]
        },
        maxlen=100_000,
        approximate=True,
    )

def stream_add_user(user):
    r.xadd(
        "user",
        {
            "user_id":user["user_id"],
            "username":user["username"],
            "password":user["password"]
        },
        maxlen=100_000,
        approximate=True,
    )