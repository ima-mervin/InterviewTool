# user_pages/views.py
from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, current_user, logout_user, login_required
user_pages = Blueprint('user_pages', __name__)
from interview_tool.user_pages.forms import UserRegistrationForm, UserLoginForm, UserUpdateForm
from interview_tool import connect_db
from datetime import date
# password hashing disabled for prototype (errors with transitioning data)
from werkzeug.security import generate_password_hash, check_password_hash
from interview_tool.models import User
import pandas as pd

# function to reset question confidences
@login_required
def apply_confidences(reset=False):
    '''
    Use Cases:
        - "Account Creation"
        - "New Questions Added":
            - update manually
            - update on login
        - "User Reset" when reset==True
    '''
    # get associated data
    user_id = current_user.id
    conn = connect_db()
    cur = conn.cursor()
    # users_questions table
    cur.execute('SELECT * FROM users_questions WHERE user_id=%s', (user_id,))
    user_data = cur.fetchall()
    # users_open_qeustions table
    cur.execute('SELECT * FROM users_open_questions WHERE user_id=%s', (user_id,))
    user_open_data = cur.fetchall()
    # questions table
    cur.execute('SELECT id FROM questions')
    question_data = cur.fetchall()
    # open_questions table
    cur.execute('SELECT id FROM open_questions')
    open_question_data = cur.fetchall()
    cur.close()
    conn.close()
    question_ids = [question_id[0] for question_id in question_data]
    open_question_ids = [open_question_id[0] for open_question_id in open_question_data]
    
    # new user - initialize the questions as red
    if len(user_data) == 0:
        conn = connect_db()
        cur = conn.cursor()
        # regular questions
        for question_id in question_ids:
            cur.execute('INSERT INTO users_questions (user_id, question_id, confidence) VALUES (%s, %s, %s)',
                        (user_id, question_id, 'red'))
        # open ended questions
        for open_question_id in open_question_ids:
            cur.execute('INSERT INTO users_open_questions (user_id, open_question_id, confidence) VALUES (%s, %s, %s)',
                        (user_id, open_question_id, 'red'))
        conn.commit()
        cur.close()
        conn.close()
    
    # update confidence for new questions - regular
    if len(user_data) < len(question_ids):
        current_questions = set([row[1] for row in user_data])
        missing_questions = set(question_ids).difference(current_questions)
        conn = connect_db()
        cur = conn.cursor()
        for question_id in missing_questions:
            cur.execute('INSERT INTO users_questions (user_id, question_id, confidence) VALUES (%s, %s, %s)',
                        (user_id, question_id, 'red'))
        conn.commit()
        cur.close()
        conn.close()
    
    # update confidence for new questions - open ended
    if len(user_open_data) < len(open_question_ids):
        current_open_questions = set([row[1] for row in user_open_data])
        missing_open_questions = set(open_question_ids).difference(current_open_questions)
        conn = connect_db()
        cur = conn.cursor()
        for open_question_id in missing_open_questions:
            cur.execute('INSERT INTO users_open_questions (user_id, open_question_id, confidence) VALUES (%s, %s, %s)',
                        (user_id, open_question_id, 'red'))
        conn.commit()
        cur.close()
        conn.close()
            
    # reset questions
    if reset:
        conn = connect_db()
        cur = conn.cursor()
        cur.execute('UPDATE users_questions SET confidence=%s WHERE user_id=%s', ('red', user_id))
        cur.execute('UPDATE users_open_questions SET confidence=%s WHERE user_id=%s', ('red', user_id))
        conn.commit()
        cur.close()
        conn.close()

# register user account
@user_pages.route('/user_pages/user_register.html', methods=['GET', 'POST'])
def user_register():
    # connect to database
    print('\nConnection Attempted\n')
    conn = connect_db()
    print('\nConnection Success\n')
    cur = conn.cursor()
    cur.execute('SELECT DISTINCT username FROM users;')
    username_tuples = cur.fetchall()
    cur.execute('SELECT MAX(id) from users;')
    max_id = cur.fetchone()[0]
    cur.close()
    conn.close()

    # form new id
    if max_id is None:
        user_id = 1
    else:
        user_id = max_id + 1
    
    # extract usernames from tuples
    if len(username_tuples) == 0:
        usernames = []
    else:
        usernames = [name[0] for name in username_tuples]
    
    # load registration form
    form = UserRegistrationForm()
    
    # validate form
    if form.validate_on_submit():
        username = form.username.data
        # password hashing disabled for prototype (errors with transitioning data)
        # password = generate_password_hash(form.password.data)
        password = form.password.data
        name_first = form.name_first.data
        name_last = form.name_last.data
        email = form.email.data
        school = form.school.data
        job_titles = form.job_titles.data
        date_joined = date.today()
        
        # ensure unique username
        if username in usernames:
            flash('Username already exists. Please choose a different one.', 'danger')
            return render_template('user_pages/user_register.html',
                                   usernames=usernames,
                                   form=form)
        else:
            # connect to the database
            conn = connect_db()
            cur = conn.cursor()
            
            # insert new user
            cur.execute('INSERT INTO users (id, username, password, name_first, name_last, email, school, job_titles, date_joined) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)',
                        (user_id, username, password, name_first, name_last, email, school, job_titles, date_joined))
            conn.commit()
            cur.close()
            conn.close()
            
            # redirect to the profile page
            return redirect(url_for('user_pages.user_login'))
            
    else:
        print(form.errors)
    
    return render_template('user_pages/user_register.html',
                           usernames=usernames,
                           form=form)

