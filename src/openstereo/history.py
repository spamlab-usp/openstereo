"""States of a project, for undo and redo (no Qt).

A :class:`ProjectState` copies what can be edited - the list of items with
their names, visibility, layers and styles, the view settings and the data
plugins keep in the project (``Project.extras``) - but not the datasets:
datasets are immutable (an operation makes a new one), so the state keeps
a reference to the same object, caches included.

The desktop program keeps its history in ``gui/undo.py``, OpenStereo Web in
``webapp/site/bridge.py``.
"""
from __future__ import annotations

import copy
from dataclasses import asdict

from . import registry as R
from .i18n import _

__all__ = ["MERGE_SECONDS", "UNDO_LIMIT", "ProjectState", "describe", "mergeable"]

MERGE_SECONDS = 1.0
UNDO_LIMIT = 200


def _layer_key(layer):
    return layer.kind, layer.visible, type(layer.style).__name__, asdict(layer.style)


def _item_key(it):
    return (it.uid, it.name, it.visible, id(it.data), it.set_overlap, asdict(it.traverse), it.source,
            [_layer_key(lyr) for lyr in it.layers], it.unavailable_layers)


def _saved_extras(project) -> dict:
    """The plugin data as saved, for every registered key: a key a plugin has
    not used yet counts as its default, so first use is not an edit."""
    return {k: t.save(project.extras[k] if k in project.extras else t.default())
            for k, t in R.PROJECT_DATA.items()}


def _put(extras: dict, key, value):
    """Set ``extras[key]``, keeping the list or dictionary object a panel may
    hold (as the view settings are updated in place)."""
    old = extras.get(key)
    if isinstance(old, list) and isinstance(value, list):
        old[:] = value
    elif isinstance(old, dict) and isinstance(value, dict):
        old.clear()
        old.update(value)
    elif value is None:
        extras.pop(key, None)
    else:
        extras[key] = value


class ProjectState:
    """What of a project can be edited, with the datasets shared."""

    def __init__(self, project):
        self.items = self._copy_items(project.items)
        self.view = copy.deepcopy(project.view)
        self.view3d = copy.deepcopy(project.view3d)
        self.unavailable = copy.deepcopy(project.unavailable)
        self.extras = copy.deepcopy(project.extras)
        self.key = self.key_of(project)

    @staticmethod
    def key_of(project):
        return ([_item_key(it) for it in project.items], asdict(project.view), asdict(project.view3d),
                len(project.unavailable), _saved_extras(project))

    @staticmethod
    def _copy_items(items):
        memo = {id(it.data): it.data for it in items}  # datasets are immutable: shared, not copied
        return copy.deepcopy(items, memo)

    def apply(self, project):
        """Put this state into ``project`` (new item objects; the view settings
        are updated in place, as panels hold them)."""
        project.items[:] = self._copy_items(self.items)
        for target, src in ((project.view, self.view), (project.view3d, self.view3d)):
            for k, v in vars(copy.deepcopy(src)).items():
                setattr(target, k, v)
        project.unavailable[:] = copy.deepcopy(self.unavailable)
        for key in set(project.extras) - set(self.extras):  # made after this state: back to the default
            _put(project.extras, key, R.PROJECT_DATA[key].default() if key in R.PROJECT_DATA else None)
        for key, value in self.extras.items():
            _put(project.extras, key, copy.deepcopy(value))

    def changed_parts(self, other: "ProjectState"):
        """What differs from ``other``: a frozenset of ("layer", uid, i) /
        ("item", uid) / ("view",) / ("extra", key[, i]) / ("structure",)
        entries. Plugin data saved as a list gives ("extra", key, i) for each
        element that changed, and ("structure",) when its length changes."""
        a_items, a_view, a_v3d, a_un, a_ex = self.key
        b_items, b_view, b_v3d, b_un, b_ex = other.key
        parts = set()
        if a_view != b_view or a_v3d != b_v3d:
            parts.add(("view",))
        for key in set(a_ex) | set(b_ex):
            x, y = a_ex.get(key), b_ex.get(key)
            if x == y:
                continue
            if isinstance(x, list) and isinstance(y, list):
                if len(x) != len(y):
                    parts.add(("structure",))
                else:
                    parts.update(("extra", key, i) for i, (u, v) in enumerate(zip(x, y)) if u != v)
            else:
                parts.add(("extra", key))
        if [k[0] for k in a_items] != [k[0] for k in b_items] or a_un != b_un:
            return frozenset(parts | {("structure",)})
        for ka, kb in zip(a_items, b_items):
            if ka[:7] != kb[:7] or ka[8] != kb[8]:
                parts.add(("item", ka[0]))
            la, lb = ka[7], kb[7]
            if [x[0] for x in la] != [x[0] for x in lb]:
                parts.add(("item", ka[0]))
                continue
            parts.update(("layer", ka[0], i) for i, (x, y) in enumerate(zip(la, lb)) if x != y)
        return frozenset(parts)


def mergeable(parts: frozenset, later: frozenset) -> bool:
    """Whether two consecutive changes (``changed_parts``), close in time, are
    one step: both of the same layers or view, not of datasets."""
    return parts == later and ("structure",) not in parts and not any(p[0] == "item" for p in parts)


def describe(before: ProjectState, after: ProjectState) -> str:
    """What changed from ``before`` to ``after``, in a few words (translated)."""
    parts = after.changed_parts(before)
    names = {it.uid: it.name for it in before.items} | {it.uid: it.name for it in after.items}
    if ("structure",) in parts:
        n0, n1 = len(before.items), len(after.items)
        if n1 > n0:
            return _("add dataset")
        if n1 < n0:
            return _("remove dataset")
        return _("change datasets")
    if parts == {("view",)}:
        if before.view.rotation != after.view.rotation and \
                {k: v for k, v in asdict(before.view).items() if k != "rotation"} == \
                {k: v for k, v in asdict(after.view).items() if k != "rotation"}:
            return _("rotation")
        return _("view settings")
    uids = {p[1] for p in parts if p[0] in ("item", "layer")}
    if len(uids) == 1:
        return _("change of {name}").format(name=names[next(iter(uids))])
    return _("changes")
