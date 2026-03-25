from sqlalchemy import Column, ForeignKey, Integer, String
from database.database import Base

class Creator(Base):
    __tablename__ = "creators"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, nullable=False, unique=True)
    niche = Column(String, nullable=False)
    follower_count = Column(Integer, nullable=False)

class OutreachMessage(Base):
    __tablename__ = "outreach_message"

    id = Column(Integer, primary_key=True, index=True)
    creator_id = Column(Integer, ForeignKey("creators.id"), nullable=False)
    product_name = Column(String, nullable=False)
    generated_script = Column(String, nullable=False)
    status = Column(String, default="generated")