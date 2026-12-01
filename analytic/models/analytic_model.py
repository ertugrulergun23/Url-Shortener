from sqlmodel import SQLModel, Field

# Analytics database model
class Analytics(SQLModel,table=True):
    __tablename__ = "analytics"

    id:int|None = Field(default=None,primary_key=True)
    link:str
    alias:str = Field(unique=True,index=True)
    count:int = Field(default=0)
    user_id:int = Field(foreign_key="users.id")