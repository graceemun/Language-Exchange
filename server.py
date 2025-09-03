import flask
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, make_response
from flask import current_app as app
import mysql.connector
from flask_cas import CAS, login_required
#from pynpm import NPMPackage
from OpenSSL import SSL
import subprocess
import requests
from collections import deque
#CAS initialization---------------------------------------
app = Flask(__name__)
cas = CAS(app, '/cas')
app.config['SECRET_KEY'] = 'super_secret_key'
app.config['CAS_SERVER'] = 'https://cas.coloradocollege.edu/cas/'
app.config['CAS_AFTER_LOGIN'] = 'route_root'
app.config['CAS_LOGOUT_ROUTE'] = 'logout'
APP_BASE_URL = "https://4.155.206.53:8080/"
CAS_BASE_URL = "https://cas.coloradocollege.edu/cas/"
@app.route('/logout')
def cas_logout():
    session.clear()
    cas_logout_url = f"{CAS_BASE_URL}{app.config['CAS_LOGOUT_ROUTE']}?service={APP_BASE_URL}/&renew=true"
    #cas_login_url = f"{CAS_BASE_URL}/login?service={APP_BASE_URL}&renew=true"
    # Send a request to the CAS server to log out
    try:
        response = requests.get(cas_logout_url)
        if response.status_code == 200:
            print("Successfully logged out from CAS.")
        else:
            print("Failed to log out from CAS.")
    except Exception as e:
        print(f"Error logging out from CAS: {e}")
    response = make_response(render_template('login.html'))
    response.set_cookie('CAS_COOKIE_NAME', '', expires=0)  # Replace CAS_COOKIE_NAME with your CAS cookie name
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return redirect(cas_logout_url)
#redirect HTTP request to HTTPS-------------------------------------------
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
#-------------WAITING ROOM CODE------------------------------------
#Initialize everything
class WaitingRoom:
    def __init__(self):
        self.queue = deque()
    def add_user(self, user):
        self.queue.append(user)
    def dequeue(self):
        if not self.is_empty():
            return self.queue.popleft()
        else:
            raise IndexError("dequeue from an empty queue")
    def get_queue_size(self):
        return len(self.queue)
    def is_empty(self):
        return len(self.queue) == 0
    def print_queue(self):
        print("Waiting Room Queue:")
        for user in self.queue:
            print(user)
waiting_room_queue = WaitingRoom()
# Join Waiting Room
@app.route('/joinwaitingroom', methods=['POST'])
def join_waiting_room():
    db = get_db()
    cursor = db.cursor()
    # get the users email
    email = cas.attributes['cas:email']
    try:
        # fetch the the users PersonID
        cursor.execute("SELECT PersonID FROM Users WHERE Email = %s", (email,))
        result = cursor.fetchone()
        person_id = result[0]
        print(f"Type of waiting_room: {type(waiting_room)}")
        # append to queue
        waiting_room_queue.add_user(person_id)
        # insert into database
        cursor.execute("INSERT INTO Waiting_Room (PersonID) VALUES (%s)", (person_id,))
        db.commit()
    except mysql.connector.Error as error:
        print(f"Error: {error}")
    finally:
        cursor.close()
        db.close()
    waiting_room_queue.print_queue()
    return render_template('waiting_room.html')
@app.route('/matchusers', methods=['POST'])
def match_users():
    #if there are 2 or more users in the queue
    #pop the first two users in the queue (waiting_room.dequeue, but twice: return [deq.popleft(), deq.popleft()])
    #if the Person_ID matches the two users popped, redirect only the two users to the route to agora
    db = get_db()
    cursor = db.cursor()
    try:
        if waiting_room_queue.get_queue_size() < 2:
            print("There aren't enough users...")
            return jsonify({"status": "waiting"}), 200
        person1 = waiting_room_queue.dequeue()
        person2 = waiting_room_queue.dequeue()
        print(f"Matched users: {person1} and {person2}")
        # insert into User_Pairs table
        cursor.execute(
            "INSERT INTO Matched_Pairs (Person1, Person2) VALUES (%s, %s)",
            (person1, person2)
        )
        print("after inserting into user pairs")
        # delete from waiting room
        cursor.execute(
            "DELETE FROM Waiting_Room WHERE PersonID IN (%s, %s)",
            (person1, person2)
        )
        db.commit()
        #agora_url = "https://13.66.223.95:5000/"
        #return jsonify({"status": "matched",
        #                "pair": [person1, person2],
        #                "redirect_link": agora_url}), 200
        return jsonify({"status": "waiting"}), 200
    except mysql.connector.Error as error:
        print(f"Error: {error}")
    finally:
        cursor.close()
        db.close()
