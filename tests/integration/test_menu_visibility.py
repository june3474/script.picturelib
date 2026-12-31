"""Tests for the context menu items and their visibility (tasks T105, FR-048).

Kodi evaluates a context item's ``visible`` as an infobool, which cannot read add-on settings, so
the service copies the one menu setting to a home-window property at start and on every
``onSettingsChanged`` (research R11); the "Recursive slideshow(PictureLib)" item in ``addon.xml``
reads that property, the "Recursive slideshow" item, for where Kodi has none of its own, does not.
A small infobool evaluator in this module runs their ``visible``, and that of "PictureLib...",
against windows and items. The service runs through ``entry.run_service`` against the fakes:
``fakekodi.State.on_wait`` runs while the service waits, where a test changes settings, delivers
``onSettingsChanged``, and then shuts Kodi down.
"""

from __future__ import annotations

import dataclasses
import posixpath
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Callable, Mapping, Match, Pattern

import fakekodi
import pytest
import xbmc
import xbmcaddon
from fakekodi import SettingValue
from picturelib import entry
from picturelib.kodi import session
from picturelib.library import sources

REPO_ROOT = Path(__file__).resolve().parents[2]

Step = Callable[[fakekodi.State], None]


def _menu_property() -> str:
    """Read the menu property from the home window.

    Returns:
        The property value, "" when unset.
    """
    return session.get_home_property(session.MENU_SLIDESHOW)


def _run_service(kodi: fakekodi.State, steps: list[Step]) -> list[str]:
    """Run the service; during its waits, run one step each and note the property after it.

    Before the first step, the property is noted as the service left it on starting. After the
    last step Kodi shuts down.

    Args:
        kodi: The fake Kodi state.
        steps: What Kodi does during each wait, such as saving changed settings.

    Returns:
        The property at the first wait, then after each step.
    """
    seen: list[str] = []
    remaining = list(steps)

    def during_wait(timeout: float) -> None:
        """Note the property, run the next step, and shut down after the last.

        Args:
            timeout: The wait's timeout.
        """
        if not seen:
            seen.append(_menu_property())
        if remaining:
            remaining.pop(0)(kodi)
            seen.append(_menu_property())
        kodi.abort_requested = not remaining

    kodi.on_wait = during_wait

    entry.run_service()

    return seen


def _save_settings(**values: SettingValue) -> Step:
    """Build a step that saves settings the way Kodi does: store them, then notify the monitors.

    Args:
        **values: Setting values by ID.

    Returns:
        The step.
    """

    def step(kodi: fakekodi.State) -> None:
        """Store the settings and deliver ``onSettingsChanged``.

        Args:
            kodi: The fake Kodi state.
        """
        kodi.settings.update(values)
        kodi.notify_settings_changed()

    return step


def test_menu_property_is_the_name_addon_xml_reads() -> None:
    """The service writes the property the slideshow item's ``visible`` reads (checked below)."""
    assert session.MENU_SLIDESHOW == "PictureLib.Menu.Slideshow"


# --- service start ------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("shown", "expected"), [(True, "true"), (False, "false")], ids=["on", "off"]
)
def test_service_start_copies_the_menu_setting_to_the_home_property(
    kodi: fakekodi.State, shown: bool, expected: str
) -> None:
    """Before the service waits, the property is ``"true"`` or ``"false"`` from the setting.

    Args:
        kodi: The fake Kodi state.
        shown: The ``menu_slideshow`` setting.
        expected: The property.
    """
    kodi.settings["menu_slideshow"] = shown

    assert _run_service(kodi, []) == [expected]


def test_service_start_with_default_settings_shows_the_menu(kodi: fakekodi.State) -> None:
    """The menu setting defaults to on (``resources/settings.xml``), so the property is true.

    Args:
        kodi: The fake Kodi state.
    """
    assert _run_service(kodi, []) == ["true"]


# --- onSettingsChanged --------------------------------------------------------------------------


def test_saving_the_menu_off_updates_the_property(kodi: fakekodi.State) -> None:
    """``onSettingsChanged`` while the service waits copies the new setting.

    Args:
        kodi: The fake Kodi state.
    """
    assert _run_service(kodi, [_save_settings(menu_slideshow=False)]) == ["true", "false"]


def test_turning_the_menu_off_and_on_again_ends_on(kodi: fakekodi.State) -> None:
    """Every save is copied, not only the first one.

    Args:
        kodi: The fake Kodi state.
    """
    steps = [_save_settings(menu_slideshow=False), _save_settings(menu_slideshow=True)]

    assert _run_service(kodi, steps) == ["true", "false", "true"]


