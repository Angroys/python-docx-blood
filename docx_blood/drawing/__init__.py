"""Drawings in a run."""

from ..shared import Parented


class Drawing(Parented):
    def __init__(self, drawing, parent):
        super().__init__(parent)
        self._drawing = self._element = drawing

    @property
    def has_picture(self):
        """Whether the drawing is a picture, not a chart or something else."""
        inside = "a:graphic/a:graphicData/pic:pic"
        return bool(self._drawing.xpath("./wp:inline/%s | ./wp:anchor/%s" % (inside, inside)))

    @property
    def image(self):
        """The first image of the picture."""
        rIds = self._drawing.xpath(".//pic:blipFill/a:blip/@r:embed")
        if not rIds:
            raise ValueError("drawing does not contain a picture")
        return self.part.related_parts[rIds[0]].image
