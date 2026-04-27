from flask import Flask, render_template, render_template_string
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = "mysql+pymysql://internal_web:cc7fd1a714a1aff199d8248f5f1172e8@localhost/internal_testing"
db = SQLAlchemy(app)


@app.route('/')
def index():
    artifacts = db.session.execute(
    db.text(f"SELECT * FROM artifacts")
    ).mappings().all()

    #basically rendering template on a row by row basis so that one syntax error does not screw up the rest of the rows
    output = []
    for artifact in artifacts:
        try:
            output.append(render_template_string(render_template("artifact.html", artifact=artifact)))
        except:
            pass
    print(output)
    
    return render_template('index.html', rows=output)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=6767)