def test_saving_an_unrelated_setting_keeps_the_property(kodi: fakekodi.State) -> None:
    """Another setting's change rewrites nothing wrong: an off menu stays off.

    Args:
        kodi: The fake Kodi state.
    """
    kodi.settings["menu_slideshow"] = False

    assert _run_service(kodi, [_save_settings(autoupdate=True)]) == ["false", "false"]


# --- a setting that cannot be read --------------------------------------------------------------


def test_unreadable_setting_at_start_leaves_the_property_and_the_service_waits(
    kodi: fakekodi.State,
) -> None:
    """A setting Kodi cannot read (``TypeError``) leaves the property as it was; the service waits.

    Args:
        kodi: The fake Kodi state.
    """
    session.set_home_property(session.MENU_SLIDESHOW, "false")
    kodi.settings["menu_slideshow"] = "broken"

    assert _run_service(kodi, []) == ["false"]


def test_unreadable_setting_is_logged_as_a_warning_naming_the_property(
    kodi: fakekodi.State,
) -> None:
    """The skipped property is named in ``kodi.log``, so a hidden menu can be explained.

    Args:
        kodi: The fake Kodi state.
    """
    kodi.settings["menu_slideshow"] = "broken"

    _run_service(kodi, [])

    (warning,) = [m for m, level in kodi.log if level == xbmc.LOGWARNING]
    assert session.MENU_SLIDESHOW in warning


def test_unreadable_setting_on_save_keeps_the_service_waiting(kodi: fakekodi.State) -> None:
    """A failing read in ``onSettingsChanged`` keeps the last value; the next save still works.

    Args:
        kodi: The fake Kodi state.
    """
    steps = [_save_settings(menu_slideshow="broken"), _save_settings(menu_slideshow=False)]

    assert _run_service(kodi, steps) == ["true", "true", "false"]


# --- a Kodi infobool evaluator for the visible condition -----------------------------------------


@dataclass(frozen=True)
class _Focus:
    """What Kodi evaluates a context item's ``visible`` against: the window and the focused item.

    Attributes:
        home: The home window's properties.
        window: The active window's name.
        folder: ``ListItem.IsFolder``.
        parent: ``ListItem.IsParentFolder`` (the ``..`` item).
        properties: The focused item's properties.
        container: ``Container.FolderPath``, the folder the window lists.
        path: ``ListItem.FolderPath``, the focused item's own path; Kodi takes
            ``ListItem.FileExtension`` from it too.
    """

    home: Mapping[str, str]
    window: str
    folder: bool
    parent: bool
    properties: Mapping[str, str]
    container: str = ""
    path: str = ""


_OPERATORS = "[]|+!"
_HOME_EQUAL = re.compile(r"String\.IsEqual\(Window\(Home\)\.Property\(([^(),]+)\),([^(),]*)\)")
_WINDOW_ACTIVE = re.compile(r"Window\.IsActive\(([^(),]+)\)")
_ITEM_EMPTY = re.compile(r"String\.IsEmpty\(ListItem\.Property\(([^(),]+)\)\)")
_ITEM_EQUAL = re.compile(r"String\.IsEqual\(ListItem\.Property\(([^(),]+)\),([^(),]*)\)")
_PATH_EMPTY = re.compile(r"String\.IsEmpty\((Container|ListItem)\.FolderPath\)")
_PATH_EQUAL = re.compile(r"String\.IsEqual\((Container|ListItem)\.FolderPath,([^(),]*)\)")
_PATH_STARTS = re.compile(r"String\.StartsWith\((Container|ListItem)\.FolderPath,([^(),]*)\)")
_EXTENSION_EQUAL = re.compile(r"String\.IsEqual\(ListItem\.FileExtension,([^(),]*)\)")


def _tokens(condition: str) -> list[str]:
    """Split a condition into operators and infobools; text inside parentheses is never split.

    Args:
        condition: The ``visible`` text.

    Returns:
        The tokens: ``[``, ``]``, ``|``, ``+``, ``!`` and the stripped infobool texts.

    Raises:
        ValueError: The parentheses do not balance.
    """
    tokens: list[str] = []
    leaf = ""
    depth = 0
    for char in condition:
        if depth == 0 and char in _OPERATORS:
            tokens += [leaf.strip(), char] if leaf.strip() else [char]
            leaf = ""
            continue
        depth += {"(": 1, ")": -1}.get(char, 0)
        if depth < 0:
            raise ValueError(f"unbalanced parentheses in {condition!r}")
        leaf += char
    if depth:
        raise ValueError(f"unbalanced parentheses in {condition!r}")
    return tokens + ([leaf.strip()] if leaf.strip() else [])


