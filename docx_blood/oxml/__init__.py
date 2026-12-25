"""Says which class stands for which element."""

from .comments import CT_Comment, CT_Comments
from .coreprops import CT_CoreProperties
from .document import CT_Body, CT_Document
from .drawing import CT_Drawing
from .numbering import CT_Num, CT_NumLvl, CT_NumPr, CT_Numbering
from .parser import OxmlElement, parse_xml, register_element_cls
from .section import CT_HdrFtr, CT_HdrFtrRef, CT_PageMar, CT_PageSz, CT_SectPr, CT_SectType
from .settings import CT_Settings
from .shape import (
    CT_Anchor,
    CT_Blip,
    CT_BlipFillProperties,
    CT_GraphicalObject,
    CT_GraphicalObjectData,
    CT_Inline,
    CT_NonVisualDrawingProps,
    CT_Picture,
    CT_PictureNonVisual,
    CT_Point2D,
    CT_PositiveSize2D,
    CT_ShapeProperties,
    CT_Transform2D,
)
from .shared import CT_DecimalNumber, CT_OnOff, CT_String
from .styles import CT_LatentStyles, CT_LsdException, CT_Style, CT_Styles
from .table import (
    CT_Height,
    CT_Row,
    CT_Tbl,
    CT_TblGrid,
    CT_TblGridCol,
    CT_TblLayoutType,
    CT_TblPr,
    CT_TblPrEx,
    CT_TblWidth,
    CT_Tc,
    CT_TcPr,
    CT_TrPr,
    CT_VMerge,
    CT_VerticalJc,
)
from .text.font import CT_Color, CT_Fonts, CT_Highlight, CT_HpsMeasure, CT_RPr, CT_Underline, CT_VerticalAlignRun
from .text.hyperlink import CT_Hyperlink
from .text.pagebreak import CT_LastRenderedPageBreak
from .text.paragraph import CT_P
from .text.parfmt import CT_Ind, CT_Jc, CT_PPr, CT_Spacing, CT_TabStop, CT_TabStops
from .text.run import CT_Br, CT_Cr, CT_NoBreakHyphen, CT_PTab, CT_R, CT_Text

__all__ = ["OxmlElement", "parse_xml"]

_CLASSES = {
    CT_Anchor: "wp:anchor",
    CT_Blip: "a:blip",
    CT_BlipFillProperties: "pic:blipFill",
    CT_Body: "w:body",
    CT_Br: "w:br",
    CT_Color: "w:color",
    CT_Comment: "w:comment",
    CT_Comments: "w:comments",
    CT_CoreProperties: "cp:coreProperties",
    CT_Cr: "w:cr",
    CT_DecimalNumber: (
        "w:abstractNumId w:gridAfter w:gridBefore w:gridSpan w:ilvl w:numId w:outlineLvl w:startOverride"
        " w:uiPriority"
    ),
    CT_Document: "w:document",
    CT_Drawing: "w:drawing",
    CT_Fonts: "w:rFonts",
    CT_GraphicalObject: "a:graphic",
    CT_GraphicalObjectData: "a:graphicData",
    CT_HdrFtr: "w:ftr w:hdr",
    CT_HdrFtrRef: "w:footerReference w:headerReference",
    CT_Height: "w:trHeight",
    CT_Highlight: "w:highlight",
    CT_HpsMeasure: "w:sz",
    CT_Hyperlink: "w:hyperlink",
    CT_Ind: "w:ind",
    CT_Inline: "wp:inline",
    CT_Jc: "w:jc",
    CT_LastRenderedPageBreak: "w:lastRenderedPageBreak",
    CT_LatentStyles: "w:latentStyles",
    CT_LsdException: "w:lsdException",
    CT_NoBreakHyphen: "w:noBreakHyphen",
    CT_NonVisualDrawingProps: "pic:cNvPr wp:docPr",
    CT_Num: "w:num",
    CT_NumLvl: "w:lvlOverride",
    CT_NumPr: "w:numPr",
    CT_Numbering: "w:numbering",
    CT_OnOff: (
        "w:b w:bCs w:bidiVisual w:caps w:cs w:dstrike w:emboss w:evenAndOddHeaders w:i w:iCs w:imprint"
        " w:keepLines w:keepNext w:locked w:noProof w:oMath w:outline w:pageBreakBefore w:qFormat w:rtl"
        " w:semiHidden w:shadow w:smallCaps w:snapToGrid w:specVanish w:strike w:titlePg w:unhideWhenUsed"
        " w:vanish w:webHidden w:widowControl"
    ),
    CT_P: "w:p",
    CT_PPr: "w:pPr",
    CT_PTab: "w:ptab",
    CT_PageMar: "w:pgMar",
    CT_PageSz: "w:pgSz",
    CT_Picture: "pic:pic",
    CT_PictureNonVisual: "pic:nvPicPr",
    CT_Point2D: "a:off",
    CT_PositiveSize2D: "a:ext wp:extent",
    CT_R: "w:r",
    CT_RPr: "w:rPr",
    CT_Row: "w:tr",
    CT_SectPr: "w:sectPr",
    CT_SectType: "w:type",
    CT_Settings: "w:settings",
    CT_ShapeProperties: "pic:spPr",
    CT_Spacing: "w:spacing",
    CT_String: "w:basedOn w:name w:next w:pStyle w:rStyle w:tblStyle",
    CT_Style: "w:style",
    CT_Styles: "w:styles",
    CT_TabStop: "w:tab",
    CT_TabStops: "w:tabs",
    CT_Tbl: "w:tbl",
    CT_TblGrid: "w:tblGrid",
    CT_TblGridCol: "w:gridCol",
    CT_TblLayoutType: "w:tblLayout",
    CT_TblPr: "w:tblPr",
    CT_TblPrEx: "w:tblPrEx",
    CT_TblWidth: "w:tcW",
    CT_Tc: "w:tc",
    CT_TcPr: "w:tcPr",
    CT_Text: "w:t",
    CT_TrPr: "w:trPr",
    CT_Transform2D: "a:xfrm",
    CT_Underline: "w:u",
    CT_VMerge: "w:vMerge",
    CT_VerticalAlignRun: "w:vertAlign",
    CT_VerticalJc: "w:vAlign",
}
for _cls, _tags in _CLASSES.items():
    for _tag in _tags.split():
        register_element_cls(_tag, _cls)
