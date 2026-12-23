import regex
from common import FACTOID_TYPE_DEFINITION, FACTOID_TYPE_THEOREM, FACTOID_TYPE_OTHER, morph

term_match_str = r"[\w $\\\{\}\(\)\[\]\-\^,=+_.]+"


def get_heading_level(line: str):
    if not line.startswith("#"): return 1000
    level = 0
    while level < len(line) and line[level] == "#": level += 1
    return level


def find_factoid_chunks(content: str) -> list[tuple[str, int, str]]:
    lines = content.split("\n")
    chunks = []
    module = 0

    for i in range(len(lines)):
        line = lines[i]
        if line.startswith("# "):
            matches = regex.match(r"# Модуль (\d+)", line)
            _, module_no = [match[0] if match else None for match in matches.allcaptures()]
            module = int(module_no)
            continue

        if line.startswith("#### "):
            matches = regex.match(r"#### \*{0,3}(\w+ [\d\.]+)?\*{0,3} ?(" + term_match_str + ")?", line)
            if not matches: continue
            _, factoid_type, name = [match[0] if match else None for match in matches.allcaptures()]
            if factoid_type: 
                factoid_type = factoid_type[:-1]
                if factoid_type.lower().startswith("определение"):
                    factoid_type = FACTOID_TYPE_DEFINITION
                elif factoid_type.lower().startswith("теорема"):
                    factoid_type = FACTOID_TYPE_THEOREM
                else:
                    factoid_type = FACTOID_TYPE_OTHER
            else:
                factoid_type = FACTOID_TYPE_OTHER

            chunk = ""
            for j in range(i + 1, len(lines)):
                chunk_line = lines[j]
                if get_heading_level(chunk_line) <= 4: break
                chunk += chunk_line + "\n"
            chunk = chunk.strip(" \n")

            chunks.append((name, module, chunk, factoid_type))

    return chunks


def transform_name(raw_name, content):
    parsed_words = [morph.parse(word)[0] for word in raw_name.split()]

    # Основным словом в определении будем считать первое существительное.
    # Все прилагательные, которые идут до него, будем считать относящимися к этому существительному,
    # и, как следствие, будем пытаться их согласовать.
    # Эти правила применимы не ко всем определениям, поэтому в дальнейшем будем их дополнять.

    first_noun_idx = None
    for i in range(len(parsed_words)):
        parse = parsed_words[i]
        if 'NOUN' in parse.tag:
            first_noun_idx = i
            break

    if first_noun_idx is None:
        # raise NotImplementedError("TODO: поддержка генерации имён, где в курсиве не выделено существительное")
        return None

    first_noun = parsed_words[first_noun_idx].normalized
    parsed_words[first_noun_idx] = first_noun
    for i in range(first_noun_idx):
        parse = parsed_words[i]
        new_parse = parse
        if 'ADJF' in parse.tag and i < first_noun_idx:
            new_parse = new_parse.inflect({first_noun.tag.case, first_noun.tag.gender, first_noun.tag.number})
        parsed_words[i] = new_parse

    name = " ".join(parse.word for parse in parsed_words)
    name = name[0].upper() + name[1:]
    return name



def fix_factoid_names(_chunks: list[tuple[str, int, str, str]]) -> list[tuple[str, int, str, str]]:
    chunks = _chunks
    for i in range(len(chunks)):
        chunk = chunks[i]
        name, module, content, factoid_type = chunk

        if name != None: continue

        matches = regex.findall(r"\*" + term_match_str + r"\*", content)
        if not matches:
            # raise ValueError(f"В содержимом \"{factoid_type}\" нет курсивных слов. Определение имени невозможно.")
            continue

        raw_name = matches[0][1:-1]
        name = transform_name(raw_name, content)

        chunks[i] = (name, module, content, factoid_type)

    return chunks


def parse_file(content: str) -> list[tuple[str, int, str, str]]:
    factoid_chunks = find_factoid_chunks(content)
    fixed_factoids = fix_factoid_names(factoid_chunks)
    return fixed_factoids