def _lookup(properties: Mapping[str, str], key: str) -> str:
    """Read a property the way Kodi does: the key ignores case, a missing one is ``""``.

    Args:
        properties: The properties.
        key: The key.

    Returns:
        The value.
    """
    return {k.lower(): v for k, v in properties.items()}.get(key.lower(), "")


def _leaf(text: str, focus: _Focus) -> bool:
    """Evaluate one infobool.

    Args:
        text: The infobool text.
        focus: The window and the focused item.

    Returns:
        Its value.

    Raises:
        ValueError: The evaluator does not know the infobool.
    """
    paths = {"Container": focus.container.lower(), "ListItem": focus.path.lower()}
    extension = posixpath.splitext(focus.path)[1].lstrip(".").lower()
    flags = {"ListItem.IsFolder": focus.folder, "ListItem.IsParentFolder": focus.parent}
    if text in flags:
        return flags[text]
    rules: list[tuple[Pattern[str], Callable[[Match[str]], bool]]] = [
        (_HOME_EQUAL, lambda m: _lookup(focus.home, m[1]).lower() == m[2].lower()),
        (_WINDOW_ACTIVE, lambda m: focus.window.lower() == m[1].lower()),
        (_ITEM_EMPTY, lambda m: _lookup(focus.properties, m[1]) == ""),
        (_ITEM_EQUAL, lambda m: _lookup(focus.properties, m[1]).lower() == m[2].lower()),
        (_PATH_EMPTY, lambda m: paths[m[1]] == ""),
        (_PATH_EQUAL, lambda m: paths[m[1]] == m[2].lower()),
        (_PATH_STARTS, lambda m: paths[m[1]].startswith(m[2].lower())),
        (_EXTENSION_EQUAL, lambda m: extension == m[1].lower()),
    ]
    for pattern, rule in rules:
        match = pattern.fullmatch(text)
        if match:
            return rule(match)
    raise ValueError(f"unknown infobool {text!r}")


class _Reader:
    """A recursive-descent reader that evaluates a condition while it reads it.

    Grammar (Kodi's): ``expr := term ('|' term)*``, ``term := factor ('+' factor)*``,
    ``factor := '!' factor | '[' expr ']' | infobool``. Every operand is read and evaluated, so an
    unknown infobool raises even where ``|`` or ``+`` would not need its value.
    """

    def __init__(self, condition: str, focus: _Focus) -> None:
        """Split the condition into tokens.

        Args:
            condition: The ``visible`` text.
            focus: The window and the focused item.
        """
        self._tokens = _tokens(condition)
        self._focus = focus
        self._position = 0

    def value(self) -> bool:
        """Evaluate the whole condition.

        Returns:
            Its value.

        Raises:
            ValueError: A token is left over.
        """
        result = self._expr()
        if self._peek():
            raise ValueError(f"unexpected {self._peek()!r}")
        return result

    def _peek(self) -> str:
        """Give the next token without reading it.

        Returns:
            The token, ``""`` at the end.
        """
        return self._tokens[self._position] if self._position < len(self._tokens) else ""

    def _take(self) -> str:
        """Read the next token.

        Returns:
            The token.

        Raises:
            ValueError: The condition ended.
        """
        token = self._peek()
        if not token:
            raise ValueError("the condition ended early")
        self._position += 1
        return token

    def _expr(self) -> bool:
        """Read terms joined by ``|``.

        Returns:
            Whether any term holds.
        """
        result = self._term()
        while self._peek() == "|":
            self._take()
            right = self._term()
            result = result or right
        return result

    def _term(self) -> bool:
        """Read factors joined by ``+``.

        Returns:
            Whether every factor holds.
        """
        result = self._factor()
        while self._peek() == "+":
            self._take()
            right = self._factor()
            result = result and right
        return result

    def _factor(self) -> bool:
        """Read ``!`` factor, a bracketed expression, or one infobool.

        Returns:
            Its value.

        Raises:
            ValueError: A bracket is not closed, or an operator stands where an operand belongs.
        """
        token = self._take()
        if token == "!":
            return not self._factor()
        if token == "[":
            result = self._expr()
            if self._take() != "]":
                raise ValueError("a bracket is not closed")
            return result
        if token in {"]", "|", "+"}:
            raise ValueError(f"unexpected {token!r}")
        return _leaf(token, self._focus)


def _visible_for(condition: str, focus: _Focus) -> bool:
    """Evaluate a Kodi ``visible`` condition the way Kodi's infobool parser does.

    Args:
        condition: The ``visible`` text.
        focus: The window and the focused item.

    Returns:
        Whether the item is shown.
    """
    return _Reader(condition, focus).value()


