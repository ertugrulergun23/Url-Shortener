from sqlmodel import SQLModel, Field

# User's database model
# role silinecek
class User(SQLModel,table=True):
    __tablename__ = "users"

    id:int|None = Field(default=None,primary_key=True)
    username:str = Field(unique=True,index=True)
    password:str 