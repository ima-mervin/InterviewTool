#interview_tool/__init__.py
from flask import Flask
import os
import psycopg2
from dotenv import load_dotenv
from flask_login import LoginManager

app = Flask(__name__)

# app secret key - necessary for forms
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')

# database secret key
load_dotenv()

# PRODUCTION
pgname = os.getenv('PGNAME')
pguser = os.getenv('PGUSER')
pgpw = os.getenv('PGPW')
pghost = os.getenv('PGHOST')
pgport = os.getenv('PGPORT')

'''
# TESTING
pgname = os.getenv('PGNAME_PERSONAL')
pguser = os.getenv('PGUSER_PERSONAL')
pgpw = os.getenv('PGPW_PERSONAL')
pghost = os.getenv('PGHOST_PERSONAL')
pgport = os.getenv('PGPORT_PERSONAL')
'''

### database setup ###
# database parameters
DATABASE = {'dbname': pgname,
            'user': pguser,
            'password': pgpw,
            'host': pghost,
            'port': pgport}

# function to connect to database
def connect_db():
    conn = psycopg2.connect(
        dbname=DATABASE['dbname'],
        user=DATABASE['user'],
        password=DATABASE['password'],
        host=DATABASE['host'],
        port=DATABASE['port'])
    return conn
        
### database setup ###

### login manager ###
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'user_pages.user_login'
### login manager ###

### blueprint registrations ###
from interview_tool.core.views import core
from interview_tool.error_pages.handlers import error_pages
from interview_tool.quiz_pages.views import quiz_pages
from interview_tool.user_pages.views import user_pages
app.register_blueprint(core)
app.register_blueprint(error_pages)
app.register_blueprint(quiz_pages)
app.register_blueprint(user_pages)
### blueprint registrations ###