def _focus(
    window: str = "pictures",
    folder: bool = False,
    parent: bool = False,
    home: Mapping[str, str] = MappingProxyType({}),
    properties: Mapping[str, str] = MappingProxyType({}),
    container: str = "",
    path: str = "",
) -> _Focus:
    """Build a focus; every part the caller leaves out is off or empty.

    Args:
        window: The active window's name.
        folder: ``ListItem.IsFolder``.
        parent: ``ListItem.IsParentFolder``.
        home: The home window's properties.
        properties: The focused item's properties.
        container: ``Container.FolderPath``.
        path: ``ListItem.FolderPath``.

    Returns:
        The focus.
    """
    return _Focus(home, window, folder, parent, properties, container, path)


FOLDER = "ListItem.IsFolder"
PARENT = "ListItem.IsParentFolder"
PICTURES = "Window.IsActive(pictures)"


@pytest.mark.parametrize(
    ("condition", "focus", "expected"),
    [
        (f"{FOLDER} | {PARENT}", _focus(parent=True), True),
        (f"{FOLDER} + {PARENT}", _focus(folder=True), False),
        (f"{FOLDER} | {PARENT} + {PICTURES}", _focus(folder=True, window="videos"), True),
        (f"[{FOLDER} | {PARENT}] + {PICTURES}", _focus(folder=True, window="videos"), False),
        (f"!{FOLDER} + {PARENT}", _focus(), False),
        (f"!{FOLDER}", _focus(folder=True), False),
        (f"!!{FOLDER}", _focus(folder=True), True),
        ("Window.IsActive(Pictures)", _focus(), True),
        ("Window.IsActive(videos)", _focus(), False),
    ],
    ids=[
        "or",
        "and",
        "and-binds-tighter-than-or",
        "brackets-group",
        "not-binds-tightest",
        "not",
        "not-not",
        "window-ignores-case",
        "other-window",
    ],
)
def test_evaluator_operators_and_window(condition: str, focus: _Focus, expected: bool) -> None:
    """``+`` is and, ``|`` is or, ``+`` binds tighter than ``|``, ``!`` tighter than both.

    Args:
        condition: A condition.
        focus: What it is evaluated against.
        expected: The hand-checked result.
    """
    assert _visible_for(condition, focus) is expected


@pytest.mark.parametrize(
    ("condition", "focus", "expected"),
    [
        (
            "String.IsEqual(Window(Home).Property(PictureLib.Menu.Slideshow),TRUE)",
            _focus(home={"picturelib.menu.slideshow": "true"}),
            True,
        ),
        (
            "String.IsEqual(Window(Home).Property(PictureLib.Menu.Slideshow),true)",
            _focus(home={"PictureLib.Menu.Other": "true"}),
            False,
        ),
        (
            "String.IsEqual(ListItem.Property(PictureLib.Kind),album)",
            _focus(properties={"picturelib.kind": "ALBUM"}),
            True,
        ),
        (
            "String.IsEqual(ListItem.Property(picturelib.kind),album)",
            _focus(properties={"picturelib.kind": "albums"}),
            False,
        ),
        ("String.IsEmpty(ListItem.Property(picturelib.kind))", _focus(), True),
        (
            "String.IsEmpty(ListItem.Property(PictureLib.Kind))",
            _focus(properties={"picturelib.kind": "year"}),
            False,
        ),
    ],
    ids=[
        "home-property-ignores-case",
        "home-property-missing",
        "item-property-ignores-case",
        "item-property-differs",
        "item-property-empty",
        "item-property-set",
    ],
)
def test_evaluator_properties(condition: str, focus: _Focus, expected: bool) -> None:
    """Property keys and ``String.IsEqual`` values compare without case; a missing one is ``""``.

    Args:
        condition: A condition.
        focus: What it is evaluated against.
        expected: The hand-checked result.
    """
    assert _visible_for(condition, focus) is expected


@pytest.mark.parametrize(
    ("condition", "expected"),
    [
        ("String.IsEmpty(Container.FolderPath)", False),
        ("String.IsEmpty(ListItem.FolderPath)", False),
        ("String.IsEqual(Container.FolderPath,SOURCES://pictures/)", True),
        ("String.IsEqual(Container.FolderPath,sources://)", False),
        ("String.StartsWith(ListItem.FolderPath,addons://)", True),
        ("String.StartsWith(ListItem.FolderPath,sources://)", False),
    ],
)
def test_evaluator_folder_paths(condition: str, expected: bool) -> None:
    """The window's folder and the item's path are told apart; both compare without case.

    Args:
        condition: A condition.
        expected: The hand-checked result, in the root list on the "Picture add-ons" row.
    """
    focus = _focus(container="sources://pictures/", path="Addons://sources/image/")

    assert _visible_for(condition, focus) is expected


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("/pics/a.jpg", True),
        ("/pics/사진.JPG", True),
        ("smb://nas/pics/a.b.jpg", True),
        ("/pics/a.jpeg", False),
        ("/pics/jpg", False),
        ("/pics/a.jpg/", False),
        ("", False),
    ],
)
def test_evaluator_file_extension(path: str, expected: bool) -> None:
    """The extension is the item path's last one, without the dot and compared without case.

    Args:
        path: ``ListItem.FolderPath``.
        expected: Whether its extension is ``jpg``, checked by hand.
    """
    condition = "String.IsEqual(ListItem.FileExtension,jpg)"

    assert _visible_for(condition, _focus(path=path)) is expected


