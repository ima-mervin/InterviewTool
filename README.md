# The Interview Tool Application Repository

Framework and instructions to test and deploy the application.

## Table of Contents

- [Set Up](#set-up)
- [Libraries](#libraries)
- [Flask Application Basics](#flask-application-basics)
- [File Descriptions](#file-descriptions)
- [Script Descriptions](#script-descriptions)

## Set Up

### Repository Connection via Terminal/Command Line

**NOTES**:

- Should only need to fork and clone the repository once *(steps 1 and 2)*.
- Branches will also only needed to be created once *(step 3)*.
- Use `git pull` to update repository *(step 9)*.
- Commit succinctly and be descriptive in commit messages.
- Ensure correct branch.

1. **Fork the Repository**: click the "Fork" button in the top right to create a copy of the repository under your own GitHub account.
2. **Clone the Forked Repository**: navigate to the folder of choice via `cd` on terminal or command prompt and run the following command to clone the repository to your local machine:

    `git clone https://github.com/The-Interview-Tool/interview_tool_application`

3. **Create a New Branch**: navigate to the repository directory via `cd`, and use the following:

    `git checkout -b <branch-name>`

4. **Contribute**: make necessary changes or additions to the codebase, ensuring proper documentation and coding standards.
5. **Git Status Check**: file changes and staged commits can be shown via:

    `git status`

6. **Staging**: either stage all changes at once or add files individually:

    - All: `git add .`
    - Individually: `git add <filename>`

7. **Committing**: either commit message directly or use text editor:

    - Directly: `git commit -m "<message>"`
    - Text Editor:
        1. `git commit`
        2. Enter commit message into editor $\rightarrow$ save $\rightarrow$ close editor

8. **Push Changes**: send the changes to the GitHub Repository:

    - main Branch: `git push origin main`
    - Specific Branch: `git push origin <branch-name>`

9. **Update Repository**: when returning to the repository, ensure repository is up to date via:

    - Main Branch: `git pull origin main`
    - Specific Branch: `git pull origin <branch-name>`

### Virtual Environment

**Flask Applications are traditionally created within virtual environments. However, the Flask Application will be deployed via this GitHub Repository, which will run on the dependences in `requirements.txt` and `runtime.txt`. Therefore, a virtual environment may not be fully necessary.**

Traditional Virtual Environment:

1. Create and Activate Virtual Environment
2. `pip install -r requirements.txt`

Anaconda Conda Environment:

1. Create and Activate Conda Environment
2. Conda Install the Following:

    ```
    conda install anaconda::flask
    conda install anaconda::psycopg2 (or "conda install -c conda-forge psycopg2" if error)
    conda install conda-forge::python-dotenv
    conda install anaconda::flask-login
    conda install anaconda::flask-wtf
    conda install anaconda::numpy
    conda install anaconda::pandas
    conda install anaconda::wtforms
    conda install conda-forge::email_validator
    ```

Ultimately, the conda environment manages dependencies and will install additional packages along with these. Use `conda show` in the terminal or command line **with the environment activated** to view the additional dependencies.

[Table of Contents](#table-of-contents)

## Flask Application Basics

### File Structure

```
- interview_tool (main folder)
    - .env
    - .gitignore
    - app.py
    - requirements.txt
    - interview_tool (components folder)
        - core (folder with core pages' view functions)
        - error_pages (folder with error pages' view functions)
        - quiz_pages (folder with quiz pages' view functions)
        - user_pages (folder with user pages' view functions)
        - static (folder for images and css file)
        - templates (folder with page html files)
            - base.html (layout of the application including javascript package designations)
            - index.html (home page)
            - info.html (about page)
            - ...folders for html pages of specific groups...
        - __init__.py (application specifications including blueprints and database connections)
        - models.py (classes and functions for database objects)
```

Once the file structure is local, `cd` into main folder and run:

    `python app.py`

This will produce a url which is locally running to preview the web application.

### Blueprints

Blueprints allow the Flask application and functionalities to be created in a modular manner, linking `html` pages and `view.py` files. Take the **quiz_pages** view functions and html pages for example:

- Specify Blueprint with Main Application: `interview_tool > interview_tool > __init.py__`:
    ```
    from interview_tool.quiz_pages.views import quiz_pages
    app.register_blueprint(quiz_pages)
    ```
- Folder with View Functions: `interview_tool > interview_tool > quiz_pages`:
    - Requires **blank** `__init__.py` file
    - `forms.py` file for connecting forms associated with quiz_pages
    - `views.py` file for connecting actions associated with quiz_pages
- Forms (optional - can create manual forms through html pages): `interview_tool > interview_tool > quiz_pages > forms.py`:
    ```
    from flask_wtf import FlaskForm
    from wtforms import SubmitField, SelectMultipleField, IntegerField, BooleanField

    # quiz setup
    class QuizSetupForm(FlaskForm):
        # choose topics
        topic_selection = SelectMultipleField(...)
        
        # choose tiers
        tier_selection = SelectMultipleField(...)

        # choose confidence
        confidence_selection = SelectMultipleField(...)

        # choose number of questions
        count_selection = IntegerField(...)

        # show topic and tier information
        show_specifics = BooleanField(...)
        
        # submit
        submit = SubmitField('Take Quiz')
    ```
- Views (where the magic happens): `interview_tool > interview_tool > quiz_pages > views.py`:
    ```
    from flask import Blueprint, render_template, redirect, url_for, request
    quiz_pages = Blueprint('quiz_pages', __name__)
    from interview_tool.quiz_pages.forms import QuizSetupForm
    from interview_tool import connect_db

    # generic functions can be written as normal (or written on main __init__.py file and imported - "from interview_tool import ...")
    # page specific functions should be written with wrappers

    # render quiz setup page
    @quiz_pages.route('/quiz_pages/quiz_setup.html', methods=['GET', 'POST'])
    @login_required
    def load_quiz_setup_page():
        # load default form
        form = QuizSetupForm()
        
        if form.validate_on_submit():
            topic_selection = form.topic_selection.data
            tier_selection = form.tier_selection.data
            confidence_selection = form.confidence_selection.data
            count_selection = form.count_selection.data
            show_specifics = form.show_specifics.data
            
            # redirect and pass parameters to quiz page
            return redirect(url_for('quiz_pages.load_quiz_main_page',
                                    topics=','.join(topic_selection),
                                    tiers=','.join(tier_selection),
                                    confidence=','.join(confidence_selection),
                                    count=count_selection,
                                    show_specifics=show_specifics))
        
        else:
            error_messages = form.errors
            return render_template('quiz_pages/quiz_setup.html',
                                form=form,
                                error_messages=error_messages)

    ```

    > `views.py` files can have wrappers for routing, login parameters, and can follow forms and database object models.
- Links to the Overall HTML page: `interview_tool > interview_tool > quiz_pages > quiz_setup.html`
    ```
    {% extends "base.html" %}
    {% block content %}
        ... html code here ...

        ... values, variables and data structures passed from views.py through ...
        {{ passed_variable }}

        ... for loops ...
        {% for item in items %}
            ... operations ...
        {% endfor %}

    {% endblock %}
    ```

    > Extends the `base.html` page with the `jinja2` module, specifically for html content blocks and javascript script blocks. See [Jinja Documentation](https://jinja.palletsprojects.com/en/stable/templates/) for futher context. Also see `interview_tool > interview_tool > quiz_pages > quiz_results.html` and `interview_tool > interview_tool > user_pages > user_profile.html` for javascript blocks with chatjs examples.

### Helpful Documentation

- [Jinja Documentation](https://jinja.palletsprojects.com/en/stable/templates/): template design, loop and conditionals within html.
- [Bootstrap Documentation](https://getbootstrap.com/docs/5.3/getting-started/introduction/): beautify the html.
- [Bootswatch CSS Scripts](https://bootswatch.com/): where the css file originated.

[Table of Contents](#table-of-contents)

## Libraries

A conda environment was used which manages dependencies. These packages were specifically installed within that conda environment:

- `Flask`: lightweight web framework for Python that allows building of web applications.
    - [Documentation](https://flask.palletsprojects.com/en/stable/)
    - [Anaconda Page](https://anaconda.org/anaconda/flask)
- `psycopg2`: PostgreSQL adapter for the Python programming language, allowing connections and database operations.
    - [Documentation](https://www.psycopg.org/docs/)
    - [Anaconda Page](https://anaconda.org/anaconda/psycopg2)
- `python-dotenv`: manages environment variables within Python applications, loads variables from `.env` files.
    - [Documentation](https://saurabh-kumar.com/python-dotenv/)
    - [Anaconda Page](https://anaconda.org/conda-forge/python-dotenv)
- `Flask-Login`: Flask extensions which provides user session management, including logging in, logging out, and remembering users' sessions.
    - [Documentation](https://flask-login.readthedocs.io/en/latest/)
    - [Anaconda Page](https://anaconda.org/anaconda/flask-login)
- `Flask-WTF`: Flask extensions which integrates Flask with WTForms, a flexible form validation and rendering library for Python which simplifies the process of creating and handling web forms.
    - [Documentation](https://flask-wtf.readthedocs.io/en/1.2.x/)
    - [Anaconda Page](https://anaconda.org/anaconda/flask-wtf)
- `numpy`: fundamental library for numerical computing in Python providing support for large, multi-dimensional arrays and matrices.
    - [Documentation](https://numpy.org/doc/stable/reference/)
    - [Anaconda Page](https://anaconda.org/anaconda/numpy)
- `pandas`: powerful and flexible library for data manipulation and analysis using data structures such as dataframes and series.
    - [Documentation](https://pandas.pydata.org/pandas-docs/version/2.2.3/index.html)
    - [Anaconda Page](https://anaconda.org/anaconda/pandas)
- `WTForms`: a flexible form validation and rendering library for Python which simplifies the process of creating and handling web forms.
    - [Documentation](https://wtforms.readthedocs.io/en/3.2.x/)
    - [Anaconda Page](https://anaconda.org/anaconda/wtforms)
- `email_validator`: validates email addresses, ensuring syntactical and domain correctness.
    - [Documentation](https://github.com/JoshData/python-email-validator)
    - [Anaconda Page](https://anaconda.org/conda-forge/email_validator)

[Table of Contents](#table-of-contents)

## File Descriptions

[Table of Contents](#table-of-contents)