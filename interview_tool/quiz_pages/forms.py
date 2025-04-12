from flask_wtf import FlaskForm
from wtforms import SubmitField, SelectMultipleField, IntegerField, BooleanField

# quiz setup
class QuizSetupForm(FlaskForm):
    # choose topics
    topic_selection = SelectMultipleField('Topics', choices=[('stats', 'Statistics'),
                                                             ('prob', 'Probability'),
                                                             ('ml', 'Machine Learning'),
                                                             ('dsa', 'Data Structures and Algorithms')],
                                          default=['stats', 'prob', 'ml', 'dsa'])

    # choose confidence
    confidence_selection = SelectMultipleField('Confidence', choices=[('green', 'Green'),
                                                                      ('yellow', 'Yellow'),
                                                                      ('red', 'Red')],
                                               default=['green', 'yellow', 'red'])
    # choose number of questions
    count_selection = IntegerField('Number of Questions', default=5)
    
    # show topic and tier information
    show_specifics = BooleanField('Show Question Topics')
    
    # submit
    submit = SubmitField('Take Quiz')

# quiz setup
class OpenEndedQuizSetupForm(FlaskForm):
    # choose topics
    topic_selection = SelectMultipleField('Topics', choices=[('stats', 'Statistics'),
                                                             ('prob', 'Probability'),
                                                             ('ml', 'Machine Learning'),
                                                             ('cs', 'Case Study'),
                                                             ('sql', 'SQL'),
                                                             ('datascience', 'Data Science'),
                                                             ('gen/behavioral', 'General/Behavioral'),
                                                             ('gen/tech', 'General/Technical'),
                                                             ('gen/other', 'General/Other')],
                                          default=['stats', 'prob', 'ml', 'ds&a', 'sql', 'datascience', 'cs', 'gen/behavioral', 'gen/tech', 'gen/other'])

    # choose confidence
    confidence_selection = SelectMultipleField('Confidence', choices=[('green', 'Green'),
                                                                      ('yellow', 'Yellow'),
                                                                      ('red', 'Red')],
                                               default=['green', 'yellow', 'red'])
    # choose number of questions
    count_selection = IntegerField('Number of Questions', default=5)
    
    # show topic and tier information
    show_specifics = BooleanField('Show Question Topics')
    
    # submit
    submit = SubmitField('Take Quiz')

