from flask import Flask
from .models import db, seed_data
import os

def create_app():
    ############
    #APP CONFIG#
    ############

    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.urandom(32).hex()
    app.config['SECURITY_PASSWORD_SALT'] = 'cookie-session'
    app.config['SQLALCHEMY_DATABASE_URI'] = "mysql+pymysql://internal_web:cc7fd1a714a1aff199d8248f5f1172e8@localhost/internal_testing"

    #NOTE: For debugging
    #print(app.config['SECRET_KEY'])

    ########
    #ROUTES#
    ########

    # Import and register blueprints
    from .main.routes import main
    from .api.routes import api
    from .api_authenticated.routes import api_authenticated
    
    #Set URL prefixes
    app.register_blueprint(main)
    app.register_blueprint(api, url_prefix='/api')
    app.register_blueprint(api_authenticated, url_prefix='/api/authenticated')

    ##########
    #DATABASE#
    ##########    
    
    db.init_app(app)
    with app.app_context():
        db.drop_all()
        db.create_all()
        seed_data()
    

    return app
