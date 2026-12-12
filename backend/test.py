import pymorphy3

morph = pymorphy3.MorphAnalyzer()

words = "слова словечные"
parsed = morph.parse(words.split())
for word in parsed:
    print(word.normal_form)