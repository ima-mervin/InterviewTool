# error_pages/handlers.py
from flask import Blueprint, render_template, flash, redirect, url_for
error_pages = Blueprint('error_pages', __name__)


@error_pages.app_errorhandler(404)
def error_404(error):
    return render_template('error_pages/404.html'), 404


@error_pages.app_errorhandler(403)
def error_403(error):
    return render_template('error_pages/403.html'), 404

@error_pages.app_errorhandler(500)
def error_500(error):
    flash('Slight Database Error on Our Side... rerouting', 'info')
    return render_template(redirect(url_for('core.index')))
    # return render_template('error_pages/500.html'), 500
