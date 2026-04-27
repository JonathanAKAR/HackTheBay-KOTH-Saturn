from flask import Blueprint, jsonify, request, current_app
from flask.sessions import SecureCookieSessionInterface
from app.models import db, Users, Artifacts
from functools import wraps
from hashlib import md5
from requests import get
import re

api_authenticated = Blueprint('api_authenticated', __name__)

####################
#CONSTANTS FOR APIS#
####################

AUTHENTICATED_APIS = [
    {
        "api": "/api/authenticated?authorization=<session>", 
        "description": "Generates a list of authenticated APIs"
    },
    {
        "api": "/api/authenticated/create-artifacts?authorization=<session>&name=<name>&description=<description>&image_path=<path>",
        "description": "Creates an entry in the Artifact table"
    },
    {
        "api": "/api/authenticated/delete-artifacts?authorization=<session>&id=<id>",
        "description": "Deletes an entry in the Artifact table"
    },
    {
        "api": "/api/authenticated/create-user?authorization=<session>&username=<username>&password=<password>",
        "description": "Creates administrative users"
    },
    {
        "api": "/api/authenticated/upload-image-via-url?authorization=<session>&url=<url>",
        "description": "Uploads an image via URL (Security issues from website should be fixed here)"
    }
]

##################################
#DECORATOR TO CHECK FOR LOGGED IN#
##################################

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        authorization = request.args.get('authorization')
        
        if not authorization:
            return {
                "Error_Message": "The authorization token you have sent is either invalid or expired, please log in to obtain a new one"
            }

        # Use Flask's session interface
        session_interface = SecureCookieSessionInterface()
        serializer = session_interface.get_signing_serializer(current_app)

        if serializer is None:
            return {"Error_Message": "Server misconfigured"}

        try:
            session_data = serializer.loads(authorization)
        except Exception:
            return {
                "Error_Message": "The authorization token you have sent is either invalid or expired, please log in to obtain a new one"
            }        
        print("Session data:", session_data)

        return f(*args, **kwargs)
    return decorated_function

############################
#UNAUTHENTICATED API ROUTES#
############################

#Layer 2:
#/api/authenticated: Generates a list of authenticated apis  
@api_authenticated.route('/')
@login_required
def get_authenticated_apis():
    return jsonify(AUTHENTICATED_APIS)

#/api/authenticated/create-artifacts?authorization=<session>&name=<name>&description=<description>&image_path=<path>: Creates an entry in the Artifact table
@api_authenticated.route('/create-artifacts')
@login_required
def create_artifacts():
    name = request.args.get('name')
    description = request.args.get('description')
    image_path = request.args.get('image_path')

    if name is None or description is None or image_path is None:
        return {"Error_Message": "name, description, or image_path not set"}

    try:
        db.session.add(Artifacts(name=name, description=description, image_path=image_path))
        db.session.commit()
        return {"Message": "Success"}
    except Exception as e:
        return {"Error_Message": "Something went wrong on our end"}
    

#/api/authenticated/delete-artifacts?authorization=<session>&id=<id>: Delete an entry in the artifact table
@api_authenticated.route('/delete-artifacts')
@login_required
def delete_artifacts():

    try: 
        id = int(request.args.get('id'))
    except:
        return {"Error_Message": "id is not set or not an integer"}

    try:
        db.session.delete(db.session.query(Artifacts).filter_by(id=id).first())
        db.session.commit()
        return {"Message": "Success"}
    except Exception as e:
        return {"Error_Message": "Something went wrong on our end"}


#/api/authenticated/create-user?authorization=<session>&username=<username>&password=<password>: Creates administrative users
@api_authenticated.route('/create-user')
@login_required
def create_users():
    username = request.args.get('username')
    password = request.args.get('password')
    
    if username is None or password is None:
        return {"Error_Message": "username or password not set"}

    try:
        password = md5(str(password).encode()).hexdigest()
        db.session.add(Users(username=username,password=password,role="admin"))
        db.session.commit()
        return {"Message": "Success"}
    except Exception as e:
        return {"Error_Message": "Something went wrong on our end"}

#/api/authenticated/upload-image-via-url?url=<url>: Upload image via URL more securely than on current website
@api_authenticated.route('/upload-image-via-url')
@login_required
def image_upload_via_url():
    url = request.args.get('url')

    if url is None:
        return {"Error_Message": "Please supply a url"}

    try:
        response = get(url)
        return {"Message": "Success"}
    except Exception as e:
        return {"Error_Message": "Something went wrong on our end"}