@pytest.mark.parametrize(
    "condition",
    [
        "ListItem.IsPlaying",
        f"{FOLDER} | ListItem.IsPlaying",
        f"[{FOLDER}",
        f"{FOLDER}]",
        f"{FOLDER} +",
        f"{FOLDER} {PARENT}",
        "String.IsEmpty(ListItem.Property(x)",
        "",
    ],
    ids=[
        "unknown-leaf",
        "unknown-leaf-after-a-true-or",
        "unclosed-bracket",
        "stray-bracket",
        "missing-operand",
        "missing-operator",
        "unclosed-parenthesis",
        "empty",
    ],
)
def test_evaluator_rejects_what_it_cannot_read(condition: str) -> None:
    """An unknown infobool or a broken condition raises instead of evaluating to a guess.

    Args:
        condition: A condition the evaluator must not evaluate.
    """
    with pytest.raises(ValueError):
        _visible_for(condition, _focus(folder=True))


# --- addon.xml ----------------------------------------------------------------------------------


def _addon_xml() -> ET.Element:
    """Parse ``addon.xml``.

    Returns:
        The root element.
    """
    return ET.parse(REPO_ROOT / "addon.xml").getroot()


def _context_items() -> list[ET.Element]:
    """Find the items of the ``kodi.core.main`` context menu in ``addon.xml``.

    Returns:
        The ``<item>`` elements, in document order.
    """
    return [
        item
        for extension in _addon_xml().findall("extension")
        if extension.get("point") == "kodi.context.item"
        for menu in extension.findall("menu")
        if menu.get("id") == "kodi.core.main"
        for item in menu.findall("item")
    ]


def _slideshow_items() -> list[ET.Element]:
    """Find the recursive slideshow items.

    Returns:
        The items that run ``context_slideshow.py``.
    """
    return [i for i in _context_items() if i.get("library") == "context_slideshow.py"]


# The labels of the slideshow items: "Recursive slideshow(PictureLib)", and "Recursive slideshow"
# for the items to which Kodi adds none of its own.
PICTURELIB_LABEL = "30420"
PLAIN_LABEL = "30423"


def _slideshow_visible(label: str = PICTURELIB_LABEL) -> str:
    """Give the ``visible`` text of a slideshow item.

    Args:
        label: The item's label ID.

    Returns:
        The text.
    """
    found = [i for i in _slideshow_items() if i.findtext("label") == label]
    assert len(found) == 1, f"expected one slideshow item #{label}, found {len(found)}"
    return found[0].findtext("visible") or ""


def test_no_two_context_items_share_kodis_identity() -> None:
    """Kodi drops an item equal to one it already loaded, so every item needs its own identity.

    Kodi 21.3 ``CContextMenuManager::ReloadAddonItems`` skips an item for which
    ``std::find(addonItems..., item)`` finds an equal one, and ``CContextMenuItem::operator==``
    compares only the parent menu, the library, the add-on and the ``args`` attribute: not the
    label or ``visible``. A second item with the same menu, library and args never shows (the
    Tier 2 album item did not). The two slideshow items run one script, so only their ``args``
    tell them apart.
    """
    identities = [
        (menu.get("id", ""), item.get("library", ""), item.get("args", ""))
        for menu in _addon_xml().iter("menu")
        for item in menu.findall("item")
    ]

    assert sorted({i for i in identities if identities.count(i) > 1}) == []


def test_context_items_are_the_two_slideshows_then_the_library_item() -> None:
    """Kodi shows add-on items in ``addon.xml`` order: slideshows first (2026-11-26).

    "Recursive slideshow" stands where Kodi's own item would: before the "(PictureLib)" one.

    Kodi 21.3 ``CContextMenuManager::GetAddonItems`` keeps an add-on's items in the order they
    were loaded, the order of the ``<item>`` elements; it sorts only the "Manage" submenu.
    """
    found = [(i.get("library", ""), i.findtext("label")) for i in _context_items()]

    assert found == [
        ("context_slideshow.py", PLAIN_LABEL),
        ("context_slideshow.py", PICTURELIB_LABEL),
        ("context_library.py", "30107"),
    ]
    for _, label in found:
        assert xbmcaddon.Addon().getLocalizedString(int(label or 0))  # raises for a missing ID


