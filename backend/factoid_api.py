from app import db
from disciplines_api import Discipline
from sqlalchemy import select, func, or_
from sqlalchemy.ext.hybrid import hybrid_property
from file_parsing import parse_file
from os.path import basename
from assets_api import create_dummy_images, create_md_doc
import regex
from common import normalize, sanitize_punct, FACTOID_TYPE_OTHER


class FactoidLink(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    source = db.Column(db.Integer, nullable=False)
    target = db.Column(db.Integer, nullable=False)

    def __init__(self, source, target):
        self.source = source
        self.target = target


class Factoid(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(256), nullable=False, unique=True)
    discipline = db.Column(db.Integer, nullable=False)
    module = db.Column(db.Integer, nullable=False)
    content = db.Column(db.Text)
    type = db.Column(db.Text, nullable=False)


    @property
    def links(self):
        links_query = select(FactoidLink.target).filter_by(source=self.id)
        links_result = db.session.execute(links_query).scalars().all()
        return links_result


    def __init__(self, name, discipline, module, content, factoid_type):
        self.name = name
        self.discipline = discipline
        self.module = module
        self.content = content
        self.type = factoid_type


    def __repr__(self):
        return str(self.get_dict())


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
            dct["links"] = self.links
        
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


def insert_links(factoid_id: int, content: str, cache=dict(), links: set=set()):
    words = content.split()

    factoid_id_names = []
    max_link_words = 0

    factoid_id_names = cache['factoid-names']
    max_link_words = cache['max-link-words']

    transformed_content = content

    added_links = links
    normalized_words = normalize([sanitize_punct(w) for w in words]).split()
    skip_words = 0
    for i in range(len(words)):
        if skip_words:
            skip_words -= 1
            continue

        word = words[i]

        if len(word) < 2 and word.lower() == word: continue

        first_symbol = word[0]

        potential_links = [(id, link.lower(), link.count(" ") + 1) for id, link in factoid_id_names if link.lower()[0] == first_symbol.lower()]
        if not potential_links: continue

        potential_links = sorted(potential_links, key=lambda x: x[2], reverse=True)

        norm_src_words = normalized_words[i:i + max_link_words]

        for link_id, pot_link, link_word_cnt in potential_links:
            if link_id == factoid_id: continue
            if link_id in added_links: continue

            source_words = norm_src_words[:link_word_cnt]

            norm_src = sanitize_punct(" ".join(source_words))
            norm_lnk = sanitize_punct(pot_link)

            if norm_src == norm_lnk:
                replace_str = sanitize_punct(' '.join(words[i:i + link_word_cnt]))
                transformed_content = transformed_content.replace(replace_str, f"[{replace_str}](/factoid/{link_id})")
                added_links.add(link_id)
                skip_words = link_word_cnt - 1
                break

    return transformed_content, added_links


def fix_math_expressions(content):
    return regex.subf(r"\n?\$\$\n?", "\n$$\n", content)


def fix_tables(content):
    return regex.subf(r"([^|])\n\|", lambda x: x.captures(1)[0] + "\n\n|" , content)


def fix_blockquotes(content):
    transformed_content_lines = []
    lines = content.split('\n')
    for i, line in enumerate(lines):
        if not line.startswith(">") and i < len(lines) - 1 and lines[i + 1].startswith(">"):
            transformed_content_lines.append("")
        transformed_content_lines.append(line)
        if line.startswith(">") and i < len(lines) - 1 and not lines[i + 1].startswith(">"):
            transformed_content_lines.append("")
        if line.startswith(">") and i == len(lines) - 1:
            transformed_content_lines.append("")
    return "\n".join(transformed_content_lines)


def wikilinks_to_md_links(content, cache):
    factoid_id_names = cache["factoid-names"]
    transformed_content = content
    links = set()
    for link_match in regex.finditer(r"[^!]\[\[(.+?)\|(.+?)\]\]", content):
        _, link_addr, link_text = (i[0] for i in link_match.allcaptures())
        link_addr_match = regex.match(r'(.*?\*{1,3}.+\*{1,3} )?(.+)', link_addr)
        _, link_type, link_name = (i[0] if i else None for i in link_addr_match.allcaptures())
        
        if not link_type:
            transformed_content = transformed_content.replace(f"[[{link_addr}|{link_text}]]", link_text)
            continue

        norm_lnk_name = normalize(link_name.split())
        link_id = None
        for factoid_id, link_name in factoid_id_names:
            if link_name == norm_lnk_name:
                link_id = factoid_id
                break
        if not link_id:
            transformed_content = transformed_content.replace(f"[[{link_addr}|{link_text}]]", link_text)
            continue

        transformed_content = transformed_content.replace(f"[[{link_addr}|{link_text}]]", f"[{link_text}](/factoid/{link_id})")
        links.add(link_id)

    return transformed_content, links


def fix_images(content):
    transformed_content = content
    images = set()
    for link_match in regex.finditer(r"!\[\[(.*)\]\]", content):
        _, image_path = (i[0] for i in link_match.allcaptures())
        image_name = basename(image_path)
        if image_name.endswith(".excalidraw"):
            image_name += ".svg"
        new_image_name = image_name.replace(" ", "_")
        
        transformed_content = transformed_content.replace(f"![[{image_path}]]", f"![{new_image_name}](/assets/images/{new_image_name})")
        images.add(image_name)
    
    return transformed_content, images


def process_factoid(factoid_id, content, cache=dict()):
    if not cache:
        factoid_names_query = select(Factoid.id, Factoid.name)
        factoid_id_names = [(id, normalize(name.split())) for id, name in db.session.execute(factoid_names_query).all()]
        max_link_words = max(*[name.count(" ") + 1 for _, name in factoid_id_names])
    
        cache = {
            "factoid-names": factoid_id_names,
            "max-link-words": max_link_words
        }

    transformed_content = content
    transformed_content, links1 = wikilinks_to_md_links(transformed_content, cache)
    transformed_content, links2 = insert_links(factoid_id, transformed_content, cache, links1)
    transformed_content = fix_math_expressions(transformed_content)
    transformed_content = fix_tables(transformed_content)
    transformed_content, images = fix_images(transformed_content)
    
    return transformed_content, links1.union(links2), list(images)


def create_links(source, targets):
    for target in targets:
        link = FactoidLink(source, target)
        db.session.add(link)
    db.session.flush()


def create_factoid(name, discipline, module, content):
    discipline_ids = db.session.execute(select(Discipline.id)).scalars().all()
    if discipline not in discipline_ids:
        return -1

    db.session.begin()

    factoid = Factoid(name, discipline, module, "", FACTOID_TYPE_OTHER)
    db.session.add(factoid)
    db.session.flush()

    transformed_content, links, images = process_factoid(factoid.id, content)
    factoid.content = transformed_content
    db.session.flush()

    create_links(factoid.id, links)
    create_dummy_images(images)

    db.session.commit()

    return factoid.id


def create_dummy_factoids(factoids, discipline) -> list[Factoid]:
    dummies = []
    for name, module, _, factoid_type in factoids:
        factoid = Factoid(name, discipline, module, "", factoid_type)
        db.session.add(factoid)
        dummies.append(factoid)
    db.session.flush()

    return dummies


def set_factoid_contents(dummies: list[Factoid], contents: list[str]):
    ids = []

    factoid_names_query = select(Factoid.id, Factoid.name)
    factoid_id_names = [(id, normalize(name.split())) for id, name in db.session.execute(factoid_names_query).all()]
    max_link_words = max(*[name.count(" ") + 1 for _, name in factoid_id_names])

    cache = {
        "factoid-names": factoid_id_names,
        "max-link-words": max_link_words
    }
    images = set()

    for factoid, content in zip(dummies, contents):
        transformed_content, links, images_i = process_factoid(factoid.id, content, cache)
        factoid.content = transformed_content
        create_links(factoid.id, links)
        ids.append(factoid.id)
        images = images.union(images_i)
    db.session.flush()

    images = list(images)

    return ids, images


def create_from_file(filename, content, discipline):
    factoids = parse_file(content)

    db.session.begin()
    dummies = create_dummy_factoids(factoids, discipline)

    db.session.begin(nested=True)
    ids, needed_images = set_factoid_contents(dummies, [factoid[2] for factoid in factoids])

    create_dummy_images(needed_images)
    create_md_doc(filename, content)

    db.session.commit()

    return ids, needed_images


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


def search_factoids(prompt):
    transformed_prompt = prompt[0].upper()
    if len(prompt) > 1:
        transformed_prompt += prompt[1:].lower()

    search_query = select(Factoid.id, Factoid.name, Factoid.discipline).filter(Factoid.name.like(transformed_prompt + "%")).limit(7)
    search_result = db.session.execute(search_query).all()
    return [{"id": factoid_id, "name": name, "discipline": discipline} for factoid_id, name, discipline in search_result]