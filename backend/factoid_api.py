from app import db
from disciplines_api import Discipline
from sqlalchemy import select, func, or_
from file_parsing import parse_file
import regex
from common import FACTOID_TYPE_DEFINITION, FACTOID_TYPE_THEOREM, FACTOID_TYPE_OTHER, morph


class Factoid(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(256), nullable=False, unique=True)
    discipline = db.Column(db.Integer, nullable=False)
    module = db.Column(db.Integer, nullable=False)
    content = db.Column(db.Text)
    links = db.Column(db.Text, nullable=True)
    type = db.Column(db.Text, nullable=False)

    def __init__(self, name, discipline, module, content, links, factoid_type):
        self.name = name
        self.discipline = discipline
        self.module = module
        self.content = content
        self.links = ";".join(str(i) for i in links)
        self.type = factoid_type


    def __repr__(self):
        return self.get_dict()


    def get_dict(self, omit_module=False, brief_content=False, add_links=False):
        dct = {
            "id": self.id,
            "name": self.name,
            "discipline": self.discipline,
            "content": self.content,
            "type": self.type
        }
        
        if not omit_module:
            dct["module"] = self.module

        if add_links:
            dct["links"] = [int(i) for i in self.links.split(";")] if self.links else []
        
        if brief_content:
            dict_content = self.content

            if dict_content.startswith('- '): dict_content = dict_content[2:]
            period_idx = dict_content.find(".")
            newl_idx = dict_content.find("\n")

            if dict_content[:period_idx+1] == "1.":
                period_idx = dict_content.find(".", period_idx + 1)

            while 0 <= period_idx < len(dict_content) - 1 and dict_content[period_idx + 1] not in " \n\t":
                period_idx = dict_content.find(".", period_idx + 1)
                if period_idx == -1: break

            if period_idx == -1: period_idx = len(dict_content) + 1
            if newl_idx == -1: newl_idx = len(dict_content) + 1

            dict_content = dict_content[:min(period_idx + 1, newl_idx)]
            if not dict_content.endswith("."):
                dict_content += "..."


            dct["content"] = dict_content 
        
        return dct


def sanitize_punct(s):
    new_s = s
    for i in '!@#$%^&*()_~`"№;:?*[]{}\\|/\',.<>':
        new_s = new_s.replace(i, "")
    return new_s


def normalize(words: list[str]):
    return " ".join([morph.parse(word)[0].normal_form for word in words])


def insert_links(content: str, cache=dict()):
    words = content.split()

    factoid_id_names = []
    max_link_words = 0

    if cache['factoid-names']:
        factoid_id_names = cache['factoid-names']
    else:
        factoid_names_query = select(Factoid.id, Factoid.name)
        factoid_id_names = [(id, normalize(name)) for id, name in db.session.execute(factoid_names_query).all()]
    
    if cache['max-link-words']:
        max_link_words = cache['max-link-words']
    else:
        max_link_words = max(*[name.count(" ") + 1 for _, name in factoid_id_names])

    transformed_content = content

    added_links = []
    normalized_words = normalize(words).split()

    for i in range(len(words)):
        word = words[i]

        if len(word) < 2 and word.lower() == word: continue

        first_symbol_idx = 0
        first_symbol = word[0]

        while (first_symbol == "*"):
            first_symbol_idx += 1
            first_symbol = word[first_symbol_idx]

        potential_links = [(id, link.lower(), link.count(" ") + 1) for id, link in factoid_id_names if link.lower()[0] == first_symbol.lower()]
        if not potential_links: continue

        potential_links = sorted(potential_links, key=lambda x: x[2], reverse=True)

        norm_src_words = normalized_words[i:i + max_link_words]

        for link_id, pot_link, link_word_cnt in potential_links:
            if link_id in added_links: continue

            source_words = norm_src_words[:link_word_cnt]

            norm_src = sanitize_punct(" ".join(norm_src_words))
            norm_lnk = sanitize_punct(pot_link)

            if norm_src == norm_lnk:
                replace_str = sanitize_punct(' '.join(source_words))
                transformed_content = transformed_content.replace(replace_str, f"[{replace_str}](/factoid/{link_id})")
                added_links.append(link_id)
                break

    return transformed_content, added_links


def fix_math_expressions(content):
    return regex.subf(r"[\u0020\S]\$\$\s{0,2}(.+)\s{0,2}\$\$[\u0020\S]?", lambda x: f"\n$$\n{x.captures(1)[0]}\n$$\n", content).replace("\n\n", "\n")


def fix_tables(content):
    return regex.subf(r"([^|])\n\|", lambda x: x.captures(1)[0] + "\n\n|" , content)


def process_factoid(content, cache):
    transformed_content, links = insert_links(content, cache)
    transformed_content = fix_math_expressions(transformed_content)
    transformed_content = fix_tables(transformed_content)
    return transformed_content, links


def create_factoid(name, discipline, module, content):
    discipline_ids = db.session.execute(select(Discipline.id)).scalars().all()
    if discipline not in discipline_ids:
        return -1

    transformed_content, added_links = process_factoid(content)
    factoid = Factoid(name, discipline, module, transformed_content, added_links)
    db.session.add(factoid)
    db.session.commit()

    return factoid.id


def create_dummy_factoids(factoids, discipline) -> list[Factoid]:
    dummies = []
    for name, module, _, factoid_type in factoids:
        factoid = Factoid(name, discipline, module, "", [], factoid_type)
        db.session.add(factoid)
        db.session.flush()
        dummies.append(factoid)
    return dummies


def set_factoid_contents(dummies: list[Factoid], contents: list[str]):
    ids = []

    factoid_names_query = select(Factoid.id, Factoid.name)
    factoid_id_names = [(id, normalize(name)) for id, name in db.session.execute(factoid_names_query).all()]
    max_link_words = max(*[name.count(" ") + 1 for _, name in factoid_id_names])

    cache = {
        "factoid-names": factoid_id_names,
        "max-link-words": max_link_words
    }

    for factoid, content in zip(dummies, contents):
        print(factoid.id)
        transformed_content, links = process_factoid(content, cache)
        factoid.content = transformed_content
        factoid.links = ";".join(str(i) for i in links)
        db.session.flush()
        ids.append(factoid.id)

    return ids


def create_from_file(filename, content, discipline):
    print("start")
    factoids = parse_file(content)

    db.session.begin()
    dummies = create_dummy_factoids(factoids, discipline)

    db.session.begin(nested=True)
    ids = set_factoid_contents(dummies, [factoid[2] for factoid in factoids])

    db.session.commit()
    print("done")
    return ids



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