@app.route('/checkpairs', methods=['POST'])
def check_pairs():
    db = get_db()
    cursor = db.cursor()
    email = cas.attributes['cas:email']
    try:
        cursor.execute("SELECT PersonID FROM Users WHERE Email = %s", (email,))
        result = cursor.fetchone()
        person_id = result[0]
        cursor.execute(
            "SELECT Person1, Person2 FROM Matched_Pairs WHERE Person1 = %s OR Person2 = %s",
            (person_id, person_id)
        )
        # get the row
        match = cursor.fetchone()
        if match:
            agora_url = "https://13.66.223.95:5000/"
            return jsonify({"status": "matched", "redirect_link": agora_url}), 200
        return jsonify({"status": "waiting"}), 200
    except mysql.connector.Error as error:
        print(f"Error: {error}")
    finally:
        cursor.close()
        db.close()
@app.route('/leavewaitingroom')
def leave_waiting_room():
    #clear the queue
    # delete everything from the MySQL table Waiting_room
    db = get_db()
    cursor = db.cursor()
    email = cas.attributes.get('cas:email')
    try:
        cursor.execute("SELECT PersonID FROM Users WHERE Email = %s", (email,))
        result = cursor.fetchone()
        person_id = result[0]
        # remove from the in-memory queue
        if person_id in waiting_room_queue.queue:
            waiting_room_queue.queue.remove(person_id)
        # remove from the database
        cursor.execute("DELETE FROM Waiting_Room WHERE PersonID = %s", (person_id,))
        db.commit()
        # return jsonify({"message": "User removed from the waiting room"}), 200
    except mysql.connector.Error as error:
        print(f"Error: {error}")
    finally:
        cursor.close()
        db.close()
    #go home
    return render_template('main_menu.html')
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
@app.route('/reportissue')
def report_issue():
    # Check user attributes
    if cas.attributes:
        return render_template('report_issue.html')
    return redirect(url_for('cas.login'))
@app.route('/resources')
def resources():
    # Check user attributes
    if cas.attributes:
        return render_template('resources.html')
    return redirect(url_for('cas.login'))
@app.route('/toplanguagepreference')
def user_top_language_perference():
    # Check user attributes
    if cas.attributes:
        return render_template('user_top_language_perference.html')
    return redirect(url_for('cas.login'))
@app.route('/languagefluency')
def user_language_fluency():
    # Check user attributes
    if cas.attributes:
        return render_template('user_language_fluency.html')
    return redirect(url_for('cas.login'))
@app.route('/settings')
def settings():
    # Check user attributes
    if cas.attributes:
        return render_template('settings.html')
    return redirect(url_for('cas.login'))
@app.route('/viewprogress')
def progress():
    # Check user attributes
    if cas.attributes:
        return render_template('progress.html')
    return redirect(url_for('cas.login'))
@app.route('/viewprofile')
def profile():
    # Check user attributes
    if cas.attributes:
        db = get_db()
        cursor  = db.cursor(dictionary=True)

        # get the users email
        email = cas.attributes['cas:email']

        user = None
        languages =[]

        #pulls name from db
        if email:
            cursor.execute("SELECT PersonID, FirstName, LastName FROM Users WHERE Email = %s", (email,))
            user = cursor.fetchone()

            if user:
                person_id = user['PersonID']
                cursor.execute("""SELECT Language FROM User_Language_Fluency WHERE PersonID = %s""", (person_id,))
            languages = cursor.fetchall()

        return render_template('profile.html', user=user, languages=languages)
    return redirect(url_for('cas.login'))
#------------------------------------------------
# trying to implement integrating
@app.route('/findspeaker')
def video_chat():
    #pkg = NPMPackage('./agora_web_quickstart/package.json')
    #print(pkg.scripts)
    #pkg.install()
    #pkg.run_script('dev')
    if cas.attributes:
        return redirect("https://4.155.206.53:5000")
    return redirect(url_for('cas.login'))
