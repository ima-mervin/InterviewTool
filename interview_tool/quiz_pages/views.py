# quiz_pages/views.py
from flask import Blueprint, render_template, redirect, url_for, request
from flask_login import login_user, current_user, logout_user, login_required
quiz_pages = Blueprint('quiz_pages', __name__)
from interview_tool.quiz_pages.forms import QuizSetupForm, OpenEndedQuizSetupForm
# from interview_tool.models import Question, OpenQuestion
from interview_tool.models import User
from interview_tool import connect_db
import os
import numpy as np
import pandas as pd

# create maps for unabbreviations
def create_maps():
    topics_map = {'stats': 'Statistics', 'prob': 'Probability', 'ml': 'Machine Learning', 'dsa': 'Data Structures and Algorithms'}
    # ck - removing tiers info - 4-6-2025
    confidences_map = {'green': 'Correct', 'yellow': 'Shaky', 'red': 'Incorrect'}
    
    return topics_map, confidences_map

# mapping functions for form abbreviations
def unabbreviate(map_type, map_list):
    # create maps
    topics_map, confidences_map = create_maps()
    overall_map = {'topics': topics_map, 'confidences': confidences_map}
    
    # apply maps
    # new_list = [overall_map[map_type][val] for val in map_list]
    new_list = [overall_map[map_type][val] for val in map_list if val]
    result = ','.join(new_list)
    return result


# render quiz setup page
@quiz_pages.route('/quiz_pages/quiz_setup.html', methods=['GET', 'POST'])
@login_required
def load_quiz_setup_page():
    # load default form
    form = QuizSetupForm()
    
    if form.validate_on_submit():
        topic_selection = form.topic_selection.data
        confidence_selection = form.confidence_selection.data
        count_selection = form.count_selection.data
        show_specifics = form.show_specifics.data
        
        # redirect and pass parameters to quiz page
        return redirect(url_for('quiz_pages.load_quiz_main_page',
                                topics=','.join(topic_selection),
                                confidence=','.join(confidence_selection),
                                count=count_selection,
                                show_specifics=show_specifics))
    
    else:
        error_messages = form.errors
        return render_template('quiz_pages/quiz_setup.html',
                               form=form,
                               error_messages=error_messages)

# render quiz open setup page
@quiz_pages.route('/quiz_pages/quiz_open_setup.html', methods=['GET', 'POST'])
@login_required
def load_open_ended_quiz_setup_page():
    # load default form
    form = OpenEndedQuizSetupForm()
    
    if form.validate_on_submit():
        topic_selection = form.topic_selection.data
        confidence_selection = form.confidence_selection.data
        count_selection = form.count_selection.data
        show_specifics = form.show_specifics.data
        
        # redirect and pass parameters to open ended quiz page
        return redirect(url_for('quiz_pages.load_open_ended_questions',
                                topics=','.join(topic_selection),
                                confidence=','.join(confidence_selection),
                                count=count_selection,
                                show_specifics=show_specifics))
    
    else:
        error_messages = form.errors
        return render_template('quiz_pages/quiz_open_setup.html',
                               form=form,
                               error_messages=error_messages)

# render main quiz page 
@quiz_pages.route('/quiz_pages/quiz_main.html', methods=['GET', 'POST'])
@login_required
def load_quiz_main_page():
    # get parameters from quiz setup
    topics = request.args.get('topics').split(',')
    confidence = request.args.get('confidence').split(',')
    count = int(request.args.get('count'))
    show_specifics = request.args.get('show_specifics')
    
    # load questions
    user_id = current_user.id
    conn = connect_db()
    cur = conn.cursor()
    # user-question table
    cur.execute('SELECT * FROM users_questions WHERE user_id=%s', (user_id,))
    user_data = cur.fetchall()
    # question table
    cur.execute('SELECT id, topic, question, answer FROM questions')
    question_data = cur.fetchall()
   

    cur.close()
    conn.close()
    
    # turn database pull into dataframes
    df_confidence = pd.DataFrame(user_data, columns=['user_id', 'question_id', 'confidence'])
    df_questions = pd.DataFrame(question_data, columns=['question_id', 'topic', 'question', 'answer'])
    
    # merge dataframes
    df = pd.merge(df_questions, df_confidence, on='question_id')
    
    # subset dataframe
    df_subset = df[(df['topic'].isin(topics)) &
                   (df['confidence'].isin(confidence))]
    
    # account for subset size
    if count > df_subset.shape[0]:
        cards_deal = df_subset.sample(df_subset.shape[0])
        count_actual = df_subset.shape[0]
    else:
        cards_deal = df_subset.sample(count)
        count_actual = count
    
    card_ids = cards_deal['question_id'].tolist()
    card_questions = cards_deal['question'].tolist()
    card_answers = cards_deal['answer'].tolist()
    card_topics = cards_deal['topic'].tolist()
    
    # apply mapping to unabbreviate
    str_topics = unabbreviate('topics', card_topics)
    str_confidences = unabbreviate('confidences', confidence)
    bool_topics = str_topics.split(', ')
    # print(str_topics)
    
    return render_template('quiz_pages/quiz_main.html',
                           topics=topics,
                           confidence=confidence,
                           count=count,
                           card_ids=card_ids,
                           card_questions=card_questions,
                           card_answers=card_answers,
                           card_topics=card_topics,
                           show_specifics=show_specifics,
                           str_topics=str_topics,
                           str_confidences=str_confidences,
                           count_actual=count_actual,
                           bool_topics=bool_topics)

