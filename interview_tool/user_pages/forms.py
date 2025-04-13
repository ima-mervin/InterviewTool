from flask_wtf import FlaskForm
from flask import Flask, render_template, redirect, url_for, flash
from flask_login import current_user, login_user, logout_user
from werkzeug.security import generate_password_hash, check_password_hash
from wtforms.validators import DataRequired, Email, ValidationError, EqualTo, Optional
from wtforms import SubmitField, SelectMultipleField, StringField, SelectField, DateField, PasswordField
from datetime import date

# user registration
class UserRegistrationForm(FlaskForm):
    # username
    username = StringField(label='Username', validators=[DataRequired()])
    # password
    password = PasswordField(label='Password', validators=[DataRequired(), EqualTo('password_confirm', message='Passwords Must Match!')])
    password_confirm = PasswordField(label='Confirm Password', validators=[DataRequired()])
    # name
    name_first = StringField(label='First Name')
    name_last = StringField(label='Last Name')
    # email
    email = StringField(label='Email', validators=[DataRequired(), Email()])
    # schools
    school = SelectField(label='Highest Level of Education Completed', choices=[('below_hs', 'Below High School'),
                                                                                ('hs', 'High School'),
                                                                                ('bachelors', 'Bachelors'),
                                                                                ('masters', 'Masters'),
                                                                                ('phd', 'PhD')])
    # job titles
    job_titles = SelectMultipleField(label='Jobs of Interest', choices=[('data_analyst', 'Data Analyst'),
                                                                        ('data_engineer', 'Data Engineer'),
                                                                        ('data_scientist', 'Data Scientist'),
                                                                        ('data_architect', 'Data Architect'),
                                                                        ('machine_learning_scientist', 'Machine Learning Scientist'),
                                                                        ('machine_learning_engineer', 'Machine Learning Engineer'),
                                                                        ('business_intellilgence_developer', 'Business Intelligence Developer'),
                                                                        ('analytics_manager', 'Analytics Manager'),
                                                                        ('business_intelligence_engineer', 'Business Intelligence Engineer'),
                                                                        ('marketing_analyst', 'Marketing Analyst'),
                                                                        ('product_analyst', 'Product Analyst'),
                                                                        ('data_manager', 'Data Manager'),
                                                                        ('research_analyst', 'Research Analyst'),
                                                                        ('sql_developer', 'SQL Developer'),
                                                                        ('computer_systems_analyst', 'Computer Systems Analyst'),
                                                                        ('database_developer', 'Database Developer'),
                                                                        ('computer_programmer', 'Computer Programmer'),
                                                                        ('data_specialist', 'Data Specialist'),
                                                                        ('decision_scientist', 'Decision Scientist')])
    # submit
    submit = SubmitField('Create Account')

# user login
class UserLoginForm(FlaskForm):
    username = StringField(label='Username', validators=[DataRequired()])
    password = PasswordField(label='Password', validators=[DataRequired()])
    submit = SubmitField('Login')

# user update
class UserUpdateForm(FlaskForm):
    # name
    name_first = StringField(label='First Name')
    name_last = StringField(label='Last Name')
    # email
    email = StringField(label='Email', validators=[DataRequired(), Email()])
    # schools
    school = SelectField(label='Highest Level of Education Completed', choices=[('below_hs', 'Below High School'),
                                                                                ('hs', 'High School'),
                                                                                ('bachelors', 'Bachelors'),
                                                                                ('masters', 'Masters'),
                                                                                ('phd', 'PhD')])
    # job titles
    job_titles = SelectMultipleField(label='Jobs of Interest', choices=[('data_analyst', 'Data Analyst'),
                                                                        ('data_engineer', 'Data Engineer'),
                                                                        ('data_scientist', 'Data Scientist'),
                                                                        ('data_architect', 'Data Architect'),
                                                                        ('machine_learning_scientist', 'Machine Learning Scientist'),
                                                                        ('machine_learning_engineer', 'Machine Learning Engineer'),
                                                                        ('business_intellilgence_developer', 'Business Intelligence Developer'),
                                                                        ('analytics_manager', 'Analytics Manager'),
                                                                        ('business_intelligence_engineer', 'Business Intelligence Engineer'),
                                                                        ('marketing_analyst', 'Marketing Analyst'),
                                                                        ('product_analyst', 'Product Analyst'),
                                                                        ('data_manager', 'Data Manager'),
                                                                        ('research_analyst', 'Research Analyst'),
                                                                        ('sql_developer', 'SQL Developer'),
                                                                        ('computer_systems_analyst', 'Computer Systems Analyst'),
                                                                        ('database_developer', 'Database Developer'),
                                                                        ('computer_programmer', 'Computer Programmer'),
                                                                        ('data_specialist', 'Data Specialist'),
                                                                        ('decision_scientist', 'Decision Scientist')])
    # password - optional for updates
    password = PasswordField(label='New Password', validators=[Optional(), EqualTo('password_confirm', message='Passwords Must Match!')])
    password_confirm = PasswordField(label='Confirm New Password')
    # submit
    submit = SubmitField('Update Account')