#------------------------------------------------
# connection to mysql database
def get_db():
    try:
        db = mysql.connector.connect(
                host = "localhost",
                user = "debian-sys-maint",
                password = "OVRnbTtGW3XDYJAa",
                database = "language_exchange"
        )
        print("Database connection was successful!")
        return db
    except mysql.connector.Error as error:
        print(f"Error in connecting the database: {error}")
#-------------------------------------------------
# submit language fluency to database
@app.route('/submit_languagefluency', methods=['POST'])
def submit_languagefluency():
    db = get_db()
    cursor  = db.cursor()
    # get the users email
    email = cas.attributes['cas:email']
    try:
        # fetch the the users PersonID
        cursor.execute("SELECT PersonID FROM Users WHERE Email = %s", (email,))
        result = cursor.fetchone()
        person_id = result[0]
        # get the form data
        form_data = request.json
        # insert each language into our User_Language_Fluency table
        for entry in form_data['languages']:
            language = entry.get('language')
            proficiency = entry.get('proficiency')

            # check to see if it already exists
            cursor.execute("""SELECT * FROM User_Language_Fluency WHERE PersonID = %s AND Language = %s""",
            (person_id, language))

            exists = cursor.fetchone()

            if exists:
                # update the lang fluency
                cursor.execute("""UPDATE User_Language_Fluency SET ProficiencyLevel = %s WHERE PersonID = %s AND Language = %s""",
                (proficiency, person_id, language))

            else:
                # insert a new set of lang fluency data
                cursor.execute(
                    "INSERT INTO User_Language_Fluency (Language, ProficiencyLevel, PersonID) VALUES (%s, %s, %s)",
                    (language, proficiency, person_id)
                )
        db.commit()
    except mysql.connector.Error as error:
        print(f"Error: {error}")
    finally:
        cursor.close()
        db.close()
        #print("User fluency data saved successfully!")
    return jsonify({"message": "User fluency data saved successfully"})
#-------------------------------------------------
# submit practice goals to database
@app.route('/submit_practicegoal', methods=['POST'])
def submit_practicegoal():
    db = get_db()
    cursor  = db.cursor()
    # get the users email
    email = cas.attributes['cas:email']
    try:
        # fetch the the users PersonID
        cursor.execute("SELECT PersonID FROM Users WHERE Email = %s", (email,))
        result = cursor.fetchone()
        person_id = result[0]
        # get the form data
        goal_days = request.form['goal_days']
        current_days = 0
        # insert each language into our User_Goals table
        cursor.execute(
                "INSERT INTO User_Goals (GoalDays, CurrentDays, PersonID) VALUES (%s, %s, %s)",
                (goal_days, current_days, person_id)
        )
        db.commit()
    except mysql.connector.Error as error:
        print(f"Error: {error}")
    finally:
        cursor.close()
        db.close()
    return render_template('progress.html')
@app.route('/display_goal')
def display_goal():
    db = get_db()
    cursor = db.cursor()
    email = cas.attributes['cas:email']
    try:
            cursor.execute("""
            SELECT GoalDays FROM User_Goals
            INNER JOIN Users ON User_Goals.PersonID = Users.PersonID
            WHERE Users.Email = %s
            ORDER BY User_Goals.id DESC LIMIT 1
        """, (email,))
            result = cursor.fetchone()
            current_goal = result[0] if result else "No goal set yet"
    except mysql.connector.Error as error:
        print(f"Error: {error}")
    finally:
        cursor.close()
        db.close()
    # Pass the current goal to the HTML template
    return render_template('progress.html', current_goal=current_goal)
#-------------------------------------------------
#Run HTTPS
if __name__ == '__main__':
    context = ('dynamic_agora/server.cert', 'dynamic_agora/server.key')#certificate and key files
    dev_dir = "/home/j_gonzalez/language-exchange/dynamic_agora"
    subprocess.Popen(['npm', 'run', 'dev'], cwd= dev_dir)
    subprocess.Popen(['node', 'tokenGenerator.js'], cwd= dev_dir)
    app.run(host='0.0.0.0', port=8080, debug=True, ssl_context=context)
