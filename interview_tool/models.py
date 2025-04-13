#models.py
from flask_login import UserMixin, LoginManager
from interview_tool import login_manager, connect_db

# function to load user
@login_manager.user_loader
def load_user(username):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id=%s", (username,))
    user_data = cur.fetchone()
    cur.close()
    conn.close()
    if user_data:
        return User(*user_data)
    return None

# object: User
class User(UserMixin):
    def __init__(self, user_id, username, password, name_first, name_last, email, school, job_titles, date_joined):
        self.id = user_id
        self.username = username
        self.password = password
        self.name_first = name_first
        self.name_last = name_last
        self.email = email
        self.school = school
        self.job_titles = job_titles
        self.date_joined = date_joined
        
    def get_id(self):
        return self.id

'''
# object: Question
class Question():
    def __init__(self, question_id, topic, question, answer):
        self.id = question_id
        self.topic = topic
        self.question = question
        self.answer = answer
    
    def get_id(self):
        return self.id
    
# object: Open Ended Question
class OpenQuestion():
    def __init__(self, question_id, topic, question, answer):
        self.id = question_id
        self.topic = topic
        self.question = question
        self.answer = answer
    
    def get_id(self):
        return self.id
'''