def test_slideshow_item_mentions_no_retired_property() -> None:
    """A half-done merge would leave a ``visible`` reading a property nothing writes any more."""
    text = _slideshow_visible()

    assert [n for n in ("FolderSlideshow", "AlbumSlideshow") if n in text] == []


def _focused(
    menu: str = "true",
    window: str = "pictures",
    folder: bool = True,
    parent: bool = False,
    kind: str = "",
    container: str = "/pics/",
    path: str = "/pics/trip/",
) -> _Focus:
    """Build a focus; left out, it is a folder below a Picture Source in Pictures, menu on.

    Args:
        menu: The home property the service writes (``""``: not set yet).
        window: The active window's name.
        folder: ``ListItem.IsFolder``.
        parent: ``ListItem.IsParentFolder``.
        kind: The item's ``picturelib.kind`` (``""``: not set, not a PictureLib item).
        container: ``Container.FolderPath``.
        path: ``ListItem.FolderPath``.

    Returns:
        The focus.
    """
    home = {session.MENU_SLIDESHOW: menu} if menu else {}
    properties = {"picturelib.kind": kind} if kind else {}
    return _focus(window, folder, parent, home, properties, container, path)


@pytest.mark.parametrize(
    ("focus", "expected"),
    [
        (_focused(), True),
        (_focused(menu="false"), False),
        (_focused(menu=""), False),
        (_focused(parent=True), False),
        (_focused(folder=False), False),
        (_focused(window="videos"), False),
        (_focused(window="home"), False),
        (_focused(kind="album"), True),
        (_focused(kind="Album"), True),
        (_focused(kind="album", menu="false"), False),
        (_focused(kind="album", window="home", menu="false"), False),
    ],
    ids=[
        "source-folder",
        "source-folder-menu-off",
        "source-folder-menu-unset",
        "parent-folder",
        "picture-file",
        "source-folder-in-videos",
        "source-folder-in-home",
        "album",
        "album-kind-in-other-case",
        "album-menu-off",
        "album-in-home-widget-menu-off",
    ],
)
def test_slideshow_item_shows_for_source_folders_and_albums(focus: _Focus, expected: bool) -> None:
    """Menu on, the item shows on a Source folder in the Pictures window only, and on an album.

    Args:
        focus: The window and the focused item.
        expected: Whether the item is shown.
    """
    assert _visible_for(_slideshow_visible(), focus) is expected


# Every ``picturelib.kind`` the add-on's lists give a folder item (external-lookup §4).
KINDS = ("node", "album", "folder", "lastfolder", "year", "city")


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize(
    ("window", "menu", "expected"),
    [
        ("pictures", "true", True),
        ("home", "true", True),
        ("videos", "true", False),
        ("pictures", "false", False),
    ],
    ids=["pictures", "home-widget", "videos", "menu-off"],
)
def test_slideshow_item_shows_for_every_picturelib_folder_outside_videos(
    kind: str, window: str, menu: str, expected: bool
) -> None:
    """Menu on, every folder item of PictureLib's own lists shows it, except in Videos.

    Kodi evaluates a skin widget's menu against the active window, Home or a skin's own window,
    so the item must not depend on the Pictures window; Videos is left out by user decision
    (2026-12-31).

    Args:
        kind: The item's ``picturelib.kind``.
        window: The active window's name.
        menu: The home property the service writes.
        expected: Whether the item is shown.
    """
    focus = _focused(kind=kind, window=window, menu=menu)

    assert _visible_for(_slideshow_visible(), focus) is expected


# --- the "Recursive slideshow" item, where Kodi adds none of its own ------------------------------


ROOT_LISTS = ("", "sources://pictures/")
ANY_MENU = pytest.mark.parametrize("menu", ["true", "false", ""], ids=["on", "off", "unset"])


@ANY_MENU
@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize(
    ("window", "expected"),
    [("home", True), ("1101", True), ("pictures", False), ("videos", False)],
    ids=["home-widget", "skin-window-widget", "pictures", "videos"],
)
def test_plain_item_shows_for_picturelib_folders_in_widgets(
    kind: str, window: str, expected: bool, menu: str
) -> None:
    """A PictureLib folder gets it where Kodi adds none: outside Pictures, whatever the option.

    In Pictures Kodi adds its own item to every folder; Videos shows no PictureLib slideshow.

    Args:
        kind: The item's ``picturelib.kind``.
        window: The active window's name.
        expected: Whether the item is shown.
        menu: The home property the service writes.
    """
    focus = _focused(menu=menu, window=window, kind=kind)

    assert _visible_for(_slideshow_visible(PLAIN_LABEL), focus) is expected


