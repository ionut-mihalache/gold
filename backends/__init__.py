"""Target-language generation backends.

Each backend receives the target-language construct taken from the types
block, the symbolic name and the opaque value, and returns one source line.
Adding a target language means adding an entry here and the language name
in the lexer (LANGUAGE token).
"""


def _php_const(construct, name, value):
    return f"{construct} {name} = {value};"


def _js_const(construct, name, value):
    return f"{construct} {name} = {value};"


BACKENDS = {
    "php": {"const": _php_const},
    "js": {"const": _js_const},
}
