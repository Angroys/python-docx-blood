"""python-docx-blood: reads, writes and changes Word documents with the API of python-docx.

The work is done by a library written in Blood. The original is python-docx 1.2.0, copyright (c) 2013 Steve Canny,
under the MIT licence.
"""

from .api import Document
from .opc.constants import CONTENT_TYPE as _CT
from .opc.constants import RELATIONSHIP_TYPE as _RT
from .opc.part import PartFactory as _PartFactory
from .opc.parts.coreprops import CorePropertiesPart as _CorePropertiesPart
from .parts.comments import CommentsPart as _CommentsPart
from .parts.document import DocumentPart as _DocumentPart
from .parts.hdrftr import FooterPart as _FooterPart
from .parts.hdrftr import HeaderPart as _HeaderPart
from .parts.image import ImagePart as _ImagePart
from .parts.numbering import NumberingPart as _NumberingPart
from .parts.settings import SettingsPart as _SettingsPart
from .parts.styles import StylesPart as _StylesPart

__version__ = "1.2.0"
__all__ = ["Document"]


def _part_class_selector(content_type, reltype):
    return _ImagePart if reltype == _RT.IMAGE else None


_PartFactory.part_class_selector = _part_class_selector
_PartFactory.part_type_for.update(
    {
        _CT.OPC_CORE_PROPERTIES: _CorePropertiesPart,
        _CT.WML_COMMENTS: _CommentsPart,
        _CT.WML_DOCUMENT_MAIN: _DocumentPart,
        _CT.WML_FOOTER: _FooterPart,
        _CT.WML_HEADER: _HeaderPart,
        _CT.WML_NUMBERING: _NumberingPart,
        _CT.WML_SETTINGS: _SettingsPart,
        _CT.WML_STYLES: _StylesPart,
    }
)