@ANY_MENU
@pytest.mark.parametrize("container", ROOT_LISTS, ids=["empty", "sources"])
@pytest.mark.parametrize(
    "path", ["/pics/", "smb://nas/pics/", "multipath://%2fa%2f/%2fb%2f/", "/사진/"]
)
def test_plain_item_shows_for_a_top_level_picture_source(
    path: str, container: str, menu: str
) -> None:
    """The list of picture sources is the one place in Pictures where Kodi adds no slideshow.

    Args:
        path: The Source's path.
        container: ``Container.FolderPath`` of that list, in both spellings.
        menu: The home property the service writes.
    """
    focus = _focused(menu=menu, container=container, path=path)

    assert _visible_for(_slideshow_visible(PLAIN_LABEL), focus) is True


@ANY_MENU
@pytest.mark.parametrize(
    "focus",
    [
        _focused(),
        _focused(container="", path="addons://sources/image/"),
        _focused(container="", path="plugin://plugin.image.x/"),
        _focused(container="", path="upnp://uuid-1/0/"),
        _focused(container="", path="add"),
        _focused(container="", path="", parent=True),
        _focused(container="", path="/pics/a.jpg", folder=False),
        _focused(container="", path="/pics/", window="home"),
        _focused(container="", path="/pics/", window="videos"),
        _focused(container="", path="/pics/", window="music"),
        _focused(container="addons://sources/image/", path="plugin://script.picturelib/"),
    ],
    ids=[
        "source-subfolder",
        "picture-add-ons-row",
        "plug-in-row",
        "upnp-row",
        "add-source-row",
        "parent-folder",
        "picture-file",
        "source-in-home",
        "source-in-videos",
        "source-in-music",
        "add-on-list",
    ],
)
def test_plain_item_is_hidden_everywhere_else(focus: _Focus, menu: str) -> None:
    """Below a Source Kodi has its own item; a row that is no Source could only fail.

    Args:
        focus: The window and the focused item, menu on.
        menu: The home property the service writes.
    """
    home = {session.MENU_SLIDESHOW: menu}
    condition = _slideshow_visible(PLAIN_LABEL)

    assert _visible_for(condition, dataclasses.replace(focus, home=home)) is False


@pytest.mark.parametrize(
    ("focus", "with_option", "without_option"),
    [
        (_focused(container="", path="/pics/"), [PLAIN_LABEL, PICTURELIB_LABEL], [PLAIN_LABEL]),
        (_focused(window="home", kind="album"), [PLAIN_LABEL, PICTURELIB_LABEL], [PLAIN_LABEL]),
        (_focused(window="home", kind="year"), [PLAIN_LABEL, PICTURELIB_LABEL], [PLAIN_LABEL]),
        (_focused(window="home", kind="city"), [PLAIN_LABEL, PICTURELIB_LABEL], [PLAIN_LABEL]),
        (_focused(), [PICTURELIB_LABEL], []),
        (_focused(kind="album"), [PICTURELIB_LABEL], []),
        (_focused(window="home"), [], []),
        (_focused(window="videos", kind="album"), [], []),
    ],
    ids=[
        "top-level-source",
        "album-in-home-widget",
        "year-in-home-widget",
        "city-in-home-widget",
        "source-subfolder",
        "album-in-pictures",
        "source-folder-in-home",
        "album-in-videos",
    ],
)
def test_option_controls_only_the_picturelib_item(
    focus: _Focus, with_option: list[str], without_option: list[str]
) -> None:
    """The user's rule (2026-12-31): with the option both items show, without it the plain one.

    Where Kodi has its own "Recursive slideshow" the plain item never shows, so no menu has two
    items of that name.

    Args:
        focus: The window and the focused item, menu on.
        with_option: The labels of the slideshow items shown with the option on.
        without_option: Those shown with it off.
    """
    off = dataclasses.replace(focus, home={session.MENU_SLIDESHOW: "false"})
    shown = [
        [
            item.findtext("label")
            for item in _slideshow_items()
            if _visible_for(item.findtext("visible") or "", seen)
        ]
        for seen in (focus, off)
    ]

    assert shown == [with_option, without_option]


# --- items that can never be in a picture source --------------------------------------------------


LIBRARY_LABEL = "30107"


def _shown(focus: _Focus) -> list[str]:
    """Give the add-on's items in the context menu of a focused item.

    Args:
        focus: The window and the focused item.

    Returns:
        The labels, in menu order.
    """
    return [
        item.findtext("label") or ""
        for item in _context_items()
        if _visible_for(item.findtext("visible") or "", focus)
    ]


