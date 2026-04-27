from flask import Blueprint

main = Blueprint('main', __name__)

@main.route('/')
def index():
    return "Test API site for devs only, please request /api for list of interactions"