from sqlalchemy import create_engine
from dotenv import load_dotenv
import os

load_dotenv()

SQLALCHEMY_DATABASE_URI =os.environ.get('DATABASE_URI')
engine = create_engine(SQLALCHEMY_DATABASE_URI, echo=False)