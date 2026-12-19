

from sqlalchemy import Column, Integer, String, Boolean
from database import Base, engine
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()


def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)

def get_password_hash(password):
    return password_hash.hash(password)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    username = Column(String(100), unique=True)
    password = Column(String(100))
    role = Column(String(100))
    is_active = Column(Boolean, default=True)


def init_db():
    Base.metadata.create_all(bind=engine)
    