from flask import Blueprint, request, render_template, abort, render_template_string
from app import is_logged_in
from lxml import etree


test = Blueprint('test', __name__)

#first endpoint - contact form
@test.route('/1f4b27274c15efd68af5b737716619a2', methods = ['GET', 'POST'])
def contact_form():

    if request.method == 'GET':
        return render_template('contact_form.html', logged_in=is_logged_in())

    xml_string = request.data
    if xml_string is None:
        #TODO: Fix error screen
        return abort(500, description="Error, blank xml detected, cannot proceed")
    
    try:
        #stupid XML doesn't make sense
        parser = etree.XMLParser(resolve_entities=True, load_dtd=True, no_network=False, dtd_validation=False)
        root = etree.fromstring(xml_string, parser)
        name = root.find('.//name').text
        return render_template('contact_form.html', logged_in=is_logged_in(), name=name, submitted=True)


    except Exception as e:
        #TODO: Fix error screen
        return abort(500, description="Error, invalid character in xml detected")
    

#second endpoint
@test.route('/3eea869c2bd7bb605cd920cae23ba4e2', methods = ['GET', 'POST'])
def preferences():

    
    prefs = {
            'theme':         request.form.get('theme', 'dark'),
            'font_size':     render_template_string(str(request.form.get('font_size', '16'))),
            'high_contrast': request.form.get('high_contrast') == '1',
            'language':      request.form.get('language', 'en'),
            'location':      request.form.get('location', 'us'),
        }
    try:
        pass
    except Exception as e:
        return abort(500, description="Error, something went wrong on our end")

    return render_template('/preferences.html', prefs=prefs)
