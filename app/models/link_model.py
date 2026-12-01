from sqlmodel import SQLModel, Field

# Links database model
class Link(SQLModel,table=True):
    __tablename__ = "links"

    id:int|None = Field(default=None,primary_key=True)
    link:str
    alias:str = Field(unique=True,index=True)
    user_id:int = Field(foreign_key="users.id")