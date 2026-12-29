from datetime import date, datetime, timedelta
from random import randint
from app import db
from factoid_api import Factoid
from disciplines_api import get_discipline_names
from sqlalchemy import select, or_
from common import FACTOID_TYPE_DEFINITION, FACTOID_TYPE_THEOREM, normalize, sanitize_punct
import regex, random


class TestFactoidLink(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    test_id = db.Column(db.Integer, nullable=False)
    factoid_id = db.Column(db.Integer, nullable=False)

    def __init__(self, test_id, factoid_id):
        self.test_id = test_id
        self.factoid_id = factoid_id


class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    prompt = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text, nullable=False)
    test_id = db.Column(db.Integer, nullable=False)

    def __init__(self, prompt, answer, test_id):
        self.prompt = prompt
        self.answer = answer
        self.test_id = test_id


def remove_cursive(content):
    excluded = ["обозначение"]
    transformed_content = content

    for match in regex.finditer(r"\*(.+)\*", content):
        cursive_text = match.captures(1)[0]
        if sanitize_punct(cursive_text.lower()) in excluded: continue
        transformed_content = transformed_content.replace(f"*{cursive_text}*", "[__]")

    return transformed_content


class Test(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), nullable=False)
    discipline = db.Column(db.Integer, nullable=False)
    due = db.Column(db.Date, nullable=False)
    max_grade = db.Column(db.Integer, nullable=False)

    @property
    def questions_answers(self):
        qna_s = []
        factoids_query = select(TestFactoidLink.factoid_id).filter_by(test_id=self.id)
        factoid_ids = db.session.execute(factoids_query).scalars().all()

        for fid in factoid_ids:
            fquery = select(Factoid.name, Factoid.type, Factoid.content).filter_by(id=fid)
            factoid_name, factoid_type, factoid_content = db.session.execute(fquery).one()
            if factoid_type == FACTOID_TYPE_DEFINITION:
                question = "Сформулируйте определение: *" + factoid_name + "*."
            elif factoid_type == FACTOID_TYPE_THEOREM:
                question = "Сформулируйте теорему: *" + factoid_name + "*."
            else:
                question = "Сформулируйте: *" + factoid_name + "*."
            transformed_content = remove_cursive(factoid_content)
            qna_s.append({"question": question, "answer": transformed_content})

        questions_query = select(Question.prompt, Question.answer).filter_by(test_id=self.id)
        qna_result = db.session.execute(questions_query).all()
        qna_result = [{"question": question, "answer": answer} for question, answer in qna_result]
        qna_s.extend(qna_result)

        return qna_s


    def __init__(self, name, discipline, due, max_grade):
        self.name = name
        self.discipline = discipline
        self.due = due
        self.max_grade = max_grade

    
    def get_dict(self):
        discipline_names = get_discipline_names()
        dt = datetime(self.due.year, self.due.month, self.due.day)
        # Необходимо здесь умножить на 1 000, так как timestamp считает секунды,
        # тогда как в JS Date.now() возвращает миллисекунды.
        timestamp = dt.timestamp() * 1000

        return {
            "id": self.id,
            "name": self.name,
            "discipline": self.discipline if discipline_names is None else discipline_names[self.discipline],
            "due": timestamp,
            "maxGrade": self.max_grade,
            "questions": self.questions_answers
        }


def transform_test_factoids(raw_factoids, discipline):
    modules = {int(m) for m in regex.findall(r"\{(\d+)\}", raw_factoids)}

    processed_factoids = []

    for module in modules:
        query = select(Factoid.id).where(Factoid.module == module).where(Factoid.discipline == discipline)
        factoids = db.session.execute(query).scalars().all()
        processed_factoids.extend(factoids)
        raw_factoids.replace(f"{{{module}}}", "")
        raw_factoids.replace(";;", ";")

    return ";".join([str(i) for i in processed_factoids])



def list_tests():
    tests_list = Test.query.all()
    return [test.get_dict() for test in tests_list]


def get_test(test_id: int):
    test_query = select(Test).filter_by(id=test_id)
    test_data = db.session.execute(test_query).one_or_none()
    if test_data is None: return None

    return test_data.t[0].get_dict()


def create_test_factoid_links(test_id: int, module: int):
    factoids_query = select(Factoid.id).filter_by(module=module)
    ids = db.session.execute(factoids_query).scalars().all()
    for factoid_id in ids:
        link = TestFactoidLink(test_id, factoid_id)
        db.session.add(link)
    db.session.flush()


def create_questions(questions: list[dict], test_id: int):
    for question in questions:
        if question.get("module") != None:
            create_test_factoid_links(test_id, question.get("module"))
        if question.get("question") != None and question.get("answer") != None:
            prompt = question.get("question")
            answer = question.get("answer")
            q_obj = Question(prompt, answer, test_id)
            db.session.add(q_obj)
    db.session.flush()


def create_test(name: str, discipline: int, due: date, max_grade: int, questions: list) -> int:
    test = Test(name, discipline, due, max_grade)
    db.session.add(test)
    db.session.flush()

    create_questions(questions, test.id)

    db.session.commit()
    
    return test.id


def generate_quiz(test_id: int, questions_cnt: int):
    test_query = select(Test).filter_by(id=test_id)
    test_data = db.session.execute(test_query).one()[0]

    qna = test_data.questions_answers
    random.shuffle(qna)
    qna = qna[:questions_cnt]

    quiz = []
    
    all_answers = [q["answer"] for q in qna]
    answers_per_q = min(len(all_answers), 4)
    for q in qna:
        question = q["question"]
        answer = q["answer"]

        answers = [answer]
        for _ in range(answers_per_q - 1):
            idx = random.randint(0, len(all_answers) - 1)
            while all_answers[idx] in answers: idx = random.randint(0, len(all_answers) - 1)
            answers.append(all_answers[idx])
        random.shuffle(answers)
        correct = answers.index(answer)

        quiz_question = dict()
        quiz_question["question"] = question
        quiz_question["answers"] = answers
        quiz_question["correct"] = correct
        quiz.append(quiz_question)

    random.shuffle(quiz)
    return quiz