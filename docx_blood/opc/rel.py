"""Relationships between parts."""

from .oxml import CT_Relationships


class Relationships(dict):
    """The relationships from one part, by id."""

    def __init__(self, baseURI):
        super().__init__()
        self._baseURI = baseURI
        self._target_parts_by_rId = {}

    def add_relationship(self, reltype, target, rId, is_external=False):
        rel = self[rId] = _Relationship(rId, reltype, target, self._baseURI, is_external)
        if not is_external:
            self._target_parts_by_rId[rId] = target
        return rel

    def get_or_add(self, reltype, target_part):
        """The relationship of a type to a part."""
        rel = self._get_matching(reltype, target_part)
        return self.add_relationship(reltype, target_part, self._next_rId) if rel is None else rel

    def get_or_add_ext_rel(self, reltype, target_ref):
        """The id of the relationship to something outside the package."""
        rel = self._get_matching(reltype, target_ref, is_external=True)
        if rel is None:
            rel = self.add_relationship(reltype, target_ref, self._next_rId, is_external=True)
        return rel.rId

    def part_with_reltype(self, reltype):
        """The only part with a type of relationship; an error if there are none or several."""
        return self._get_rel_of_type(reltype).target_part

    @property
    def related_parts(self):
        return self._target_parts_by_rId

    @property
    def xml(self):
        e = CT_Relationships.new()
        for rel in self.values():
            e.add_rel(rel.rId, rel.reltype, rel.target_ref, rel.is_external)
        return e.xml

    def _get_matching(self, reltype, target, is_external=False):
        for rel in self.values():
            if rel.reltype == reltype and rel.is_external == is_external:
                if (rel.target_ref if is_external else rel.target_part) == target:
                    return rel
        return None

    def _get_rel_of_type(self, reltype):
        found = [rel for rel in self.values() if rel.reltype == reltype]
        if not found:
            raise KeyError("no relationship of type '%s' in collection" % reltype)
        if len(found) > 1:
            raise ValueError("multiple relationships of type '%s' in collection" % reltype)
        return found[0]

    @property
    def _next_rId(self):
        n = 1
        while "rId%d" % n in self:
            n += 1
        return "rId%d" % n


class _Relationship:
    """One relationship."""

    def __init__(self, rId, reltype, target, baseURI, external=False):
        self._rId = rId
        self._reltype = reltype
        self._target = target
        self._baseURI = baseURI
        self._is_external = bool(external)

    is_external = property(lambda self: self._is_external)
    reltype = property(lambda self: self._reltype)
    rId = property(lambda self: self._rId)

    @property
    def target_part(self):
        if self._is_external:
            raise ValueError(
                "target_part property on _Relationship is undefined when target mode is External"
            )
        return self._target

    @property
    def target_ref(self):
        """The address, or the name of the part relative to the source."""
        return self._target if self._is_external else self._target.partname.relative_ref(self._baseURI)
