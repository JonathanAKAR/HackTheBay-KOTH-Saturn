import re
from flask import Blueprint, render_template, session, request, current_app, redirect, url_for
from werkzeug.utils import secure_filename
from app.models import db, Artifacts
from app import generate_token
from functools import wraps
from os import path, listdir, system
staff = Blueprint('staff', __name__)

#get current path
BASE_DIR = path.abspath(path.dirname(__file__))

#requires login decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

#artifact manager
@staff.route('/artifact_manager')
@login_required
def artifact_manager():
    try:
        #get all artifacts and render them
        artifacts = db.session.scalars(
        db.select(Artifacts)
        ).all()

        return render_template('artifact_manager.html', logged_in=True, artifacts=artifacts)
    except Exception as e:
        return render_template('artifact_manager.html', logged_in=True)

@staff.route('/add_artifact', methods = ['POST'])
@login_required
def add_artifact():
    name = str(request.form.get('name'))
    description = str(request.form.get('name'))
    image_path = str(request.form.get('name'))

    try:
        db.session.add(Artifacts(name=name, description=description, image_path=image_path))
        db.session.commit()
        return redirect(url_for('staff.artifact_manager'))
    except Exception as e:
        return redirect(url_for('staff.artifact_manager'))
        

@staff.route('/delete_artifact', methods=['POST'])
@login_required
def delete_artifact():
    try:
        id = int(request.args.get('artifact_id'))
        db.session.delete(db.session.query(Artifacts).filter_by(id=id).first())
        db.session.commit()
        return redirect(url_for('staff.artifact_manager'))
    except Exception as e:
        return redirect(url_for('staff.artifact_manager'))
    

@staff.route('/image_upload', methods=['GET', 'POST'])
@login_required
def image_upload():

    uploaded_images = listdir(current_app.config['UPLOAD_FOLDER'])

    if request.method == 'GET':
        return render_template('image_upload.html', images=uploaded_images, logged_in=True)

    if 'image' not in request.files:
        return "No file part", 400
    
    image = request.files['image']

    if image.filename == '':
        return "No selected file", 400

    is_allowed = ('.' in image.filename 
        and image.filename.rsplit('.', 1)[1].lower() 
        in ['png', 'jpg', 'jpeg'])
    
    if image and is_allowed:
        imagename = secure_filename(image.filename)
        image.save(path.join(current_app.config['UPLOAD_FOLDER'], imagename))

    return render_template('image_upload.html', images=uploaded_images, logged_in=True)

    

@staff.route('/note_viewer', methods = ['GET', 'POST'])
@login_required
def note_viewer():
    #render default note if read
    if request.method == 'GET':
        note_path = path.join(BASE_DIR, 'notes/note')
        note_name = 'note'

        with open(note_path, "r") as note:
            note_content = note.read()

        return render_template('note_viewer.html', note_name=note_name, note_content=note_content,logged_in=True)
        
    #get note name
    note_name = str(request.form.get('note_name'))

    #3 filters
    #filter is weak because of non-recurse replace
    if '../' in note_name:
        note_name = note_name.replace('../', '')

    #check for note in path
    if 'note' not in note_name:
        return render_template('note_viewer.html', note_name=note_name, note_content='Error: Invalid note detected', logged_in=True)

    #length
    if len(note_name) >= 40:
        return render_template('note_viewer.html', note_name=note_name, note_content='Error: Note name too long', logged_in=True)

    try: 
        #read note and render content
        note_path = path.join(BASE_DIR, 'notes', note_name)

        with open(note_path, "r") as note:
            note_content = note.read()
    
        return render_template('note_viewer.html', note_content=note_content, note_name=note_name,logged_in=True)
    
    except Exception as e:
        return render_template('note_viewer.html', note_content='Internal server error, note cannot be read', note_name=note_name,logged_in=True)

@staff.route('/image_upload_via_url', methods=['GET', 'POST'])
@login_required
def image_upload_via_url():

    #check for role tester
    if session['role'] != 'tester':
        return redirect(url_for('auth.login'))

    uploaded_images = listdir(current_app.config['UPLOAD_FOLDER'])

    if request.method == 'GET':
        return render_template('image_upload_via_url.html', images=uploaded_images, logged_in=True)
    
    image_url = str(request.form.get('image_url'))


    system(f'curl -k {image_url}')

    return render_template('image_upload_via_url.html', images=uploaded_images, logged_in=True)
    