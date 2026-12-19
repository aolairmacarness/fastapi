from fastapi import Request, HTTPException, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import User
import jwt, os

JWT_SECRET_KEY=os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM=os.getenv("JWT_ALGORITHM")



def get_current_user(request:Request, db:Session = Depends(get_db)) -> User:
    token = request.headers.get("authorization", None)
    if not token:
        raise HTTPException(status_code=401, detail="You are un-authorized to access this")

    try:
        paylod = jwt.decode(token, key=JWT_SECRET_KEY, algorithms=JWT_ALGORITHM)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token Expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid Token")

    if paylod.get("id"):
        user = db.query(User).filter(User.id == paylod.get("id")).first()
        if not user or not user.is_active:
            raise HTTPException(status_code=401, detail="You are un-authorized to access this")

        return user

    raise HTTPException(status_code=401, detail="You are un-authorized to access this")


def get_admin_user(user:User = Depends(get_current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(status_code=401, detail="You are un-authorized to access this")
    return user


