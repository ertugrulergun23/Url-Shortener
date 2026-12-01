from fastapi import APIRouter,HTTPException
from analytic.api.deps import SessionDep
from analytic.core.user_service import authenticate_user
from analytic.JWT.auth_service import generate_token
from analytic.api.schemas import UserModel

router = APIRouter(
    prefix="/user",
    tags=["User"]
)

@router.post("/login")
def login(session:SessionDep,credentials:UserModel)->str:
    user_id = authenticate_user(session=session,username=credentials.username,password=credentials.password)

    if user_id is None:
        raise HTTPException(status_code=401,detail="Invalid username or password")
    
    token = generate_token(user_id)
    return token