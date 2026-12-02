"""conftest: the chapter's code (llm.07 sections 2.1), copied VERBATIM, one chapter file per string below.
vclock.py are loaded as modules with those names, so `import backend` and `from vclock import VirtualClock` work exactly as in the chapter.
It is the test bench: your solution.py never imports this file; the tests pass what you need as arguments.
Nothing here calls a real provider or reads the real clock: every model call and every wait advances a VirtualClock."""
import sys
import types

_CHAPTER_FILES = [
    ('vclock', r'''"""vclock: virtual time. Everything that 'takes time' (a model call, a retry wait) advances this clock instead of really waiting,
so a test can serve a day of traffic in milliseconds and every latency is exactly reproducible."""
from __future__ import annotations

import threading


class VirtualClock:
    def __init__(self, start: float = 0.0):
        self._now, self._lock = start, threading.Lock()

    def time(self) -> float:
        with self._lock:
            return self._now

    def sleep(self, seconds: float) -> None:
        with self._lock:
            self._now += max(0.0, seconds)
'''),
]

for _name, _source in _CHAPTER_FILES:
    _module = types.ModuleType(_name)
    _module.__file__ = f"<chapter {_name}.py>"
    sys.modules[_name] = _module                       # registered first: dataclasses and cross-imports look the module up by name
    exec(compile(_source, f"<chapter {_name}.py>", "exec"), _module.__dict__)

from vclock import VirtualClock                                                       # noqa: E402,F401
