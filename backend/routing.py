from flask import Flask, Response, request, send_from_directory
import json, base64, regex, traceback, os.path
import disciplines_api, tests_api, factoid_api, assets_api
from datetime import date
from common import MethodNotAllowedError, ImproperParamsError

from app import app, db

def allow_method(func, method):
    if request.method != method:
        raise MethodNotAllowedError(func, method)


def code(status: int): return Response(status=status)


def reply(response: str, status=200): 
    return Response(status=status, response=json.dumps(response), content_type="application/json; charset=utf-8")


def req_url_params(*args: list[str]):
    params = []
    for key in args:
        try:
            value = request.args.get(key)
            if value.isnumeric(): value = int(value)
            elif regex.match(r"\d\d\d\d-\d\d-\d\d", value):
                value = date.fromisoformat(value)
            params.append(value)
        except KeyError:
            raise ImproperParamsError(key, None)
        except ValueError:
            value = request.args.get(key)
            raise ImproperParamsError(key, value)
    return tuple(params)


def req_body_params(*args: list[str]):
    params = []
    body = request.get_json()
    for key in args:
        try:
            value = body[key]
            if type(value) != type(""):
                params.append(value)
                continue
            if value.isnumeric(): value = int(value)
            elif regex.match(r"\d\d\d\d-\d\d-\d\d", value):
                value = date.fromisoformat(value)
            params.append(value)
        except KeyError:
            raise ImproperParamsError(key, None)
        except ValueError:
            raise ImproperParamsError(key, body[key])
    return tuple(params)



def factoids_handle(func):
    if func == "list":
        allow_method(func, "GET")

        id = request.args.get("discipline")

        factoids_list = factoid_api.list_factoids(id)
        if factoids_list is None:
            return code(404)
        
        return reply(factoids_list)

    if func == "get":
        allow_method(func, "GET")

        id = int(request.args.get("id"))
        data = factoid_api.get_factoid(id)
        if data is None:
            return code(404)
        
        return reply(data)

    if func == "get-bulk-names":
        allow_method(func, "GET")

        ids = request.args.get("ids")
        int_vals = []
        try:
            int_vals = [int(i) for i in ids.split(";")]
        except ValueError:
            return code(400)
        data = factoid_api.get_bulk_factoid_names(int_vals)
        found_all = data["foundAll"]

        return reply(data, status=200 if found_all else 404)

    if func == "post-file":
        allow_method(func, "POST")

        body = request.get_json()
        filename = body["filename"]
        content = base64.b64decode(body["content"]).decode()
        discipline = 11

        ids, images = factoid_api.create_from_file(filename, content, discipline)

        if type(ids) == type([]):
            payload = {
                "created": True,
                "ids": ids,
                "images": images
            }

            return reply(payload)
        return code(500)

    if func == "search":
        allow_method(func, "GET")

        prompt = request.args.get("prompt")
        if not prompt:
            return code(400)

        search_results = factoid_api.search_factoids(prompt)
        return reply(search_results)
    if func == "create":
        allow_method(func, "POST")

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
                return reply(payload, 400)

            payload = {
                "created": True,
                "id": id
            }
            return reply(payload, 201)
        except Exception as e:
            print(e)
            return code(500)
    else:
        return code(404)


def disciplines_handle(func):
    if func == "list":
        allow_method(func, "GET")

        lst = disciplines_api.get_disciplines_list()
        if not lst:
            # Если не найдено дисциплин, вернуть код 204 No Content.
            return code(204)
        
        return reply(lst)
    elif func == "create":
        allow_method(func, "POST")

        body = request.get_json()
        name = body['name']
        teacher = body['teacher']

        try:
            discipline_id = disciplines_api.create_discipline(name, teacher)
            payload = {
                'created': True,
                'id': discipline_id
            }
            return reply(payload, 201)
        except Exception as e:
            print(e)
            return code(500)
    else:
        # Если нет такой функции, вернуть 404 Not Found.
        return code(404)


def tests_handle(func):
    if func == "list":
        allow_method(func, "GET")
        lst = tests_api.list_tests()
        
        if not lst:
            # Если не найдено тестов, вернуть код 204 No Content.
            return code(204)
        
        return reply(lst)
    if func == "get":
        allow_method(func, "GET")

        test_id = request.args["id"]
        if test_id is None:
            # Не предоставлен ID теста, запрос составлен неправильно.
            return code(400)

        test_data = tests_api.get_test(int(test_id))
        if test_data is None:
            # Не найден тест с таким ID.
            return code(404)

        # Найден тест с таким ID, вот его данные.
        return reply(test_data)
    if func == "create":
        allow_method(func, "POST")

        body = request.get_json()
        name = body["name"]
        discipline = int(body["discipline"])
        due = date.fromisoformat(body["due"])
        max_grade = int(body["maxGrade"])
        questions = body["questions"]

        try:
            test_id = tests_api.create_test(name, discipline, due, max_grade, questions)
            payload = {
                "created": True,
                "id": test_id
            }
            return reply(payload, 201)
        except Exception as e:
            print(e)
            payload = {
                "created": False
            }
            return reply(payload, 500)
    elif func == "generate-quiz":
        allow_method(func, "GET")

        test_id = int(request.args.get("id"))
        q_cnt = int(request.args.get("count"))

        quiz = tests_api.generate_quiz(test_id, q_cnt)
        return reply(quiz)
    else:
        # Если нет такой функции, вернуть 404 Not Found.
        return code(404)


def assets_handle(func):
    if func == "post-image":
        body = request.get_json()
        name = body["filename"]
        content = base64.b64decode(body["content"])

        assets_api.create_image(name, content)
        payload = {
            "created": True
        }
        return reply(payload, status=201)
    else:
        return code(404)


# === Маршруты ===

@app.route("/api/factoid/<func>", methods=["GET", "POST"])
def api_factoids(func):
    try:
        return factoids_handle(func)
    except MethodNotAllowedError:
        return code(405)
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
    except MethodNotAllowedError:
        return code(405)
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
    try:
        return tests_handle(func)
    except MethodNotAllowedError:
        return code(405)
    except FileNotFoundError:
        # Если нет необходимого содержимого, вернуть 404 Not Found.
        return code(404)
    except Exception as e:
        # В прочих случаях вернуть 500 Internal Server Error.
        traceback.print_exception(e)
        return code(500)


@app.route("/api/assets/<func>", methods=['POST'])
def api_assets(func):
    try:
        return assets_handle(func)
    except MethodNotAllowedError:
        return code(405)
    except FileNotFoundError:
        # Если нет необходимого содержимого, вернуть 404 Not Found.
        return code(404)
    except Exception as e:
        # В прочих случаях вернуть 500 Internal Server Error.
        traceback.print_exception(e)
        return code(500)


# Маршрут /assets
@app.route("/assets/<path:filename>", methods=['GET'])
def get_asset(filename):
    return send_from_directory(app.config['ASSETS_DIR'], filename)