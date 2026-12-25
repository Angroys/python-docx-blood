"""Comments."""

import datetime as dt

from ._proxy import through
from .blkcntnr import BlockItemContainer


class Comments:
    """The comments of a document."""

    def __init__(self, comments_elm, comments_part):
        self._comments_elm = comments_elm
        self._comments_part = comments_part

    def __iter__(self):
        return (Comment(e, self._comments_part) for e in self._comments_elm.comment_lst)

    def __len__(self):
        return len(self._comments_elm.comment_lst)

    def add_comment(self, text="", author="", initials=""):
        """Adds a comment. Each line of `text` is a paragraph."""
        e = self._comments_elm.add_comment()
        e.author = author
        e.initials = initials
        e.date = dt.datetime.now(dt.timezone.utc)
        comment = Comment(e, self._comments_part)
        if text != "":
            first, *others = text.split("\n")
            comment.paragraphs[0].add_run(first)
            for line in others:
                comment.add_paragraph(text=line)
        return comment

    def get(self, comment_id):
        e = self._comments_elm.get_comment_by_id(comment_id)
        return None if e is None else Comment(e, self._comments_part)


class Comment(BlockItemContainer):
    """A comment, which holds paragraphs and tables."""

    def __init__(self, comment_elm, comments_part):
        super().__init__(comment_elm, comments_part)
        self._comment_elm = comment_elm

    def add_paragraph(self, text="", style=None):
        paragraph = super().add_paragraph(text, style)
        if style is None:
            # The style may not be defined, so only its id is set.
            paragraph._p.style = "CommentText"
        return paragraph

    author = through("_comment_elm", "author", "Who wrote the comment.")
    comment_id = through("_comment_elm", "id", "The number of the comment.", read_only=True)
    initials = through("_comment_elm", "initials", "The initials of the author, or None.")
    timestamp = through("_comment_elm", "date", "When the comment was written, or None.", read_only=True)

    @property
    def text(self):
        """The text of the paragraphs, one per line."""
        return "\n".join(p.text for p in self.paragraphs)
