"""Kodi entry point of the recursive slideshow context menu items (``kodi.context.item``).

Only puts ``resources/lib`` on ``sys.path`` and hands over to ``picturelib.entry``, where all the
logic lives (tasks T006). Both items, "Recursive slideshow" and "Recursive slideshow(PictureLib)",
run it and do the same: the ``args`` that tells them apart in ``addon.xml`` is not read.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "resources", "lib"))

from picturelib.entry import run_context_slideshow  # noqa: E402  (needs the sys.path entry above)

run_context_slideshow()
