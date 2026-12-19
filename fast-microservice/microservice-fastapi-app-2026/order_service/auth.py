from fastapi import Request, HTTPException, Depends
import jwt, os
import requests
from dotenv import load_dotenv
load_dotenv()


JWT_SECRET_KEY=os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM=os.getenv("JWT_ALGORITHM")
USER_SERVICE_URL=os.getenv("USER_SERVICE_URL")
PRODUCT_SERVICE_URL=os.getenv("PRODUCT_SERVICE_URL")


def getProductService(productId):
    apiUrl = f"{PRODUCT_SERVICE_URL}/one/{productId}"
    response = requests.get(apiUrl)
    if response.status_code != 200:
        return None
    product = response.json()
    return product



def getUserService(token:str):
    apiUrl = f"{USER_SERVICE_URL}/me"
    response = requests.get(apiUrl, headers={"Authorization": token})
    if response.status_code != 200:
        raise HTTPException(status_code=401, detail="You are un-authorized to access this")
    user = response.json()
    return user



def get_current_user(request:Request) -> dict:
    token = request.headers.get("authorization", None)

    if not token:
        raise HTTPException(status_code=401, detail="You are un-authorized to access this")

    try:
        jwt.decode(token, key=JWT_SECRET_KEY, algorithms=JWT_ALGORITHM)
        user = getUserService(token)
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token Expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid Token")


def get_admin_user(user:dict = Depends(get_current_user)) -> dict:
    if user.get("role", "user") != "admin":
        raise HTTPException(status_code=401, detail="You are un-authorized to access this")
    return user


