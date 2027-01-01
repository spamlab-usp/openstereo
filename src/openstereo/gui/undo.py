"""Undo/redo of project edits, by snapshots.

Every edit of the project ends with :meth:`ProjectController.notify`, so the
history does not need one command class per action: when the changes of an
event-loop pass have been made, :meth:`UndoHistory.record` compares the
project with the last snapshot and, if anything differs, pushes a step that
holds both states. Undo and redo put a state back.

A snapshot is a :class:`openstereo.history.ProjectState`.

Consecutive changes of the same layer (or of the view) less than
``MERGE_SECONDS`` apart become one step, so scrolling a spin box or dragging
a slider is undone at once.
"""
from __future__ import annotations

import time

from PySide6.QtGui import QUndoCommand, QUndoStack

from ..history import MERGE_SECONDS, UNDO_LIMIT, ProjectState, describe, mergeable

__all__ = ["ProjectState", "UndoHistory"]

_MERGE_ID = 1


class _Step(QUndoCommand):
    def __init__(self, history: "UndoHistory", before: ProjectState, after: ProjectState, text: str):
        super().__init__(text)
        self.history, self.before, self.after = history, before, after
        self.parts = after.changed_parts(before)
        self.when = time.monotonic()
        self._pushed = False

    def id(self):
        return _MERGE_ID

    def mergeWith(self, other) -> bool:
        if not isinstance(other, _Step) or other.when - self.when > MERGE_SECONDS:
            return False
        if not mergeable(self.parts, other.parts):
            return False
        self.after, self.when = other.after, other.when
        return True

    def redo(self):
        if not self._pushed:  # the edit is already in the project when the step is pushed
            self._pushed = True
            return
        self.history.restore(self.after)

    def undo(self):
        self.history.restore(self.before)


class UndoHistory:
    """The undo stack of a :class:`ProjectController`."""

    def __init__(self, controller):
        self.ctl = controller
        self.stack = QUndoStack(controller)
        self.stack.setUndoLimit(UNDO_LIMIT)
        self._last = ProjectState(controller.project)
        self._restoring = False

    def reset(self):
        """Forget the history (new or opened project)."""
        self.stack.clear()
        self._last = ProjectState(self.ctl.project)

    def record(self):
        """Push a step if the project differs from the last snapshot."""
        if self._restoring or ProjectState.key_of(self.ctl.project) == self._last.key:
            return
        new = ProjectState(self.ctl.project)
        step = _Step(self, self._last, new, describe(self._last, new))
        self._last = new
        self.stack.push(step)

    def restore(self, state: ProjectState):
        ctl = self.ctl
        cur_uid = ctl.current_item.uid if ctl.current_item is not None else None
        cur_layer = (ctl.current_item.layers.index(ctl.current_layer)
                     if ctl.current_item is not None and ctl.current_layer in ctl.current_item.layers else None)
        self._restoring = True
        try:
            state.apply(ctl.project)
        finally:
            self._restoring = False
        self._last = state
        by_uid = {it.uid: it for it in ctl.project.items}
        item = by_uid.get(cur_uid)
        ctl.current_item = item
        ctl.current_layer = (item.layers[cur_layer] if item is not None and cur_layer is not None
                             and cur_layer < len(item.layers) else None)
        ctl.selection = {u: idx for u, idx in ctl.selection.items()
                         if u in by_uid and (len(idx) == 0 or idx.max() < len(by_uid[u].data))}
        ctl.restored()
