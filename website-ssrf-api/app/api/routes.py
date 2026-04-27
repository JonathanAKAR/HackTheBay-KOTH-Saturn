from flask import Blueprint, jsonify, abort, request, session, current_app
from app.models import db, Users, Artifacts, OneTimePasswords
from hashlib import md5
from random import randint

api = Blueprint('api', __name__)

####################
#CONSTANTS FOR APIS#
####################

APIS = [
    {"api": "/api", "description": "Generates a list of unauthenticated APIs"},
    {"api": "/api/artifacts", "description": "Generates list of currently stored artifacts"},
    {"api": "/api/artifact?id=<id>", "description": "Queries an artifact of a specific artifact"},
    {"api": "/api/authenticate?username=<username>&password=<password>", "description": "Checks authentication with username and password"},
    {"api": "/api/reset-password?username=<username>&password=<new-password>&otp=<4-digit>", "description": "Resets password using a 4-digit OTP and username"},
    {"api": "/api/generate-password-reset-otp?username=<username>", "description": "Generates a 4-digit OTP using a username for password reset"},
    {"api": "/api/user?username=<username>", "description": "Retrieves information about a user using a username"},
    {"api": "/api/authenticated?authorization=<session>", "description": "Generates list of authenticated APIs"}
    ]

#################
#ROUTES FOR APIS#
#################

#/api: generates list of apis (will also include link to /api/authenticated)
@api.route('/')
def get_apis():
    return jsonify(APIS)

#/api/artifacts: generates list of artifacts at museum  
@api.route('/artifacts')
def get_artifacts():

    try:
        artifacts = db.session.scalars(db.select(Artifacts)).all()
        artifacts_list = []

        for artifact in artifacts:
            artifacts_list.append(artifact.to_dict())

        return artifacts_list

    except Exception as e:
        return {"Error_Message": "Something went wrong on our end"}
    
    return artifacts_list

#/api/artifact?id : gets specific artifact  
@api.route('/artifact')
def get_artifact():
    
    id = request.args.get('id')
    
    try:

        id = int(id)
        artifact = db.session.scalars(
            db.select(Artifacts).where(Artifacts.id == id)
            ).first().to_dict()

    except Exception as e:
        
        if id is None:
            return jsonify({"Error_Message": "Please specify an artifact id"})
        else: 
            return jsonify({"Error_Message": "Something went wrong on our end"})
    
    return artifact
    
#/api/authenticate?username=<username>&password=<password> : checks auth with password and username
@api.route('/authenticate')
def authenticate():
    
    username = str(request.args.get('username')).lower()
    password = md5(str(request.args.get('password')).encode()).hexdigest()

    try: 
        #query sql for login
        login_query = db.select(Users.username, Users.password, Users.role).where(
            db.and_(
            Users.username == username, 
            Users.password == password)
            )

        #only need first because username is unique
        results = db.session.execute(login_query).mappings().first()

        if results == None:
            return {"Error_Message": "Error, invalid credentials"}
        
    except Exception as e:
            return {"Error_Message": "Error, something went wrong on our end"}

    #set the following session cookie
    session['username'] = results['username']
    session['role'] = results['role']

    #serialize so we can return
    session_interface = current_app.session_interface
    serializer = session_interface.get_signing_serializer(current_app)
    session_cookie_value = serializer.dumps(dict(session))

    #If successful
    return {"Authorization": session_cookie_value}

#/api/user?username=[username] : grab information about users  
@api.route('/user')
def get_user():
    username = str(request.args.get('username')).lower()

    try:
        #query sql for login
        user_query = db.select(
            Users.id, Users.username, Users.role
            ).where(Users.username == username)
            
        #only need first because username is unique
        user = db.session.execute(user_query).mappings().first()

        if user == None:
            return {"Error_Message": "Error, invalid username"}
        
    except Exception as e:
        return {"Error_Message": "Error, something went wrong on our end"}

    return dict(user)

#/api/generate-password-reset-otp?username=[username]: get OneTimePasswords, will be 4 long!  
@api.route('/generate-password-reset-otp')
def generate_otp():
    #get ID from username
    username = str(request.args.get('username')).lower()

    #Check if username is valid, if so generate OTP
    try: 
        user_query = db.select(
        Users.id
        ).where(Users.username == username)
    
        user_id = db.session.execute(user_query).mappings().first().id

        db.session.add(OneTimePasswords(user_id=user_id,otp=f'{randint(0000,9999):04d}'))
        db.session.commit()

    except Exception as e:
        pass

    #Return generic error message
    return {"Message":"If your username was valid, expect a recovery pin in your email"}

#/api/reset-password?username=<username>&password=<new-pass>&otp=<4-digit> : ask for otp to reset pass  
@api.route('/reset-password')
def reset_password():
    
    username = str(request.args.get('username'))
    password = md5(str(request.args.get('password')).encode()).hexdigest()
    otp = str(request.args.get('otp'))

    try:
        #get user id
        user_query = db.select(Users.id).where(Users.username == username)
        user = db.session.execute(user_query)
        user_id = user.mappings().first().id

        #see if otp in db exists for that ID
        otp_query = db.select(OneTimePasswords).where(
                db.and_(
                OneTimePasswords.user_id == user_id, 
                OneTimePasswords.otp == otp)
        )
        otp_row = db.session.scalars(otp_query).first().to_dict()
        
        if otp_row == None:
            return {"Error_Message": "Error, invalid username, password, or OTP"}
        else:
            db.session.execute(
                db.update(Users)
                .where(Users.id == user_id)
                .values(password=password)
            )
            db.session.delete(db.session.query(OneTimePasswords).filter_by(id=otp_row['id']).first())
            db.session.commit()
            return {"Message": "Authorized, account password reset"}

    except Exception as e:
        return {"Error_Message": "Error, invalid username, password, or OTP"}
    
    #just in case
    return {"Error_Message": "Error, invalid username, password, or OTP"}

    



