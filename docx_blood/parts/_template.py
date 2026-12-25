"""The files new parts start from."""

import os


def template(name):
    with open(os.path.join(os.path.dirname(__file__), "..", "templates", name), "rb") as f:
        return f.read()
