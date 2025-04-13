from flask_wtf import FlaskForm
from wtforms import SubmitField, SelectMultipleField, IntegerField, BooleanField

# quiz setup
class QuizSetupForm(FlaskForm):
    # choose topics
    topic_selection = SelectMultipleField('Topics', choices=[('Statistics', 'Statistics'),
                                                             ('Machine Learning', 'Machine Learning'),
                                                             ('DS&A', 'Data Structures and Algorithms'),
                                                             # ('Case Study', 'Case Study'),
                                                             ('SQL', 'SQL'),
                                                             ('Data Science', 'Data Science'),
                                                             ('General/Behavioral', 'General Behavioral'),
                                                             ('General Technical', 'General Technical')],
                                          default=['Statistics', 'Machine Learning', 'DS&A', 'SQL'])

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
    topic_selection = SelectMultipleField('Topics', choices=[#('Statistics', 'Statistics'),
                                                             # ('Machine Learning', 'Machine Learning'),
                                                             # ('DS&A', 'Data Structures and Algorithms'),
                                                             ('Case Study', 'Case Study'),
                                                             # ('SQL', 'SQL'),
                                                             # ('Data Science', 'Data Science'),
                                                             # ('General/Behavioral', 'General Behavioral'),
                                                             # ('General Technical', 'General Technical')
                                                             ],
                                          default=['Case Study'])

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