# login user
@user_pages.route('/user_pages/user_login.html', methods=['GET', 'POST'])
def user_login():
    # load login form
    form = UserLoginForm()
    
    if form.validate_on_submit():
        # query password
        username = form.username.data
        conn = connect_db()
        cur = conn.cursor()
        cur.execute('SELECT * FROM users WHERE username=%s', (username,))
        user_data = cur.fetchone()
        cur.close()
        conn.close()
        
        # extract from user data
        user_id, username, hashed_password, name_first, name_last, email, school, job_titles, date_joined = user_data
        
        # check if username exists
        if hashed_password is None:
            flash('No Account Associated With That Username.')
        
        # check if password is correct
        # password hashing disabled for prototype (errors with transitioning data)
        # elif not check_password_hash(hashed_password, form.password.data):
        elif hashed_password != form.password.data:
            flash('Incorrect Password.')
        
        # else login
        else:
            user = User(user_id, username, hashed_password, name_first, name_last, email, school, job_titles, date_joined)
            login_user(user, remember=True)
            
            # update questions
            apply_confidences()
            
            flash('Successfully Logged In.', 'success')
            return redirect(url_for('core.index'))
        
    return render_template('user_pages/user_login.html',
                           form=form)
                           
@user_pages.route('/user_pages/user_settings.html', methods=['GET', 'POST'])
@login_required
def user_settings_page():
    form = UserUpdateForm()

    # Pre-populate form with current user data
    if request.method == 'GET':
        form.name_first.data = current_user.name_first
        form.name_last.data = current_user.name_last
        form.email.data = current_user.email
        form.school.data = current_user.school

        # For MultipleSelectField we need to convert from string to list
        if current_user.job_titles:
            # Handle different formats - if it's already a list, use it directly
            if isinstance(current_user.job_titles, list):
                form.job_titles.data = current_user.job_titles
            # If it's a string but in PostgreSQL array format "{value1,value2}" strip the braces
            elif current_user.job_titles.startswith('{') and current_user.job_titles.endswith('}'):
                form.job_titles.data = current_user.job_titles[1:-1].split(',')
            # Otherwise, it's a comma-separated string
            else:
                form.job_titles.data = current_user.job_titles.split(',')

    # Process form submission for user update
    if form.validate_on_submit() and 'update' in request.form:
        # Update user object in memory
        current_user.name_first = form.name_first.data
        current_user.name_last = form.name_last.data
        current_user.email = form.email.data
        current_user.school = form.school.data
        
        # Format the job_titles as a PostgreSQL array string
        job_titles_array = "{" + ",".join(form.job_titles.data) + "}"
        current_user.job_titles = job_titles_array  # Store in PostgreSQL array format

        # Handle password update (if provided)
        if form.password.data:
            # password hashing disabled for prototype (errors with transitioning data)
            # hashed_password = generate_password_hash(form.password.data)
            hashed_password = form.password.data
        else:
            hashed_password = current_user.password

        # Update the database
        conn = connect_db()
        cur = conn.cursor()
        cur.execute('''
            UPDATE users 
            SET name_first=%s, name_last=%s, email=%s, school=%s, job_titles=%s, password=%s 
            WHERE id=%s

        ''', (
            current_user.name_first, 
            current_user.name_last, 
            current_user.email, 
            current_user.school, 
            current_user.job_titles,
            hashed_password,
            current_user.id
        ))
        conn.commit()
        cur.close()
        conn.close()

        flash('Your account has been updated!', 'success')
        return redirect(url_for('user_pages.user_settings_page'))

    return render_template('user_pages/user_settings.html', form=form)
    
@user_pages.route('/user_pages/change_password', methods=['POST'])
@login_required
def change_password():
    form = UserUpdateForm()

    if form.password.data and form.password_confirm.data:
        if form.password.data != form.password_confirm.data:
            flash('Passwords do not match.', 'danger')
        else:
            # password hashing disabled for prototype (errors with transitioning data)
            # hashed_password = generate_password_hash(form.password.data)
            hashed_password = form.password.data

            conn = connect_db()
            cur = conn.cursor()
            cur.execute('UPDATE users SET password=%s WHERE id=%s', (hashed_password, current_user.id))
            conn.commit()
            cur.close()
            conn.close()

            flash('Your password has been updated.', 'success')
    else:
        flash('Please fill out both password fields.', 'danger')

    return redirect(url_for('user_pages.user_settings_page'))

