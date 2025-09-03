# Language Exchange Instructions

## Setting up the server on personal computer
<br />
1. For those who are able to access the virtual machine on their own personal computers, they must have received an email from me with the key to our VM. Once you find the email (titled Language Exchange Key), please download the key into your downloads folder

2. Move the private key to the .ssh folder 
mv ~/Downloads/Language-Exchange-3.0_key.pem ~/.ssh/

3. Update the permissions of the private key file:
chmod 600 ~/.ssh/Language-Exchange-3.0_key.pem

4. Once this is done, connect to the .ssh folder through 
ssh -i ~/.ssh/Language-Exchange-3.0_key.pem g_mun@13.66.223.95

5. To run the server, type the following into your terminal. Please press enter after each step

source ~/.venv/base/bin/activate
<br />
cd project
<br />
pip install Flask==2.1.3
<br />
CAS only runs on version 2.1.3 of Flask and cannot run in later versions
<br />
pip install Werkzeug==2.3.6
<br />
sudo apt install npm
<br />
npm install
<br />
pip install pyOpenSSL
<br />
pip install mysql-connector-python
<br />
python3 server.py
<br />
## Setting up the mysql database:
<br />
1. After setting up the server on your personal computer, connect to the .ssh folder on the command line with the command: ssh -i ~/.ssh/Language-Exchange-3.0_key.pem g_mun@13.66.223.95

2. Activate the virtual environment with the command: source ~/.venv/base/bin/activate

3. Sudo into the mysql environment with the command: sudo mysql

4. Check to see what databases are available with the statement: SHOW DATABASES;

5. If you see a database called ‘language_exchange’, then you’re all set and don’t need to anything else

6. If there isn’t a database called ‘language_exchange’, then run the following mysql statements one at a time to create it:

<br />
CREATE DATABASE language_exchange;
<br />
USE language_exchange;
<br />
CREATE TABLE Users (PersonID varchar(10) NOT NULL, FirstName varchar(255), LastName varchar(255), Email varchar(255), PRIMARY KEY (PersonID), UNIQUE (Email));
CREATE TRIGGER generate_id BEFORE INSERT ON Users FOR EACH ROW SET NEW.PersonID = LEFT(UUID(), 10);
<br />
CREATE TABLE User_Language_Fluency (Language varchar(255), ProficiencyLevel varchar(255), PersonID varchar(10), FOREIGN KEY (PersonID) REFERENCES Users(PersonID));
<br />
CREATE TABLE Waiting_Room (PersonID varchar(10) NOT NULL, JoinedAt TIMESTAMP DEFAULT CURRENT_TIMESTAMP, ExpiryAt TIMESTAMP, FOREIGN KEY(PersonID) REFERENCES Users(PersonID));
<br />
CREATE TABLE Matched_Pairs (Person1 varchar(10), Person2 varchar(10));
<br />
CREATE TABLE User_Goals (GoalDays int, CurrentDays int , PersonID varchar(10) NOT NULL, FOREIGN KEY(PersonID) REFERENCES Users(PersonID)) 
<br />
SHOW TABLES; should now show the following five tables:
<br />
Matched_Pairs
<br />
User_Goals
<br />
User_Language_Fluency 
<br />
Users
<br />
Waiting_Room 
<br />
<br />
7. Exit the mysql environment with the statement: exit and it should return you to our virtual environment 
<br />

## Accessing the website
<br />
1. Now that the server is running, type the following link into your web browser (preferably Chrome): https://13.66.223.95:8080/

2. If you are having issues with the web browser, make sure it can support the website. For example, our website can run on Chrome, but not Safari.

3. This website can only be accessed by the Colorado College community. For the safety of our users, each webpage is protected via CAS authentication. You must type in your CAS credentials when prompted in order to access the website and its features.

