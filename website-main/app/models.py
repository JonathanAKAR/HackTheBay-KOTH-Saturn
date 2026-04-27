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

class Artifacts(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(1000), nullable=False)
    image_path = db.Column(db.String(200), nullable=False)


################
#INIT DATABASES#
################
def seed_data():
    if Artifacts.query.first() is None:
        artifacts = [
            Artifacts(name='Venus de Milo', description='Ancient Greek marble statue of Aphrodite, believed to have been created between 130 and 100 BCE, known for its missing arms.', image_path='images/venus_de_milo.jpg'),
            Artifacts(name='Winged Victory of Samothrace', description='Hellenistic Greek sculpture representing Nike, the goddess of victory, celebrated for its dynamic movement and realism.', image_path='images/winged_victory_of_samothrace.jpg'),
            Artifacts(name='Discobolus', description='Classical Greek sculpture by Myron depicting an athlete throwing a discus, exemplifying idealized human form and motion.', image_path='images/discobolus.jpg'),
            Artifacts(name='Kritios Boy', description='Early Classical Greek statue notable for its realistic depiction of human anatomy and the introduction of contrapposto stance.', image_path='images/kritios_boy.jpg'),
            Artifacts(name='Augustus of Prima Porta', description='Famous Roman statue of Emperor Augustus depicting him as a youthful and idealized leader, emphasizing imperial power and divine lineage.', image_path='images/augustus_of_prima_porta.jpg'),
            Artifacts(name='Equestrian Statue of Marcus Aurelius', description='Bronze Roman statue of Emperor Marcus Aurelius on horseback, one of the few surviving large-scale bronze statues from antiquity.', image_path='images/equestrian_statue_of_marcus_aurelius.jpg'),
            Artifacts(name='Roman Gladius', description='Short sword used by Roman soldiers, designed for close combat and a key weapon in the success of Roman legions.', image_path='images/roman_gladius.jpg'),
            Artifacts(name='Roman Mosaic Floor Panel', description='Decorative floor artwork made from small colored stones or tiles, often depicting mythological scenes or daily Roman life.', image_path='images/roman_mosaic_floor_panel.jpg'),
            Artifacts(name='Pompeii Fresco', description='Wall painting preserved from the city of Pompeii, offering insight into Roman domestic life, art, and culture before the eruption of Mount Vesuvius.', image_path='images/pompeii_fresco.jpg'),
            Artifacts(name='Roman Oil Lamp', description='Small clay lamp used in ancient Rome, fueled by oil and featuring a wick, often decorated with intricate designs.', image_path='images/roman_oil_lamp.jpg'),
            Artifacts(name='Hoplite Bronze Helmet', description='Protective headgear worn by ancient Greek soldiers, typically made of bronze and designed to cover most of the face and head.', image_path='images/hoplite_bronze_helmet.jpg'),
            Artifacts(name='Ostrakon Voting Shard', description='Piece of pottery used in ancient Athens for voting in ostracism, where citizens could exile individuals from the city.', image_path='images/ostrakon_voting_shard.jpg')
        ]
        db.session.bulk_save_objects(artifacts)
        db.session.commit()