from flask import Blueprint, render_template, request, send_from_directory, abort, current_app, send_file
from app.models import db, Artifacts
from app import is_logged_in
from os import makedirs, urandom
from io import BytesIO
import re
import requests

main = Blueprint('main', __name__)

#Index
@main.route('/')
def index():
    return render_template('index.html', logged_in=is_logged_in())

#Footer - Because Claude is stupid had to make this endpoint
@main.route('/footer')
def footer():
    return render_template('footer.html')

#Static pages
@main.route('/philanthropy')
def philanthropy():
    return render_template('philanthropy.html', logged_in=is_logged_in())

@main.route('/plan_your_visit')
def plan_your_visit():
    return render_template('plan_your_visit.html', logged_in=is_logged_in())

#Also image upload path to distinguish initial db entries from user uploads
@main.route('/uploaded_images/<filename>')
def uploaded_images(filename):
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], str(filename))

#museum endpoint
@main.route('/museum')
def museum():
    
    name = request.args.get('q')

    if name is None:
        name = ''

    try:
        filter = re.compile(
            r"(INSERT|DELETE|UPDATE|DROP|HAVING|LIMIT|BENCHMARK|SLEEP|--|;)",
            re.IGNORECASE
        )

        if filter.search(name):
            return render_template('museum.html', sqli_error=True, query=name, artifacts=[], logged_in=is_logged_in())

        artifacts = db.session.execute(
            db.text(f"SELECT * FROM artifacts WHERE name LIKE '%{name}%'")
            ).mappings().all()
        
    except Exception as e:
            return render_template('museum.html', query=name, artifacts=[], logged_in=is_logged_in())
    

    return render_template('museum.html', artifacts=artifacts, logged_in=is_logged_in())


#sync page
@main.route('/sync', methods = ['GET', 'POST'])
def sync():

    if request.method == 'GET':
        return render_template('sync.html', logged_in=is_logged_in())

    sync_url = request.form.get('sync_url')

    try:
        response = requests.get(sync_url)
        file = BytesIO(response.content)
        return send_file(file,
                as_attachment=True,
                download_name=f"{urandom(16).hex()}",
                mimetype=response.headers.get("Content-Type", "application/octet-stream")
        )
    except:
        return render_template('sync.html', logged_in=is_logged_in())

    

