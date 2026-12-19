import os
from dotenv import load_dotenv
load_dotenv()
class Settings:
    BOT_TOKEN=os.getenv('BOT_TOKEN','')
    ADMIN_USERNAME=os.getenv('ADMIN_USERNAME','admin')
    ADMIN_PASSWORD=os.getenv('ADMIN_PASSWORD','ChangeMe_12345')
    SECRET_KEY=os.getenv('SECRET_KEY','change-this-secret-before-deploy')
    DATABASE_URL=os.getenv('DATABASE_URL','sqlite:///./shopino.db')
    DEMO_MODE=os.getenv('DEMO_MODE','true').lower()=='true'
    SUPPORT_USERNAME=os.getenv('SUPPORT_USERNAME','')
    BRAND_NAME=os.getenv('BRAND_NAME','Demo')
    DELIVERY_FEE=int(os.getenv('DELIVERY_FEE','45000'))
    OPENING_HOURS=os.getenv('OPENING_HOURS','هر روز ۹ تا ۲۳')
settings=Settings()