@pytest.mark.parametrize("container", ["", "sources://pictures/", "/pics/"])
@pytest.mark.parametrize(
    "path",
    [
        "add",
        "addons://sources/image/",
        "plugin://plugin.image.x/",
        "upnp://uuid-1/0/",
        "zip://%2fpics%2fa.zip/",
        "rar://%2fpics%2fa.rar/",
        "archive://%2fpics%2fa.7z/",
        "ZIP://%2fpics%2f%ec%82%ac%ec%a7%84.zip/",
    ],
)
def test_folder_that_is_never_in_a_source_gets_no_slideshow_and_no_library_item(
    path: str, container: str
) -> None:
    """There the two items could only say "Not in a picture source" (Tier 2, 2026-12-31).

    ``add`` is the path of Kodi's "Add pictures..." row (``GUIMediaWindow.cpp``). The plain item
    is not checked here: in the root list Kodi never shows an archive.

    Args:
        path: The item's path.
        container: ``Container.FolderPath``; it must not matter.
    """
    shown = _shown(_focused(container=container, path=path))

    assert [label for label in shown if label != PLAIN_LABEL] == []


@pytest.mark.parametrize(
    "path",
    [
        "plugin://plugin.image.x/a.jpg",
        "addons://x/a.jpg",
        "upnp://uuid-1/a.jpg",
        "zip://%2fpics%2fa.zip/a.jpg",
        "rar://%2fpics%2fa.rar/a.jpg",
        "archive://%2fpics%2fa.7z/a.jpg",
    ],
)
def test_picture_that_is_never_in_a_source_gets_no_item(path: str) -> None:
    """A picture an image add-on, a UPnP server or an archive lists cannot be registered.

    Args:
        path: The picture's path.
    """
    assert _shown(_focused(folder=False, path=path)) == []


@pytest.mark.parametrize("scheme", sources._VIRTUAL_SCHEMES)
@pytest.mark.parametrize("container", ROOT_LISTS + ("/pics/",))
def test_no_item_shows_on_a_scheme_that_never_gives_a_source_root(
    scheme: str, container: str
) -> None:
    """The menu follows the add-on's own rule: a scheme added there must be hidden here too.

    Args:
        scheme: A scheme ``library.sources`` never takes as a Source root.
        container: ``Container.FolderPath``.
    """
    assert _shown(_focused(container=container, path=f"{scheme}://x/")) == []


@pytest.mark.parametrize(
    "path",
    [
        "/pics/trip/",
        "/사진/여행/",
        "/pics/add",
        "/pics/zip/",
        "/pics/plugin:/",
        "C:\\pics\\",
        "smb://nas/pics/",
        "nfs://nas/pics/",
        "special://profile/pics/",
        "multipath://%2fa%2f/%2fb%2f/",
    ],
)
def test_folder_that_can_be_in_a_source_keeps_both_items(path: str) -> None:
    """Only the whole path ``add`` and the schemes at its start are left out.

    Args:
        path: The folder's path.
    """
    assert _shown(_focused(path=path)) == [PICTURELIB_LABEL, LIBRARY_LABEL]


@pytest.mark.parametrize("container", ROOT_LISTS)
def test_source_in_the_root_list_keeps_all_three_items(container: str) -> None:
    """The exclusions of the root list's other rows leave the Sources themselves alone.

    Args:
        container: ``Container.FolderPath`` of the list of picture sources.
    """
    focus = _focused(container=container, path="multipath://%2fa%2f/%2fb%2f/")

    assert _shown(focus) == [PLAIN_LABEL, PICTURELIB_LABEL, LIBRARY_LABEL]


@pytest.mark.parametrize("container", ["/pics/", "plugin://script.picturelib/v1/dates?year=2024"])
@pytest.mark.parametrize("path", ["/pics/a.jpg", "/사진/가.JPG", "smb://nas/a.mp4"])
def test_picture_file_keeps_the_library_item_in_picturelib_lists_too(
    path: str, container: str
) -> None:
    """PictureLib's lists hold real file paths, so the list's own plugin:// path must not count.

    Args:
        path: The picture's path.
        container: ``Container.FolderPath``.
    """
    focus = _focused(folder=False, container=container, path=path)

    assert _shown(focus) == [LIBRARY_LABEL]


@pytest.mark.parametrize("kind", KINDS)
def test_picturelib_folder_with_its_plugin_path_keeps_only_the_slideshow(kind: str) -> None:
    """Its slideshow needs no Source path; the library item could only show the notice.

    Args:
        kind: The item's ``picturelib.kind``.
    """
    focus = _focused(
        kind=kind,
        container="plugin://script.picturelib/v1/",
        path="plugin://script.picturelib/v1/x?id=1",
    )

    assert _shown(focus) == [PICTURELIB_LABEL]
