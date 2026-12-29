from pymorphy3 import MorphAnalyzer

FACTOID_TYPE_DEFINITION = "definition"
FACTOID_TYPE_THEOREM = "theorem"
FACTOID_TYPE_OTHER = "other"
FACTOID_TYPES = [FACTOID_TYPE_DEFINITION, FACTOID_TYPE_THEOREM, FACTOID_TYPE_OTHER]

morph = MorphAnalyzer()

# Ошибка неправильного метода.
class MethodNotAllowedError(Exception):
    func = ""
    method = ""
    def __init__(self, func, method):
        self.func = func
        self.method = method 
        
        msg = f"'{func}' поддерживает только {method}"
        super().__init__(msg)

    def __str__(self):
        return f"'{self.func}' поддерживает только {self.method}"


class ImproperParamsError(Exception):
    param = ""
    value = None

    def __init__(self, param, value):
        self.param = param
        self.value = value

        msg = ""
        if value == None:
            msg = f"Не найден параметр {param}"
        else:
            msg = f"Недопустимое значение параметра {param}: {value}"
        super().__init__(msg)

    def __str__(self):
        if self.value == None:
            return f"Не найден параметр {self.param}"
        else:
            return f"Недопустимое значение параметра {self.param}: {self.value}"


def sanitize_punct(s):
    new_s = s
    for i in '!@#$%^&*()_~`"№;:?*[]{}\\|/\',.<>':
        new_s = new_s.replace(i, "")
    return new_s


def normalize(words: list[str]):
    return " ".join([morph.parse(sanitize_punct(word))[0].normal_form for word in words])