# render OPEN ended quiz page
@quiz_pages.route('/quiz_pages/quiz_quiz_open_ended_questions.html', methods=['GET', 'POST'])
@login_required
def load_open_ended_questions():
    #  parameters from quiz setup
    topics = request.args.get('topics').split(',')
    confidence = request.args.get('confidence').split(',')
    # count = int(request.args.get('count'))
    count_param = request.args.get('count')
    try:
        count = int(count_param) if count_param else 5  # default to 5 or whatever value makes sense
    except ValueError:
        count = 5  # fallback if someone passed ?count=abc or ?count=

    show_specifics = request.args.get('show_specifics')
    
    # load questions
    user_id = current_user.id
    conn = connect_db()
    cur = conn.cursor()
    # user-open questions table
    # cur.execute('SELECT * FROM users_open_questions WHERE user_id=%s', (user_id,))
    # user_data = cur.fetchall()
    # question table - db not set up for open ended questions yet
    # cur.execute('SELECT id, topic, open_question, answer FROM open_questions')
    # question_data = cur.fetchall()
    #temporarily using open ended questions table
    try:
        cur.execute('SELECT id, topic, open_question, answer FROM open_questions')
        question_data = cur.fetchall()
    except Exception as e:
        print("⚠️ DB error:", e)
        question_data = [
            (1, 'ml', 'What is a neural network?', 'A model inspired by the brain.'),
            (2, 'stats', 'Define standard deviation.', 'It measures spread.')
        ]  # mock fallback
    print("✅ DEBUG: topics =", topics)
    print("✅ DEBUG: confidence =", confidence)
    print("✅ DEBUG: number of questions fetched from DB =", len(question_data))

    cur.close()
    conn.close()
    
    # turn database pull into dataframes
    df_confidence = pd.DataFrame(user_data, columns=['user_id', 'question_id', 'confidence'])
    df_questions = pd.DataFrame(question_data, columns=['question_id', 'topic', 'open_question', 'open_answer'])
    
    # merge dataframes
    df = pd.merge(df_questions, df_confidence, on='question_id')
    
    # subset dataframe
    df_subset = df[(df['topic'].isin(topics)) &
                   (df['confidence'].isin(confidence))]
    
    # account for subset size
    if count > df_subset.shape[0]:
        cards_deal = df_subset.sample(df_subset.shape[0])
        count_actual = df_subset.shape[0]
    else:
        cards_deal = df_subset.sample(count)
        count_actual = count
    
    card_ids = cards_deal['question_id'].tolist()
    card_questions = cards_deal['open_question'].tolist()
    card_answers = cards_deal['answer'].tolist()
    card_topics = cards_deal['topic'].tolist()
    
    # apply mapping to unabbreviate
    str_topics = unabbreviate('topics', card_topics)
    str_confidences = unabbreviate('confidences', confidence)
    bool_topics = str_topics.split(', ')
    
    # print(str_topics)
    # print(topics_param)
    return render_template('quiz_pages/quiz_open_ended_questions.html',
                           topics=topics,
                           confidence=confidence,
                           count=count,
                           card_ids=card_ids,
                           card_questions=card_questions,
                           card_answers=card_answers,
                           card_topics=card_topics,
                           show_specifics=show_specifics,
                           str_topics=str_topics,
                           str_confidences=str_confidences,
                           count_actual=count_actual,
                           bool_topics=bool_topics)

