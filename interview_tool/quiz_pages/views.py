# quiz_pages/views.py
from flask import Blueprint, render_template, redirect, url_for, request
from flask_login import login_user, current_user, logout_user, login_required
quiz_pages = Blueprint('quiz_pages', __name__)
from interview_tool.quiz_pages.forms import QuizSetupForm, OpenEndedQuizSetupForm
from interview_tool.models import User
from interview_tool import connect_db
import os
import numpy as np
import pandas as pd

# create maps for unabbreviations
def create_maps():
    topics_map = {'Statistics': 'Statistics', 'Machine Learning': 'Machine Learning', 'DS&A': 'Data Structures and Algorithms', 'Case Study': 'Case Study', 'SQL': 'SQL', 'Data Science': 'Data Science', 'General/Behavioral': 'General Behavioral', 'General Technical': 'General Technical'}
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
    string_list = ', '.join([overall_map[map_type][val] for val in map_list if val])
    unique_list = ', '.join(list(set([overall_map[map_type][val] for val in map_list if val])))
    
    return string_list, unique_list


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
    str_topics, unq_topics = unabbreviate('topics', card_topics)
    str_confidences, unq_confidences = unabbreviate('confidences', confidence)
    bool_topics = str_topics.split(', ')
    
    return render_template('quiz_pages/quiz_main.html',
                           topics=topics,
                           confidence=confidence,
                           count=count,
                           card_ids=card_ids,
                           card_questions=card_questions,
                           card_answers=card_answers,
                           card_topics=card_topics,
                           show_specifics=show_specifics,
                           str_topics=unq_topics,
                           str_confidences=unq_confidences,
                           count_actual=count_actual,
                           bool_topics=bool_topics)