@user_pages.route('/user_pages/delete_account', methods=['POST'])
@login_required
def delete_account():
    # Verify password before deletion
    confirm_password = request.form.get('confirm_password')
    
    # Verify password is correct
    # password hashing disabled for prototype (errors with transitioning data)
    # if not check_password_hash(current_user.password, confirm_password):
    if current_user.password != confirm_password:
        flash('Incorrect password. Account deletion cancelled.', 'danger')
        return redirect(url_for('user_pages.user_settings_page'))
    
    user_id = current_user.id
    
    # Connect to database
    conn = connect_db()
    cur = conn.cursor()
    
    try:
        # First delete related data in users_questions table (foreign key constraints)
        cur.execute('DELETE FROM users_questions WHERE user_id=%s', (user_id,))
        
        # Second delete related data in users_open_questions table (foreign key constraints)
        cur.execute('DELETE FROM users_open_questions WHERE user_id=%s', (user_id,))
        
        # Then delete the user account
        cur.execute('DELETE FROM users WHERE id=%s', (user_id,))
        
        # Commit the changes
        conn.commit()
        
        # Log the user out
        logout_user()
        
        flash('Your account has been permanently deleted.', 'success')
        return redirect(url_for('core.index'))
    except Exception as e:
        conn.rollback()
        flash(f'Error deleting account: {str(e)}', 'danger')
        return redirect(url_for('user_pages.user_settings_page'))
    finally:
        cur.close()
        conn.close()
        
# update confidences
@user_pages.route('/user_pages/update_question_confidences', methods=['POST'])
@login_required
def update_confidences():
    apply_confidences()
    flash('Questions Updated.')
    return redirect(url_for('user_pages.user_profile'))

# reset confidences
@user_pages.route('/user_pages/reset_question_confidences', methods=['POST'])
@login_required
def reset_confidences():
    apply_confidences(reset=True)
    flash('Question Confidences Reset.')
    return redirect(url_for('user_pages.user_profile'))

def create_maps():
    topics_map = {'Statistics': 'Statistics', 'Machine Learning': 'Machine Learning', 'DS&A': 'Data Structures and Algorithms', 'Case Study': 'Case Study', 'SQL': 'SQL', 'Data Science': 'Data Science', 'General/Behavioral': 'General Behavioral', 'General Technical': 'General Technical'}
    # ck - removing tiers info - 4-6-2025
    confidences_map = {'green': 'Correct', 'yellow': 'Shaky', 'red': 'Incorrect'}
    
    return topics_map, confidences_map

# profile page
@user_pages.route('/user_pages/user_profile.html', methods=['GET', 'POST'])
@login_required
def user_profile():
    # get associated data
    user_id = str(current_user.id)
    conn = connect_db()
    cur = conn.cursor()
    # regular question confidences
    cur.execute('SELECT q.topic, uq.confidence FROM questions q INNER JOIN users_questions uq ON q.id=uq.question_id WHERE uq.user_id=%s', (user_id))
    topic_confidence = cur.fetchall()
    # open question confidences
    cur.execute('SELECT q.open_topic, uq.confidence FROM open_questions q INNER JOIN users_open_questions uq ON q.id=uq.open_question_id WHERE uq.user_id=%s', (user_id))
    open_topic_confidence = cur.fetchall()
    cur.close()
    conn.close()
    
    # maps for renaming maps
    topics_map, confidences_map = create_maps()
    
    # turn associated data into dataframe
    df = pd.DataFrame(topic_confidence, columns=['topic', 'confidence'])
    df_open = pd.DataFrame(open_topic_confidence, columns=['topic', 'confidence'])
    df = pd.concat([df, df_open], ignore_index=True)
    
    # renaming for results
    df['topic'].replace(topics_map, inplace=True)
    df['confidence'].replace(confidences_map, inplace=True)
    
    # table to html for results output
    df_for_html = df.groupby('topic').value_counts().reset_index()
    df_for_html.columns = ['topic', 'confidence', 'count']
    # df_html = df.to_html(classes="table table-striped", index=False, justify='left')
    df_html = df_for_html.to_html(classes="table table-striped", index=False, justify='left')
    
    # overall counts
    confidence_counts = df['confidence'].value_counts().to_dict()
    confidence_counts_topics = df.groupby('confidence')['topic'].value_counts().unstack(fill_value=0).to_dict(orient='index')
    categories = df['confidence'].unique().tolist()
    levels_topics = df['topic'].unique().tolist()
    
    # total questions for y-max
    total_questions = df.shape[0]
    
    return render_template('user_pages/user_profile.html',
                           df_html=df_html,
                           confidence_counts=confidence_counts,
                           confidence_counts_topics=confidence_counts_topics,
                           categories=categories,
                           levels_topics=levels_topics,
                           total_questions=total_questions)


# logout user
@user_pages.route('/user_pages/user_logout.html', methods=['GET', 'POST'])
@login_required
def user_logout():
    logout_user()
    flash('Successfully Logged Out.', 'success')
    return redirect(url_for('core.index'))
