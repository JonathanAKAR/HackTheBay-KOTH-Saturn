from flask import Flask, render_template, request, session, redirect
from .models import db, seed_data
from dotenv import load_dotenv
import ctypes
from ctypes.util import find_library
import os
import secrets
import shutil

libc = ctypes.CDLL(find_library('c')) #get path of libc for randomization
load_dotenv()

def generate_token():
    token = b""
    for _ in range(4):
        num = libc.rand()
        token += num.to_bytes(4, 'little')
    return token.hex()

def create_app():
    ############################
    #INIT RANDOM UPLOADED NAMES#
    ############################
    #Initialize filenames
    seed = 6781249576123
    libc.srand(seed)
    filenames = [str(generate_token()) + f'.{i + 1}.png' for i in range(10)]
    basedir = os.path.abspath(os.path.dirname(__file__))

    ############
    #APP CONFIG#
    ############

    app = Flask(__name__)
    app.config['SECRET_KEY'] = str(generate_token()) #Token randomization
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
    app.config['UPLOAD_FOLDER'] = os.path.join(basedir, os.getenv('UPLOAD_PATH'))

    #NOTE: For debugging
    #print(app.config['SECRET_KEY'])

    #############################
    #INIT RANDOM UPLOADED IMAGES#
    #############################
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    uploaded_images = os.listdir(app.config['UPLOAD_FOLDER'])
    
    #delete images
    for image in uploaded_images:
        os.remove(os.path.join(app.config['UPLOAD_FOLDER'], image))

    #now move all images from initial_images to uploaded_images
    initial_images = os.listdir(os.path.join(basedir,'initial_images'))
    #make new images
    for i in range(10):
        
        image = initial_images[i]
        random_name = filenames[i]

        #copy images
        shutil.copy(
            os.path.join(basedir, 'initial_images', image), 
            os.path.join(app.config['UPLOAD_FOLDER'], image)
            )
        #rename images
        os.rename(
            os.path.join(app.config['UPLOAD_FOLDER'], image), 
            os.path.join(app.config['UPLOAD_FOLDER'], random_name)
            )
    


    ########
    #ROUTES#
    ########

    # Import and register blueprints
    from .main.routes import main
    from .auth.routes import auth
    from .staff.routes import staff
    from .test.routes import test
    
    #Set URL prefixes
    app.register_blueprint(main)
    app.register_blueprint(auth, url_prefix='/auth')
    app.register_blueprint(staff, url_prefix='/staff')
    app.register_blueprint(test, url_prefix='/test/administration/')


    ##############
    #FOR REQUESTS#
    ##############
    #pre-route, lowercase the request
    @app.before_request
    def lower_case_route():
        if request.path != request.path.lower():
            return redirect(request.path.lower(), code=301)

    ##########
    #DATABASE#
    ##########    
    db.init_app(app)

    with app.app_context():
        #wipe just incase
        db.session.execute(db.text('DROP TABLE IF EXISTS artifacts'))

        #create and init db
        db.create_all()
        seed_data()

    return app

#OTHER FUNCTIONS
def is_logged_in():
    if 'username' not in session:
        return False
    return True