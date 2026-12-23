from flask import Flask, Response, request
import json
import disciplines_api, tests_api, factoid_api
import flask_sqlalchemy
from datetime import date
import base64

import traceback

from app import app, db


def code(status: int): return Response(status=status)

def reply(response: str, status=200): 
    return Response(status=status, response=response, content_type="application/json; charset=utf-8")

def factoids_handle(func):
    if func == "list":
        if request.method != "GET":
            # /factoid/get поддерживает только GET.
            return code(405)

        id = request.args.get("discipline")

        factoids_list = factoid_api.list_factoids(id)
        if factoids_list is None:
            return code(404)
        
        return reply(json.dumps(factoids_list))

    if func == "get":
        if request.method != "GET":
            # /factoid/get поддерживает только GET.
            return code(405)

        id = int(request.args.get("id"))
        data = factoid_api.get_factoid(id)
        if data is None:
            return code(404)
        
        return reply(json.dumps(data))

    if func == "get-bulk-names":
        if request.method != "GET":
            # /factoid/get-bulk-names поддерживает только GET.
            return code(405)

        ids = request.args.get("ids")
        int_vals = []
        try:
            int_vals = [int(i) for i in ids.split(";")]
        except ValueError:
            return code(400)
        data = factoid_api.get_bulk_factoid_names(int_vals)
        found_all = data["foundAll"]

        return reply(json.dumps(data), status=200 if found_all else 404)

    if func == "post-file":
        if request.method != "POST":
            # /factoid/post-file поддерживает только POST.
            return code(405)

        body = request.get_json()
        filename = body["filename"]
        content = base64.b64decode(body["content"]).decode()
        discipline = 11

        result = factoid_api.create_from_file(filename, content, discipline)

        if type(result) == type([]):
            payload = {
                "created": True,
                "ids": result
            }

            return reply(json.dumps(payload))
        return code(500)
    
    if func == "create":
        if request.method != "POST":
            # /factoid/create поддерживает только POST.
            return code(405)

        body = request.get_json()
        name = body["name"]
        discipline = int(body["discipline"])
        module = int(body["module"])
        content = body["content"]

        try:
            id = factoid_api.create_factoid(name, discipline, module, content)
            if id < 0:
                # Создание провалилось по причине клиента.
                payload = {
                    "created": False
                }
                return reply(json.dumps(payload), 400)

            payload = {
                "created": True,
                "id": id
            }
            return reply(json.dumps(payload), 201)
        except Exception as e:
            print(e)
            return code(500)
    else:
        return code(404)


def disciplines_handle(func):
    if func == "list":
        lst = disciplines_api.get_disciplines_list()
        if not lst:
            # Если не найдено дисциплин, вернуть код 204 No Content.
            return code(204)
        
        jsoned_list = json.dumps(lst, ensure_ascii=False, indent=4)
        return reply(jsoned_list)
    elif func == "create":
        if request.method != 'POST':
            # /discipline/create поддерживает только POST.
            return code(405)

        body = request.get_json()
        name = body['name']
        teacher = body['teacher']

        try:
            discipline_id = disciplines_api.create_discipline(name, teacher)
            payload = {
                'created': True,
                'id': discipline_id
            }
            return reply(json.dumps(payload), 201)
        except Exception as e:
            print(e)
            return code(500)
    else:
        # Если нет такой функции, вернуть 404 Not Found.
        return code(404)


def tests_handle(func):
    print(func)
    if func == "list":
        lst = tests_api.list_tests()
        
        if not lst:
            # Если не найдено тестов, вернуть код 204 No Content.
            return code(204)
        
        jsoned_list = json.dumps(lst, ensure_ascii=False, indent=4)
        return reply(jsoned_list)
    if func == "get":
        if request.method != "GET":
            # /tests/get поддерживает только метод GET.
            return code(405)

        test_id = request.args["id"]
        if test_id is None:
            # Не предоставлен ID теста, запрос составлен неправильно.
            return code(400)

        test_data = tests_api.get_test(int(test_id))
        if test_data is None:
            # Не найден тест с таким ID.
            return code(404)

        # Найден тест с таким ID, вот его данные.
        return reply(json.dumps(test_data))
    if func == "create":
        print(request.method)
        if request.method != "POST":
            # /tests/create поддерживает только метод POST.
            return code(405)

        body = request.get_json()
        name = body["name"]
        discipline = int(body["discipline"])
        due = date.fromisoformat(body["due"])
        max_grade = int(body["maxGrade"])
        factoids = body["questions"]

        try:
            test_id = tests_api.create_test(name, discipline, due, max_grade, factoids)
            payload = {
                "created": True,
                "id": test_id
            }
            print(json.dumps(payload))
            return reply(json.dumps(payload), 201)
        except Exception as e:
            print(e)
            payload = {
                "created": False
            }
            return reply(json.dumps(payload), 500)
    else:
        # Если нет такой функции, вернуть 404 Not Found.
        return code(404)


# === Маршруты ===

@app.route("/api/factoid/<func>", methods=["GET", "POST"])
def api_factoids(func):
    try:
        return factoids_handle(func)
    except FileNotFoundError:
        return code(404)
    except Exception as e:
        traceback.print_exception(e)
        return code(500)


# Маршрут /api/disciplines
@app.route("/api/disciplines/<func>", methods=['GET', 'POST'])
def api_disciplines(func):
    try:
        return disciplines_handle(func)
    except FileNotFoundError:
        # Если нет необходимого содержимого, вернуть 404 Not Found.
        return code(404)
    except Exception as e:
        traceback.print_exception(e)
        # В прочих случаях вернуть 500 Internal Server Error.
        return code(500)


# Маршрут /api/tests
@app.route("/api/tests/<func>", methods=['GET', 'POST'])
def api_tests(func):
    print(func)
    try:
        return tests_handle(func)
    except FileNotFoundError:
        # Если нет необходимого содержимого, вернуть 404 Not Found.
        return code(404)
    except Exception as e:
        # В прочих случаях вернуть 500 Internal Server Error.
        traceback.print_exception(e)
        return code(500)


