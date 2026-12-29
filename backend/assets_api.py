from app import app, db
from os.path import basename, join
from sqlalchemy import select

class Asset(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(256), nullable=False)
    type = db.Column(db.String(16), nullable=False)
    path = db.Column(db.Text)

    def __init__(self, name, type, path):
        self.name = name
        self.type = type
        self.path = path


def fix_name(raw_name):
    name = raw_name

    name = str(basename(name))
    name = name.replace(" ", "_")

    return name


def create_dummy_image(name):
    name = fix_name(name)
    asset = Asset(name, "image", None)
    db.session.add(asset)
    db.session.flush()


def create_image(name, content):
    name = fix_name(name)
    path = join(app.config['ASSETS_DIR'], 'images', name)
    
    asset_query = select(Asset).filter_by(name=name, type="image")
    asset = db.session.execute(asset_query).one_or_none()
    if not asset:
        asset = Asset(name, "image", None)
        db.session.add(asset)
        db.session.flush()
    else:
        asset = asset[0]

    asset.path = fix_name(name)
    db.session.flush()

    with open(path, 'wb') as file:
        file.write(content)


def create_dummy_images(names):
    ids = []
    for name in names:
        name = basename(name)
        asset = Asset(name, "image", None)
        db.session.add(asset)
        db.session.flush()
        ids.append(asset.id)
    return ids


def create_dummy_md_doc(name):
    name = basename(name)
    asset = Asset(name, "md-doc", None)
    db.session.add(asset)
    db.session.flush()


def create_md_doc(name, content):
    name = basename(name)
    path = join(app.config['ASSETS_DIR'], 'md-docs', name)
    
    asset_query = select(Asset).filter_by(name=name, type="md-doc")
    asset = db.session.execute(asset_query).one_or_none()
    if not asset:
        asset = Asset(name, "md-doc", None)
        db.session.add(asset)
        db.session.flush()
    else:
        asset = asset[0]

    asset.path = fix_name(name)
    db.session.flush()

    with open(path, 'w') as file:
        file.write(content)
