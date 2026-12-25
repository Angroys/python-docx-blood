"""The main part of a Word document."""

from ..document import Document
from ..opc.constants import RELATIONSHIP_TYPE as RT
from ..shape import InlineShapes
from ..shared import lazyproperty
from .comments import CommentsPart
from .hdrftr import FooterPart, HeaderPart
from .numbering import NumberingPart
from .settings import SettingsPart
from .story import StoryPart
from .styles import StylesPart


class DocumentPart(StoryPart):
    """`/word/document.xml`, which leads to the styles, settings, headers and so on."""

    def add_footer_part(self):
        part = FooterPart.new(self.package)
        return part, self.relate_to(part, RT.FOOTER)

    def add_header_part(self):
        part = HeaderPart.new(self.package)
        return part, self.relate_to(part, RT.HEADER)

    @property
    def comments(self):
        return self._comments_part.comments

    @property
    def core_properties(self):
        return self.package.core_properties

    @property
    def document(self):
        return Document(self._element, self)

    def drop_header_part(self, rId):
        self.drop_rel(rId)

    def footer_part(self, rId):
        return self.related_parts[rId]

    def get_style(self, style_id, style_type):
        """The style with an id, or the default one."""
        return self.styles.get_by_id(style_id, style_type)

    def get_style_id(self, style_or_name, style_type):
        """The id of a style, or None for the default one."""
        return self.styles.get_style_id(style_or_name, style_type)

    def header_part(self, rId):
        return self.related_parts[rId]

    @lazyproperty
    def inline_shapes(self):
        return InlineShapes(self._element.body, self)

    @lazyproperty
    def numbering_part(self):
        try:
            return self.part_related_by(RT.NUMBERING)
        except KeyError:
            part = NumberingPart.new()
            self.relate_to(part, RT.NUMBERING)
            return part

    def save(self, path_or_stream):
        self.package.save(path_or_stream)

    @property
    def settings(self):
        return self._settings_part.settings

    @property
    def styles(self):
        return self._styles_part.styles

    def _related_or_default(self, reltype, kind):
        """The part with a type of relationship, which is made if the document has none."""
        try:
            return self.part_related_by(reltype)
        except KeyError:
            part = kind.default(self.package)
            self.relate_to(part, reltype)
            return part

    @property
    def _comments_part(self):
        return self._related_or_default(RT.COMMENTS, CommentsPart)

    @property
    def _settings_part(self):
        return self._related_or_default(RT.SETTINGS, SettingsPart)

    @property
    def _styles_part(self):
        return self._related_or_default(RT.STYLES, StylesPart)
