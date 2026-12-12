from app import db
from disciplines_api import Discipline
from sqlalchemy import select, func, or_
import pymorphy3

class Factoid(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(256), nullable=False, unique=True)
    discipline = db.Column(db.Integer, nullable=False)
    module = db.Column(db.Integer, nullable=False)
    content = db.Column(db.Text)
    links = db.Column(db.Text, nullable=True)

    def __init__(self, name, discipline, module, content, links):
        self.name = name
        self.discipline = discipline
        self.module = module
        self.content = content
        self.links = ";".join(str(i) for i in links)


    def __repr__(self):
        return self.get_dict()


    def get_dict(self, omit_module=False, brief_content=False, add_links=False):
        dct = {
            "id": self.id,
            "name": self.name,
            "discipline": self.discipline,
            "content": self.content,
        }
        
        if not omit_module:
            dct["module"] = self.module

        if add_links:
            dct["links"] = [int(i) for i in self.links.split(";")] if self.links else []
        
        if brief_content:
            period_idx = self.content.find(".")
            newl_idx = self.content.find("\n")

            if period_idx == -1: period_idx = len(self.content) + 1
            if newl_idx == -1: newl_idx = len(self.content) + 1

            dct["content"] = self.content[:min(period_idx + 1, newl_idx)]
        
        return dct


def sanitize_punct(s):
    new_s = s
    for i in '!@#$%^&*()_~`"№;:?*[]{}\\|/\',.<>':
        new_s = new_s.replace(i, "")
    return new_s


def insert_links(name: str, content: str):
    words = content.split()
    morph_analyzer = pymorphy3.MorphAnalyzer()

    transformed_content = content

    added_links = []

    for i in range(len(words)):
        word = words[i]

        if len(word) < 2 and word.lower() == word: continue

        first_symbol_idx = 0
        first_symbol = word[0]

        while (first_symbol == "*"):
            first_symbol_idx += 1
            first_symbol = word[first_symbol_idx]

        potential_links_query = select(Factoid.id, Factoid.name).filter(Factoid.name.like(f"{first_symbol.upper()}%"))
        potential_links = db.session.execute(potential_links_query).all()
        potential_links = [(link[0], link[1].lower()) for link in potential_links]
        potential_links = sorted(potential_links, key=lambda x: x[1].count(" "), reverse=True)

        for link_id, pot_link in potential_links:
            if link_id in added_links: continue

            link_words = pot_link.count(" ") + 1
            if i + link_words > len(words): continue

            source_words = words[i:i + link_words]
            parsed_srcwrds = [morph_analyzer.parse(swrd)[0].normal_form for swrd in source_words]
            parsed_lnkwrds = [morph_analyzer.parse(lwrd)[0].normal_form for lwrd in pot_link.split()]

            norm_src = sanitize_punct(" ".join(parsed_srcwrds))
            norm_lnk = sanitize_punct(" ".join(parsed_lnkwrds))

            if norm_src == norm_lnk:
                replace_str = ' '.join(source_words)
                transformed_content = transformed_content.replace(replace_str, f"[{replace_str}](/factoid/{link_id})")
                added_links.append(link_id)
                break

    return transformed_content, added_links


def create_factoid(name, discipline, module, content):
    discipline_ids = db.session.execute(select(Discipline.id)).scalars().all()
    if discipline not in discipline_ids:
        return -1

    transformed_content, added_links = insert_links(name, content)
    factoid = Factoid(name, discipline, module, transformed_content, added_links)
    db.session.add(factoid)
    db.session.commit()

    return factoid.id


def list_factoids(id):
    max_module = db.session.query(
        func.max(Factoid.module)
    ).filter(Factoid.discipline == id).scalar()
    if (max_module is None):
        return []
    
    factoids_list = []
    for module in range(1, max_module + 1):
        factoids_i = db.session.execute(select(Factoid).filter_by(discipline=id, module=module)).scalars().all()
        factoids_list.append(
            [factoid.get_dict(omit_module=True, brief_content=True) for factoid in factoids_i]
        )

    return factoids_list



def get_factoid(id):
    try:
        query = select(Factoid).filter_by(id=id)
        data = db.session.execute(query).scalar_one()
        return data.get_dict(add_links=True)
    except:
        return None


def get_bulk_factoid_names(ids):
    print(ids)
    query = select(Factoid.id, Factoid.name).filter(or_(*[Factoid.id == fid for fid in ids]))
    data = db.session.execute(query).all()
    dict_data = [{ "id": i[0], "name": i[1] } for i in data]
    if len(dict_data) == len(ids):
        return {"foundAll": True, "data": dict_data, "notFound": []}

    # Некоторые ID не были найдены
    not_found = []
    found_ids = [dct["id"] for dct in dict_data]

    for fid in ids:
        if fid not in found_ids:
            not_found.append(fid)

    return {"foundAll": False, "data": dict_data, "notFound": not_found}
