from flask import Blueprint, render_template, request, redirect, session, url_for
from app.models import db, Users
from hashlib import md5
auth = Blueprint('auth', __name__)

#Login
@auth.route('/login', methods = ['GET', 'POST'])
def login():
    #Check if used is logged in, if so, throw back to dashboard
    if session.get('username'):
        return redirect(url_for('staff.artifact_manager'))

    if request.method == 'GET':
        return render_template('login.html')
    
    username = str(request.form.get('username'))
    password = md5(str(request.form.get('password')).encode()).hexdigest()

    try: 
        login_query = db.select(Users.username, Users.password, Users.role).where(
            db.and_(
            Users.username == username, 
            Users.password == password)
            )

        #only need first because username is unique
        results = db.session.execute(login_query).mappings().first()

        if results == None:
            return render_template('login.html', error="Invalid credentials")
    except Exception as e:
            return render_template('login.html', error="Something went wrong on our end")

    #set the following session cookie
    session['username'] = results['username']
    session['role'] = results['role']

    return redirect(url_for('staff.artifact_manager'))

#Logout
@auth.route('/logout')
def logout():
    session.clear()
    return redirect('/')
