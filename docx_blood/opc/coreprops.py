"""The core properties of a document."""

from .._proxy import through


class CoreProperties:
    """Title, author and so on, read from and written to the part for them."""

    def __init__(self, element):
        self._element = element

    author = through("_element", "author_text", "Who wrote the document.")
    category = through("_element", "category_text", "The category.")
    comments = through("_element", "comments_text", "A description.")
    content_status = through("_element", "contentStatus_text", "Such as `Draft`.")
    created = through("_element", "created_datetime", "When the document was made, in UTC.")
    identifier = through("_element", "identifier_text", "An identifier, such as an ISBN.")
    keywords = through("_element", "keywords_text", "Words to search for.")
    language = through("_element", "language_text", "The language.")
    last_modified_by = through("_element", "lastModifiedBy_text", "Who changed the document last.")
    last_printed = through("_element", "lastPrinted_datetime", "When it was last printed, in UTC.")
    modified = through("_element", "modified_datetime", "When it was last changed, in UTC.")
    revision = through("_element", "revision_number", "How often it was saved; at least 1 when assigned.")
    subject = through("_element", "subject_text", "The subject.")
    title = through("_element", "title_text", "The title.")
    version = through("_element", "version_text", "The version.")
