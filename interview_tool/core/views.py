#core/views.py
from flask import render_template, redirect, url_for, request, Blueprint, flash
core = Blueprint('core', __name__)


@core.route('/')
def index():
    return render_template('index.html')


@core.route('/info')
def info():
    return render_template('info.html')

@core.route('/guide')
def guide():
    return render_template('guide.html')
