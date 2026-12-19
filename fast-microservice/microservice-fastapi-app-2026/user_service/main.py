from fastapi import FastAPI, Request, HTTPException, Depends
from models import init_db, User, get_password_hash, verify_password
from database import get_db
from auth import get_current_user, get_admin_user
from dtos import UserRegisterDto, UserLoginDto, UserResponse
from sqlalchemy.orm import Session
import jwt, os
from datetime import datetime, timedelta

from dotenv import load_dotenv
load_dotenv()

JWT_SECRET_KEY=os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM=os.getenv("JWT_ALGORITHM")
JWT_EXPIRE_MINUTES=os.getenv("JWT_EXPIRE_MINUTES", "15")

app = FastAPI(
    title="User Service Application",
    description="Here we have apis to auth the user like login, register and me"
)


init_db()



@app.get("/health", status_code=200)
def health():
    return {"status":"OK"}


@app.post("/signup", status_code=201, response_model=UserResponse)
def register(user:UserRegisterDto, db:Session = Depends(get_db)):
    "Register New User"
    isUser = db.query(User).filter(User.username == user.username).first()
    if isUser:
        raise HTTPException(status_code=400, detail={"error":"This username already exist"})

    user = User(
        name = user.name,
        username = user.username,
        password = get_password_hash(user.password),
        role = "user"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return user


@app.post("/login", status_code=201)
def login(user:UserLoginDto, db:Session = Depends(get_db)):
    "Login User"
    isUser = db.query(User).filter(User.username == user.username).first()
    if not isUser:
        return HTTPException(status_code=400, detail={"error":"This username does not exist"})

    if not verify_password(user.password, isUser.password):
        return HTTPException(status_code=400, detail={"error":"You entered wrong password"})

    now = datetime.now()
    exp = now + timedelta(minutes=int(JWT_EXPIRE_MINUTES))
    payload = {
        "id":isUser.id,
        "username": isUser.username,
        "name":isUser.name,
        "role":isUser.role,
        "exp": exp
    }

    token = jwt.encode(payload, key=JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    userObj = isUser.__dict__
    userObj.pop("password")
    return {"token": token, **userObj}


@app.get("/me", response_model=UserResponse)
def me(user:User = Depends(get_current_user)):
    return user
 

@app.get("/users", response_model=list[UserResponse])
def get_all_user(user:User = Depends(get_admin_user), db:Session = Depends(get_db)):
    allUsers = db.query(User).all()
    return allUsers



