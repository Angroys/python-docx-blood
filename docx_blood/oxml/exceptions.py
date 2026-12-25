"""Errors about the XML of a document."""


class XmlchemyError(Exception):
    """The base of these errors."""


class InvalidXmlError(XmlchemyError):
    """The XML breaks the schema, for example because a required child is missing."""
