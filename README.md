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

1. Create Virtual Environment
2. `pip install -r requirements.txt`

Anaconda Conda Environment:

1. Create Conda Environment
2. Conda Install the Following:

    ```
    conda install anaconda::flask
    conda install anaconda::flask-login
    conda install anaconda::flask-wtf
    conda install anaconda::numpy
    conda install anaconda::pandas
    conda install conda-forge::matplotlib
    conda install anaconda::seaborn
    conda install conda-forge::python-dotenv
    conda install conda-forge::psycopg2
    conda install anaconda::alembic
    conda install anaconda::dnspython
    conda install conda-forge::idna
    conda install conda-forge::markupsafe
    conda install conda-forge::packaging
    conda install conda-forge::python-dateutil
    conda install conda-forge::typing_extensions
    ```

Note that the following packages should be installed through Anaconda's dependency management *(i.e. will likely be already installed as a dependency if trying to install individually)*:

- `blinker` (installed under `flask`)
- `werkzeug` (installed under `flask`)
- `itsdangerous` (installed under `flask`)
- `wtforms` (installed under `flask-wtf`)
- `pytz` (installed under `pandas`)
- `tzdata` (installed under `pandas`)
- `greenlet` (installed under `alembic`)
- `sqlalchemy` (installed under `alembic`)
- `mako` (installed under `alembic`)
- `colorama` (installed as a dependency)
- `jinja2` (installed as a dependency)
- `setuptools` (installed as a dependency)
- `six` (installed as a dependency)
- `gunicorn` (deployment specific package)

[Table of Contents](#table-of-contents)

## Flask Application Basics

[Table of Contents](#table-of-contents)

## Libraries

[Table of Contents](#table-of-contents)

## File Descriptions

[Table of Contents](#table-of-contents)