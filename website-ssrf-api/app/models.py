from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

#################
#BUILD DATABASES#
#################
class Users(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    #Requires MD5 - Not gonna force it because IDK how to
    password = db.Column(db.String(32), nullable=False)
    role = db.Column(db.String(50), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "password": self.password,
            "role": self.role
            }

class Artifacts(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(1000), nullable=False)
    image_path = db.Column(db.String(200), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "image_path": self.image_path
            }

class OneTimePasswords(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    otp = db.Column(db.String(4), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "otp": self.otp,
            }


################
#INIT DATABASES#
################
def seed_data():
    if Users.query.first() is None:  # Only seed if the table is empty
        users = [
            Users(username='jeremy', password='1743333e9931c17662fa31d063d84cc0', role='admin'),
        ]
        db.session.bulk_save_objects(users)
        db.session.commit()

    if Artifacts.query.first() is None:
        artifacts = [
            Artifacts(name='Venus de Milo', description='Ancient Greek marble statue of Aphrodite, believed to have been created between 130 and 100 BCE, known for its missing arms.', image_path='images/venus_de_milo.jpg'),
            Artifacts(name='Winged Victory of Samothrace', description='Hellenistic Greek sculpture representing Nike, the goddess of victory, celebrated for its dynamic movement and realism.', image_path='images/winged_victory_of_samothrace.jpg'),
            Artifacts(name='Discobolus', description='Classical Greek sculpture by Myron depicting an athlete throwing a discus, exemplifying idealized human form and motion.', image_path='images/discobolus.jpg'),
            Artifacts(name='Kritios Boy', description='Early Classical Greek statue notable for its realistic depiction of human anatomy and the introduction of contrapposto stance.', image_path='images/kritios_boy.jpg'),
            Artifacts(name='Augustus of Prima Porta', description='Famous Roman statue of Emperor Augustus depicting him as a youthful and idealized leader, emphasizing imperial power and divine lineage.', image_path='images/augustus_of_prima_porta.jpg'),
            Artifacts(name='Equestrian Statue of Marcus Aurelius', description='Bronze Roman statue of Emperor Marcus Aurelius on horseback, one of the few surviving large-scale bronze statues from antiquity.', image_path='images/equestrian_statue_of_marcus_aurelius.jpg'),
        ]
        db.session.bulk_save_objects(artifacts)
        db.session.commit()