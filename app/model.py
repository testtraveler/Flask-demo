from sqlalchemy import create_engine
from dotenv import load_dotenv
import os
import logging

load_dotenv()

logging.basicConfig()
logging.getLogger('sqlalchemy.engine').setLevel(logging.DEBUG)

SQLALCHEMY_DATABASE_URI =os.environ.get('DATABASE_URI')
engine = create_engine(SQLALCHEMY_DATABASE_URI, echo=False)