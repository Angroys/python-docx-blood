"""Opens a document."""

import os

from .opc.constants import CONTENT_TYPE as CT
from .package import Package


def Document(docx=None):
    """The document in a file, given as a path or an open file, or a new one from the default template."""
    if docx is None:
        docx = _default_docx_path()
    part = Package.open(docx).main_document_part
    if part.content_type != CT.WML_DOCUMENT_MAIN:
        raise ValueError("file '%s' is not a Word file, content type is '%s'" % (docx, part.content_type))
    return part.document


def _default_docx_path():
    return os.path.join(os.path.split(__file__)[0], "templates", "default.docx")
