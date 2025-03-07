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
    # choose tiers
    tier_selection = SelectMultipleField('Tiers', choices=[('beginner', 'Beginner'),
                                                           ('intermediate', 'Intermediate'),
                                                           ('advanced', 'Advanced')],
                                         default=['beginner', 'intermediate', 'advanced'])
    # choose confidence
    confidence_selection = SelectMultipleField('Confidence', choices=[('green', 'Green'),
                                                                      ('yellow', 'Yellow'),
                                                                      ('red', 'Red')],
                                               default=['green', 'yellow', 'red'])
    # choose number of questions
    count_selection = IntegerField('Number of Questions', default=5)
    
    # show topic and tier information
    show_specifics = BooleanField('Show Question Topics and Tiers')
    
    # submit
    submit = SubmitField('Take Quiz')

    