# render OPEN ended quiz page
@quiz_pages.route('/quiz_pages/quiz_open_ended_questions.html', methods=['GET', 'POST'])
@login_required
def load_open_ended_questions():
    #  parameters from quiz setup
    topics = request.args.get('topics').split(',')
    confidence = request.args.get('confidence').split(',')
    count = int(request.args.get('count'))
    show_specifics = request.args.get('show_specifics')
    
    # load questions
    user_id = current_user.id
    conn = connect_db()
    cur = conn.cursor()
    # user-open questions table
    cur.execute('SELECT * FROM users_open_questions WHERE user_id=%s', (user_id,))
    user_data = cur.fetchall()
    # question table
    cur.execute('SELECT id, open_topic, open_question, open_answer FROM open_questions')
    question_data = cur.fetchall()
    cur.close()
    conn.close()
    
    # turn database pull into dataframes
    df_confidence = pd.DataFrame(user_data, columns=['user_id', 'open_question_id', 'confidence'])
    df_questions = pd.DataFrame(question_data, columns=['open_question_id', 'open_topic', 'open_question', 'open_answer'])
    
    # merge dataframes
    df = pd.merge(df_questions, df_confidence, on='open_question_id')
    
    # subset dataframe
    df_subset = df[(df['open_topic'].isin(topics)) &
                   (df['confidence'].isin(confidence))]
    
    # account for subset size
    if count > df_subset.shape[0]:
        cards_deal = df_subset.sample(df_subset.shape[0])
        count_actual = df_subset.shape[0]
    else:
        cards_deal = df_subset.sample(count)
        count_actual = count
    
    card_ids = cards_deal['open_question_id'].tolist()
    card_questions = cards_deal['open_question'].tolist()
    card_answers = cards_deal['open_answer'].tolist()
    card_topics = cards_deal['open_topic'].tolist()
    
    # apply mapping to unabbreviate
    str_topics, unq_topics = unabbreviate('topics', card_topics)
    str_confidences, unq_confidences = unabbreviate('confidences', confidence)
    bool_topics = str_topics.split(', ')
    
    return render_template('quiz_pages/quiz_open_ended_questions.html',
                           topics=topics,
                           confidence=confidence,
                           count=count,
                           card_ids=card_ids,
                           card_questions=card_questions,
                           card_answers=card_answers,
                           card_topics=card_topics,
                           show_specifics=show_specifics,
                           str_topics=unq_topics,
                           str_confidences=unq_confidences,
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
    df_confidence = pd.DataFrame(user_data, columns=['user_id', 'open_question_id', 'confidence'])
    df_questions = pd.DataFrame(question_data, columns=['open_question_id', 'open_topic', 'open_question', 'open_answer'])
    
    # merge dataframes
    df = pd.merge(df_questions, df_confidence, on='open_question_id')
    
    # request results from quiz
    chart_results = {'open_question_id': [], 'confidence': []}
    results = {}
    for key, value in request.form.items():
        results[key] = value
        chart_results['open_question_id'].append(int(key.split('_')[1]))
        chart_results['confidence'].append(value)
        
    # maps for renaming maps
    topics_map, confidences_map = create_maps()
    
    # merge results in
    chart_results_all = pd.merge(df[['open_question_id', 'open_topic']], pd.DataFrame(chart_results), on='open_question_id')
    
    # update database
    conn = connect_db()
    cur = conn.cursor()
    # iterate through question results
    for index, row in chart_results_all.iterrows():
        cur.execute('UPDATE users_open_questions SET confidence=%s WHERE user_id=%s AND open_question_id=%s', (row['confidence'], user_id, row['open_question_id']))
    conn.commit()
    cur.close()
    conn.close()
    
    # renaming for results
    chart_results_all['open_topic'].replace(topics_map, inplace=True)
    chart_results_all['confidence'].replace(confidences_map, inplace=True)
    
    # prepare results for next page
    chart_results_html = chart_results_all[['open_topic', 'confidence']].to_html(classes="table table-striped", index=False, justify='left')
    
    # overall counts
    confidence_counts = chart_results_all['confidence'].value_counts().to_dict()
    confidence_counts_topics = chart_results_all.groupby('confidence')['open_topic'].value_counts().unstack(fill_value=0).to_dict(orient='index')
    categories = chart_results_all['confidence'].unique().tolist()
    levels_topics = chart_results_all['open_topic'].unique().tolist()
    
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

# render question bank page
@quiz_pages.route('/quiz_pages/question_bank.html', methods=['GET', 'POST'])
@login_required
def load_question_bank_page():
    # load questions
    conn = connect_db()
    cur = conn.cursor()
    # user-question table
    cur.execute('SELECT * FROM questions;')
    question_data = cur.fetchall()
    # question table
    cur.execute('SELECT * FROM open_questions;')
    open_question_data = cur.fetchall()
    cur.close()
    conn.close()
    
    # turn database pull into dataframes
    df_questions = pd.DataFrame(question_data, columns=['question_id', 'topic', 'question', 'answer'])
    df_open_questions = pd.DataFrame(open_question_data, columns=['question_id', 'topic', 'question', 'answer'])
    
    # merge dataframes
    df = pd.concat([df_questions, df_open_questions], ignore_index=True)
    
    # extract topics
    card_topics = df['topic'].tolist()
    
    # apply mapping to topics
    str_topics, unq_topics = unabbreviate('topics', card_topics)
    card_topics_updated = str_topics.split(', ')
    card_topics_unique = unq_topics.split(', ')
    
    # create maps
    topics_map, confidences_map = create_maps()
    
    # apply topic mapping to dataframe
    df['topic'].replace(topics_map, inplace=True)
    topics_questions = df.groupby('topic')['question'].apply(list).to_dict()
    topics_answers = df.groupby('topic')['answer'].apply(list).to_dict()
    
    return render_template('quiz_pages/question_bank.html',
                           topic_choices=card_topics_unique,
                           topics=card_topics_updated,
                           topics_questions=topics_questions,
                           topics_answers=topics_answers)

# render community progress page
@quiz_pages.route('/quiz_pages/community_progress.html', methods=['GET', 'POST'])
@login_required
def load_community_progress_page():
    # load questions
    conn = connect_db()
    cur = conn.cursor()
    # fundamentals
    cur.execute('''
                SELECT q.topic, uq.confidence 
                FROM questions q 
                INNER JOIN users_questions uq 
                ON q.id=uq.question_id;
                ''')
    fundamentals = cur.fetchall()
    # case studies
    cur.execute('''
                SELECT q.open_topic, uq.confidence 
                FROM open_questions q 
                INNER JOIN users_open_questions uq 
                ON q.id=uq.open_question_id;
                ''')
    case_studies = cur.fetchall()
    cur.close()
    conn.close()
    
    # turn database pull into dataframes
    df_fundamentals = pd.DataFrame(fundamentals, columns=['topic', 'confidence'])
    df_case_studies = pd.DataFrame(case_studies, columns=['topic', 'confidence'])
    
    # merge dataframes
    df = pd.concat([df_fundamentals, df_case_studies], ignore_index=True)
    
    # create maps
    topics_map, confidences_map = create_maps()
    
    # apply mapping
    df['topic'].replace(topics_map, inplace=True)
    df['confidence'].replace(confidences_map, inplace=True)
    
    # table to html for results output
    df_for_html = df.groupby('topic').value_counts().reset_index()
    df_for_html.columns = ['topic', 'confidence', 'count']
    df_html = df_for_html.to_html(classes="table table-striped", index=False, justify='left')
    
    # overall counts
    confidence_counts = df['confidence'].value_counts().to_dict()
    confidence_counts_topics = df.groupby('confidence')['topic'].value_counts().unstack(fill_value=0).to_dict(orient='index')
    categories = df['confidence'].unique().tolist()
    levels_topics = df['topic'].unique().tolist()
    
    # total questions for y-max
    total_questions = df.shape[0]
    
    return render_template('quiz_pages/community_progress.html',
                           df_html=df_html,
                           confidence_counts=confidence_counts,
                           confidence_counts_topics=confidence_counts_topics,
                           categories=categories,
                           levels_topics=levels_topics,
                           total_questions=total_questions)