# render results main page
@quiz_pages.route('/quiz_pages/quiz_results.html', methods=['GET', 'POST'])
@login_required
def load_quiz_results_page():


    # load questions
    user_id = current_user.id
    conn = connect_db()
    cur = conn.cursor()
    # user-question table
    cur.execute('SELECT * FROM users_questions WHERE user_id=%s', (user_id,))
    user_data = cur.fetchall()
    # question table
    cur.execute('SELECT id, topic, question, answer FROM questions')
    question_data = cur.fetchall()
    cur.close()
    conn.close()
    
    # turn database pull into dataframes
    df_confidence = pd.DataFrame(user_data, columns=['user_id', 'question_id', 'confidence'])
    df_questions = pd.DataFrame(question_data, columns=['question_id', 'topic', 'question', 'answer'])
    
    # merge dataframes
    df = pd.merge(df_questions, df_confidence, on='question_id')
    
    # request results from quiz
    chart_results = {'question_id': [], 'confidence': []}
    results = {}
    for key, value in request.form.items():
        results[key] = value
        chart_results['question_id'].append(int(key.split('_')[1]))
        chart_results['confidence'].append(value)
        
    # maps for renaming maps
    topics_map, confidences_map = create_maps()
    
    # merge results in
    chart_results_all = pd.merge(df[['question_id', 'topic']], pd.DataFrame(chart_results), on='question_id')
    
    # update database
    conn = connect_db()
    cur = conn.cursor()
    # iterate through question results
    for index, row in chart_results_all.iterrows():
        cur.execute('UPDATE users_questions SET confidence=%s WHERE user_id=%s AND question_id=%s', (row['confidence'], user_id, row['question_id']))
    conn.commit()
    cur.close()
    conn.close()
    
    # renaming for results
    chart_results_all['topic'].replace(topics_map, inplace=True)
    chart_results_all['confidence'].replace(confidences_map, inplace=True)
    
    # prepare results for next page
    chart_results_html = chart_results_all[['topic', 'confidence']].to_html(classes="table table-striped", index=False, justify='left')
    
    # overall counts
    confidence_counts = chart_results_all['confidence'].value_counts().to_dict()
    confidence_counts_topics = chart_results_all.groupby('confidence')['topic'].value_counts().unstack(fill_value=0).to_dict(orient='index')
    categories = chart_results_all['confidence'].unique().tolist()
    levels_topics = chart_results_all['topic'].unique().tolist()
    
    # total questions for y-max
    total_questions = chart_results_all.shape[0]
    
    return render_template('quiz_pages/quiz_results.html',
                           results=results,
                           chart_results_html=chart_results_html,
                           confidence_counts=confidence_counts,
                           confidence_counts_topics=confidence_counts_topics,
                           categories=categories,
                           levels_topics=levels_topics,
                           total_questions=total_questions)
    
    
# render results OPEN page
@quiz_pages.route('/quiz_pages/quiz_open_results.html', methods=['GET', 'POST'])
@login_required
def load_open_results_page():
    # load questions
    user_id = current_user.id
    conn = connect_db()
    cur = conn.cursor()
    # user-question table
    cur.execute('SELECT * FROM users_open_questions WHERE user_id=%s', (user_id,))
    user_data = cur.fetchall()
    # question table
    cur.execute('SELECT id, open_topic, open_question, open_answer FROM open_questions')
    question_data = cur.fetchall()
    cur.close()
    conn.close()
    
    # turn database pull into dataframes
    df_confidence = pd.DataFrame(user_data, columns=['user_id', 'question_id', 'confidence'])
    df_questions = pd.DataFrame(question_data, columns=['question_id', 'open_topic', 'open_question', 'open_answer'])
    
    # merge dataframes
    df = pd.merge(df_questions, df_confidence, on='question_id')
    
    # request results from quiz
    chart_results = {'question_id': [], 'confidence': []}
    results = {}
    for key, value in request.form.items():
        results[key] = value
        chart_results['question_id'].append(int(key.split('_')[1]))
        chart_results['confidence'].append(value)
        
    # maps for renaming maps
    topics_map, confidences_map = create_maps()
    
    # merge results in
    chart_results_all = pd.merge(df[['question_id', 'topic']], pd.DataFrame(chart_results), on='question_id')
    
    # update database
    conn = connect_db()
    cur = conn.cursor()
    # iterate through question results
    for index, row in chart_results_all.iterrows():
        cur.execute('UPDATE users_open_questions SET confidence=%s WHERE user_id=%s AND question_id=%s', (row['confidence'], user_id, row['question_id']))
    conn.commit()
    cur.close()
    conn.close()
    
    # renaming for results
    chart_results_all['topic'].replace(topics_map, inplace=True)
    chart_results_all['confidence'].replace(confidences_map, inplace=True)
    
    # prepare results for next page
    chart_results_html = chart_results_all[['topic', 'confidence']].to_html(classes="table table-striped", index=False, justify='left')
    
    # overall counts
    confidence_counts = chart_results_all['confidence'].value_counts().to_dict()
    confidence_counts_topics = chart_results_all.groupby('confidence')['topic'].value_counts().unstack(fill_value=0).to_dict(orient='index')
    categories = chart_results_all['confidence'].unique().tolist()
    levels_topics = chart_results_all['topic'].unique().tolist()
    
    # total questions for y-max
    total_questions = chart_results_all.shape[0]
    
    return render_template('quiz_pages/quiz_open_results.html',
                           results=results,
                           chart_results_html=chart_results_html,
                           confidence_counts=confidence_counts,
                           confidence_counts_topics=confidence_counts_topics,
                           categories=categories,
                           levels_topics=levels_topics,
                           total_questions=total_questions)
    

