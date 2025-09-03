import flask
from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector
from flask_cas import CAS, login_required
from pynpm import NPMPackage
from OpenSSL import SSL
import subprocess

#CAS initialization
app = Flask(__name__)
cas = CAS(app, '/cas')
app.config['SECRET_KEY'] = 'super_secret_key'
app.config['CAS_SERVER'] = 'https://cas.coloradocollege.edu/cas/'
app.config['CAS_AFTER_LOGIN'] = 'route_root'


#redirect HTTP request to HTTPS
@app.before_request
def redirect_to_https():
    if request.scheme == 'http':
        url = request.url.replace('http://', 'https://', 1)
        return redirect(url, code=301)


#2)Redirects to CAS after login
@app.route('/authenticate')
@login_required
def route_root():
    # database information stored before renderng the main menu template
    # connect to database
    db = get_db()
    cursor = db.cursor()

    #retrieve CAS attributes
    given_name = cas.attributes['cas:givenName']
    surname = cas.attributes['cas:surName']
    email = cas.attributes['cas:email']

    # try and save user info to our 'Users' tables
    try:
        cursor.execute(
            "INSERT INTO Users (FirstName, LastName, Email) VALUES (%s, %s, %s)",
            ## should I make all the attribute unique so there's no repetition???
            ## note !! come back to this after talking to Varsha !!
            ## atm email = unique key in database table 
            (given_name, surname, email)
        )
        db.commit()
    except mysql.connector.Error as error:
        print(f"Error: {error}")
    finally:
        cursor.close()
        db.close()

    return flask.render_template(
        'main_menu.html',
        username = cas.username,

        #Temporary CAS attribute for demo purposes
        # am not sure if we need this
        #display_name = cas.attributes['cas:displayName'],

        #CAS attributes below for table!
        # am not sure if we need the following below as it was done
        # before rendering the template
        given_name = given_name,
        surname = surname,
        email = email,
    )
#1) LOGIN
@app.route('/')
def welcome():
    return render_template('login.html')

#-------------------------------------------------------
@app.route('/mainmenu')
def main_menu():
    # Check user attributes
    if cas.attributes:
        return render_template('main_menu.html')
    return redirect(url_for('cas.login'))

@app.route('/videochatlanguageselection')
def lang_select():
    # Check user attributes
    if cas.attributes:
        return render_template('video_chat_language_select.html')
    return redirect(url_for('cas.login'))

@app.route('/contactus')
def contact_us():
    # Check user attributes
    if cas.attributes:    
        return render_template('contact_us.html')
    return redirect(url_for('cas.login'))

@app.route('/waitingroom')
def waiting_room():
    # Check user attributes
    if cas.attributes:
        return render_template('waiting_room.html')
    return redirect(url_for('cas.login'))

@app.route('/ourteam')
def our_team():
    # Check user attributes
    if cas.attributes:
        return render_template('our_team.html')
    return redirect(url_for('cas.login'))

@app.route('/ouraim')
def our_aim():
    # Check user attributes
    if cas.attributes:
        return render_template('our_aim.html')
    return redirect(url_for('cas.login'))

@app.route('/faq')
def faq():
    # Check user attributes
    if cas.attributes:
        return render_template('faq.html')
    return redirect(url_for('cas.login'))

@app.route('/helpandsupport')
def helpandsupport():
    # Check user attributes
    if cas.attributes:
        return render_template('support.html')
    return redirect(url_for('cas.login'))

@app.route('/resources')
def resources():
    # Check user attributes
    if cas.attributes:
        return render_template('resources.html')
    return redirect(url_for('cas.login'))

@app.route('/languagefluency')
def userlanguagefluency():
    # Check user attributes
    if cas.attributes:
        return render_template('user_language_fluency.html')
    return redirect(url_for('cas.login'))
#------------------------------------------------
# trying to implement integrating
@app.route('/findspeaker')
def video_chat():
    #pkg = NPMPackage('./agora_web_quickstart/package.json')
    #print(pkg.scripts)
    #pkg.install()
    #pkg.run_script('dev')
    return redirect("https://52.250.61.93:5000")

#------------------------------------------------
# connection to mysql database
def get_db():
    try:
        db = mysql.connector.connect(
                host = "localhost",
                user = "debian-sys-maint",
                password = "obp5088DVxhDNiwN",
                database = "language_exchange"
        )
        print("Database connection was successful!")
        return db
    except mysql.connector.Error as error:
        print(f"Error: {error}")
#-------------------------------------------------
#Run HTTPS
if __name__ == '__main__':
    context = ('server.cert', 'server.key')#certificate and key files
    dev_dir = "/home/g_mun/project/agora_web_quickstart" 
    subprocess.Popen(['npm', 'run', 'dev'], cwd= dev_dir)
    app.run(host='0.0.0.0', port=8080, debug=True, ssl_context=context)
