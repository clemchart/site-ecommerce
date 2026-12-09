from database import Base
from sqlalchemy import Column, Integer, String, ForeignKey

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    nom = Column(String(100), nullable=False)
    prenom = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)

class PendingUser(Base):
    __tablename__ = 'pending_users'

    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False)
    code = Column(Integer, nullable=False)
    expires_at = Column(Integer, nullable=False)

class RefreshToken(Base):
    __tablename__ = 'refresh_tokens'

    id = Column(Integer, primary_key=True)
    token = Column(String(255), unique=True, nullable=False)
    userid = Column(Integer, ForeignKey('users.id'), nullable=False)
    user_email = Column(String(255), ForeignKey('users.email'), nullable=False)