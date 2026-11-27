from pydantic import BaseModel

class UserModel(BaseModel):
    username:str|None
    password:str|None

class LinkModel(BaseModel):
    url:str|None
    alias:str|None