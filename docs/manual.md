# PictureLib User Manual

[한국어](manual-ko.md)

PictureLib is a Kodi add-on that builds a library of the pictures and video clips in your picture sources. It lets you group the pictures you want into albums, which you can browse yourself or use in Kodi, skins, and other add-ons.

This manual describes PictureLib 0.4.2. The screenshots were taken with Kodi 21.3 and the Estuary skin.

## Contents

- [Overview](#overview)
- [1. Install](#install)
  - [1-1. Git clone](#git-clone)
  - [1-2. Install from ZIP](#install-zip)
- [2. Library](#library)
  - [2-1. Creating the library for the first time](#first-run)
  - [2-2. Managing the library](#managing)
    - [2-2-1. Add](#add)
    - [2-2-2. Remove](#remove)
    - [2-2-3. Update (Add + Remove)](#update)
    - [2-2-4. Backup and restore](#backup)
    - [2-2-5. Export, import, and other settings](#export-import)
- [3. Album](#album)
  - [3-1. What is an album?](#what-is-an-album)
  - [3-2. What is an album for?](#why-album)
  - [3-3. Kinds of albums](#album-kinds)
  - [3-4. Album manager](#album-manager)
    - [3-4-1. Create](#album-create)
    - [3-4-2. Edit](#album-edit)
    - [3-4-3. Delete](#album-delete)
  - [3-5. Recursive slideshow](#slideshow)
- [4. How to use](#how-to-use)
  - [4-1. Lookup paths](#lookup-paths)
  - [4-2. Script actions](#script-actions)
- [Network sources and known limitations](#limitations)
- [License](#license)

<a id="overview"></a>

## Overview

Kodi's support for pictures lags well behind its support for movies and music. Movies and music go into a library (a database) that you can browse in many ways, but pictures can only be browsed as they are stored, folder by folder. So you cannot pull up "the pictures from 2024" or "the pictures taken in Seoul", or gather favorites scattered across folders without copying them. PictureLib builds a library for your pictures, so that you can list and view them by a variety of criteria, just as you do with movies and music. You can also use PictureLib's albums to build a great-looking home menu in your skin.

**PictureLib never changes your original files or folders in any way.**

```text
Kodi picture sources    (your files; PictureLib only reads them)
        │
        │  scan
        ▼
Library                 (PictureLib's own database)
        │
        │  pick items, or set conditions
        ▼
Albums                  (system, standard, and smart albums)
        │
        │  lookup paths: plugin://script.picturelib/...
        ▼
Kodi's Pictures window, skin widgets, other add-ons, slideshows
```

| Term | Meaning |
|---|---|
| Picture source | A folder you added to Kodi under **Pictures** |
| Library | PictureLib's database, with one record for each picture or video clip it has found |
| Album | A named list of pictures you have picked from the library |
| Lookup path | An address starting with `plugin://script.picturelib` that returns a list from the library |

If you are new to PictureLib, you will typically go through these steps:

1. [Install](#install) PictureLib.
2. Let it [scan your picture sources](#first-run).
3. [Create the albums](#album-create) you want.
4. Browse your albums in Kodi, play them as a [slideshow](#slideshow), or use them on your [skin's home screen](#lookup-paths).

<a id="install"></a>

## 1. Install

### Requirements

| Item | Requirement |
|---|---|
| Kodi | 20 (Nexus) or later |
| Python | 3.8 or later (the one Kodi uses) |
| SQLite | 3.31 or later |
| Tested on | Linux (Gentoo), Kodi 21.3, Estuary skin |

PictureLib is written to work on other operating systems, devices, and skins too, but its behavior and performance there are not guaranteed.

| Supported media | Extensions |
|---|---|
| Pictures | `.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp` |
| Video clips | `.mov`, `.mp4`, `.mkv` |

<a id="git-clone"></a>

### 1-1. Git clone

This is the recommended way.

1. Clone the repository into the `addons` directory of the [Kodi data folder](https://kodi.wiki/view/Kodi_data_folder):

   ```bash
   cd ~/.kodi/addons
   git clone https://github.com/june3474/script.picturelib.git
   ```

   `~/.kodi` is the data folder of a typical Linux installation. On other platforms, use the corresponding folder.

2. Restart Kodi. It may ask whether to enable the new add-on. If you choose **Yes**, the add-on's settings window opens, and closing that window with Back leaves the add-on disabled. To enable a disabled add-on, open **Add-ons → My add-ons → Picture add-ons → PictureLib** and choose **Enable**.

To update later, run `git pull` in the `script.picturelib` folder and restart Kodi.

<a id="install-zip"></a>

### 1-2. Install from ZIP

1. On the GitHub repository, open **Releases** and download the **Source code (zip)** file of the version you want.
2. In Kodi, turn on **Settings → System → Add-ons → Unknown sources**.
3. Open **Settings → Add-ons → Install from zip file** and select the ZIP file. The add-on is ready as soon as it is installed.

### Opening PictureLib

PictureLib is listed under **Add-ons → Picture add-ons**. Selecting it opens its settings, which is the starting point for most tasks in this manual.

![PictureLib in the list of picture add-ons](images/en/addons-pictures.jpg)

<a id="library"></a>

## 2. Library

The library is PictureLib's database of information about the pictures and video clips under your picture sources. It holds information *about* your files, not copies of them. Everything else (albums, lists by date or place, slideshows) is built from it.

For each file, the library records:

| Information | Where it comes from |
|---|---|
| Picture source, path, file name, extension | The file system |
| Media type (picture or video clip) | The extension |
| File size and modification time | The file system |
| Date added | The time PictureLib first registered the file |
| Date taken | Exif data of JPEG pictures, or the creation time of MP4 and MOV clips. Other formats have none |
| **Date** | The date taken if there is one; otherwise, the earlier of the file time and the date added. This is the date used for sorting and for the lists by year |
| Folder 1 to Folder 5, Last folder | The folder names in the path (see below) |
| Width, height, orientation | The file header |
| Latitude and longitude | Exif data of JPEG pictures. Video clips have none |
| Country and city | Looked up from latitude and longitude, offline, using [GeoNames](https://www.geonames.org/) data |

**Folder 1 to Folder 5** count folder names from the top folder of the picture source. **Last folder** is the folder that directly contains the file. For the source `/media/Pictures` and the file `/media/Pictures/2025/Paris/IMG_0301.jpg`:

| Folder 1 | Folder 2 | Folder 3 | Folder 4 and 5 | Last folder |
|---|---|---|---|---|
| Pictures | 2025 | Paris | (empty) | Paris |

You can use these in [smart albums](#album-create), for example "Folder 2 is 2025".

<a id="first-run"></a>

### 2-1. Creating the library for the first time

When PictureLib is installed or enabled, or when Kodi starts, PictureLib checks whether the library file (`MyPictures.db`) exists. If it does not, and at least one picture source can be scanned, PictureLib asks:

![The question asked on first run](images/en/first-run.jpg)

- **Yes** scans all picture sources, including their subfolders. You can cancel from the progress window; whatever has been saved by then stays in the library.
- **No** (or Back) creates an empty library and does not ask again. You can add pictures at any time, one folder at a time, as described in [2-2-1](#add).

If **Update library on startup** (default: off) is turned on, PictureLib does not ask. The [automatic update](#update) builds the library instead.

<a id="managing"></a>

### 2-2. Managing the library

Your folders change over time, so the library has to follow them.

| Operation | What it does | By hand | Automatically |
|---|---|---|---|
| [Add](#add) | Registers new files and refreshes changed ones | **PictureLib… → Scan recursively** | Part of the update |
| [Remove](#remove) | Deletes records that are no longer wanted or valid | **PictureLib… → Remove from PictureLib**, or **Clean library** | Part of the update |
| [Update](#update) | Add, then Remove | Scan, then clean | At Kodi start, or on a schedule |

<a id="add"></a>

#### 2-2-1. Add

In Kodi's **Pictures** window, open the context menu of a picture source or of a folder in it and choose **PictureLib…**. The screenshot below shows a picture source named "Pictures":

![Context menu of a picture source](images/en/context-menu.jpg)

**PictureLib…** opens a submenu with two items, shown below. Choose **Scan recursively**. PictureLib checks everything under the folder, registers new files, and updates the information of changed files.

![The PictureLib submenu](images/en/context-picturelib.jpg)

To add just one file, you can open its context menu and choose **PictureLib… → Add to PictureLib**.

**A scan only adds and updates records.** It never removes any, even for files that are gone. Use [Remove](#remove) for that.

Sources that are not folders of files, such as `plugin://`, `upnp://`, `addons://`, and `videodb://`, are not scanned.

#### Leaving files out

The options are on the **Library** tab of the settings:

![Library settings, including the exclusion options](images/en/settings-library.jpg)

- **Exclude video clips when scanning** (default: off) stops new video clips from being added. Records of clips already in the library stay.
- **Exclude from scanning → File (glob)** skips files by name. The default, `folder.jpg|landscape.*|thumb.*|*-thumb.*|poster*|fanart*`, keeps folder art, media center artwork, and per-file thumbnails such as `clip-thumb.jpg` out of the library.
- **Exclude from scanning → Path (glob)** skips matching folders with everything in them. The default, `thumb*|.thumb*`, keeps thumbnail folders out.
- **Excluded paths** are individual files or folders you removed with [**Remove, never add again**](#remove).

> **Note:** `poster*` and `fanart*` match every picture whose name starts with "poster" or "fanart", and `thumb*` matches every folder whose name starts with "thumb". Remove or change these patterns if you keep pictures under such names.

Patterns are written as follows:

| Symbol | Matches |
|---|---|
| `*` | Any text, but not across `/` |
| `?` | One character |
| `[abc]`, `[!abc]` | One of the listed characters, or none of them |
| `**` | As a whole path segment: any number of folders |
| `\|` | Separates several patterns |

- A pattern **without** `/` is compared with the file name (File) or folder name (Path) at any depth.
- A pattern **with** `/` is compared with the whole path from the top of the picture source.
- Letter case is ignored unless **Case sensitive** is on.

| Setting | Pattern | Leaves out |
|---|---|---|
| File (glob) | `*.png` | Every PNG file |
| File (glob) | `/2024/*.jpg` | JPG files directly in the `2024` folder at the top of a source |
| Path (glob) | `raw` | Every folder named `raw` |
| Path (glob) | `/2024/raw` | Only the `raw` folder inside the top-level `2024` folder |

The top folder of a picture source itself is never excluded by a pattern. New patterns also apply to files already in the library: the next [Clean library](#remove) or automatic update removes their records.

<a id="remove"></a>

#### 2-2-2. Remove

Removing deletes **library records only**. Your files are never touched.

#### Remove pictures or folders yourself

In the **Pictures** window, open the context menu of a file or folder and choose **PictureLib… → Remove from PictureLib**. For a folder, all records under it are removed. PictureLib first shows how many records will go and which albums are affected:

![Confirmation before removing a folder](images/en/remove-confirm.jpg)

| Button | Result |
|---|---|
| **Remove** | Removes the records. The next scan adds the files again |
| **Remove, never add again** | Removes the records and adds the path to the excluded paths, so later scans skip it |
| **Cancel** | Changes nothing |

To undo "never add again", open **Library → Manage excluded paths** in the settings and remove the path.

#### Clean library

**Library → Clean library** in the settings finds records that are no longer valid:

- files that can no longer be found,
- files of picture sources you removed from Kodi,
- files that match the current exclusion patterns.

It shows what will be removed, and removes it after you confirm.

![Confirmation before cleaning the library](images/en/clean-confirm.jpg)

A source that cannot be reached does not mean its files have been deleted. For example, the SMB server that holds it may be off, or its USB drive unplugged. So:

- Records of an **inaccessible** source are removed only if they match an exclusion pattern.
- Records of an **empty** source (perhaps an unmounted drive) are listed for removal with a warning.
- Records of sources that have sharing turned off or are locked are not checked, and are removed only if they match an exclusion pattern.

<a id="update"></a>

#### 2-2-3. Update (Add + Remove)

An update adds new and changed files, then cleans the library.

**By hand:** first [scan](#add) your picture sources, and then run [Clean library](#remove).

**When Kodi starts:** turn on **Library → Update library on startup** (default: off). PictureLib then updates the library every time it starts, including when the add-on is re-enabled or upgraded. Turning the setting on does not start an update right away.

**On a schedule:** while Kodi is running, you can start an update from outside with `kodi-send`, even if the setting above is off. For example, this `crontab` line runs an update every day at 3:00 a.m.:

```text
0 3 * * * kodi-send --action='RunScript(script.picturelib,action=update,confirm=false)'
```

#### Confirmation before removing

An automatic update removes the same records as **Clean library**, with one difference: it keeps the records of an empty source unless they match an exclusion pattern. Because removing is the risky part, **Confirm before deleting during automatic update** (default: on) makes PictureLib show a summary and ask first. If you choose **No**, or do not answer within 60 seconds, nothing is removed.

The `confirm` argument of `RunScript` takes precedence over the setting:

| Argument | Asks before removing? |
|---|---|
| `confirm=true` | Yes |
| `confirm=false` | No |
| (none) | As the setting says |

When an update finishes, PictureLib reports how many records were added, updated, and removed. If another library task is running, the update waits for it. `kodi-send` does not return a result, so check the Kodi log when you use it.

<a id="backup"></a>

#### 2-2-4. Backup and restore

The library, your albums, and the excluded paths are all in one database file:

```text
special://profile/addon_data/script.picturelib/MyPictures.db
```

`special://profile/` is Kodi's user data folder: for the default profile, `~/.kodi/userdata/` on Linux and `%APPDATA%\Kodi\userdata\` on Windows.

#### Backup

PictureLib makes a backup by itself before an [import](#export-import), and before an add-on upgrade changes the structure of the database. Backups are kept in `addon_data/script.picturelib/backups/`, only the three newest, with names like `MyPictures-<date>-<time>-<reason>.db`, where `<reason>` is `import` or `migrate`.

For a backup of your own, quit Kodi and copy the whole `addon_data/script.picturelib/` folder; this keeps your PictureLib settings too. To restore such a copy, quit Kodi and put the folder back in place of the current one. ([Export](#export-import) is meant for moving records and albums, and leaves out settings and excluded paths.)

#### Restore

Restoring puts the library back as it was when the backup was made. To restore one of PictureLib's own backups:

1. Quit Kodi completely.
2. Choose the backup in `addon_data/script.picturelib/backups/`.
3. Move the current `MyPictures.db` somewhere safe, then copy the backup to `addon_data/script.picturelib/MyPictures.db`.
4. Delete `MyPictures.db-wal` and `MyPictures.db-shm` in the same folder, if they exist.
5. Start Kodi.

> **Warning:** Never replace these files while Kodi is running.

<a id="export-import"></a>

#### 2-2-5. Export, import, and other settings

#### Export and import

Export saves the library records and your albums to a single file, for example to move them to another Kodi. It contains neither your pictures nor the add-on settings and excluded paths. Both commands are at the bottom of the **Library** tab:

![Actions on the Library tab](images/en/settings-library-actions.jpg)

**Export:** choose **Export**, pick a folder, and PictureLib writes a file named `picturelib-export-<date>-<time>.json`.

![Export finished](images/en/export-done.jpg)

**Import:** choose **Import** and pick the file. PictureLib merges it into the current library, but first it shows what would be added and skipped, and asks you to confirm:

![Summary shown before importing](images/en/import-summary.jpg)

- Add the same picture sources in Kodi **before** importing. Records of pictures that are not in the current sources, or that cannot be accessed, are skipped.
- Nothing you already have is overwritten: for a record that exists, only its empty fields are filled.
- A standard album that exists gets the new members added; a smart album that exists is kept as it is. A different album with the same name is added with " (2)" after its name.
- PictureLib backs up the database before importing.

#### Other settings on the Library tab

| Setting | Default | Effect |
|---|---|---|
| Use Exif location | On | Records where pictures were taken. Turning it off hides location information at once and erases it at the next scan |
| Convert latitude/longitude to country/city | On | Needed for lists and conditions by country and city |
| Number of items to show → Recent, Random | 100 | Size of the "recently added" and "random" lists of pictures and of albums (50, 100, 200, or 500) |
| Manage excluded paths | | Shows the excluded paths and lets you remove them |

<a id="album"></a>

## 3. Album

<a id="what-is-an-album"></a>

### 3-1. What is an album?

An album is a logical collection of pictures and video clips. It does not copy or move any file: it only records which ones belong together. The same picture can be in many albums.

<a id="why-album"></a>

### 3-2. What is an album for?

An album gathers pictures that are scattered over different sources and folders into one list, which you can then open in Kodi, show in a skin widget, or play as a slideshow. For example:

- **Favorites:** hand-picked pictures from various trips, plus your whole `Garden` folder.
- **Trips in Korea:** every picture taken in South Korea since 2024, which grows by itself as you add pictures.
- **Since 2025:** a "recent years" list for a home screen widget.

An album that includes a folder or another album changes when that folder or album changes.

<a id="album-kinds"></a>

### 3-3. Kinds of albums

**System albums** come with PictureLib. **User albums** are the ones you create yourself, and there are two kinds of them, depending on how you build them.

| Kind | Contents | Updates itself | Use it when |
|---|---|---|---|
| System album | Fixed by PictureLib | Yes | You want all pictures, the newest, a random selection, and so on |
| Standard album | Members you pick: files, folders, and other user albums | Folders and albums in it do; the list of members does not | It is easier to pick the members yourself |
| Smart album | Every picture that matches your conditions | Yes | It is easier to set conditions for the members (such as when, where, or which folder) |

The five system albums are **All pictures**, **All video clips**, **All pictures and video clips**, **Recently added pictures**, and **Random pictures**.

PictureLib also provides seven **album nodes**. Most of the time you do not need to tell them apart from system albums, but there is one difference: an album node **holds no pictures itself; it lists the albums or folders that contain them**. The seven are **All albums**, **System albums**, **User albums**, **Recently added albums**, **Random albums**, **Albums by years**, and **Albums by places**. The last one is hidden if **Use Exif location** or **Convert latitude/longitude to country/city** is off.

System albums and album nodes cannot be edited or deleted.

<a id="album-manager"></a>

### 3-4. Album manager

You create, edit, and delete albums in the album manager. Open it from **Album → Open album manager** in the settings, or with the [script action](#script-actions) `albums`.

![Album settings](images/en/settings-album.jpg)

The album manager shows albums in two groups, system albums and user albums. The **System** group starts out folded. Under **User**, each of your albums is listed with the number of items in it:

![The album manager](images/en/album-list.jpg)

Open the **System** heading to see the system albums and album nodes:

![System albums and album nodes](images/en/album-list-system.jpg)

| To do this | Do this |
|---|---|
| Open an album in the Pictures window | Press OK (Enter) on it. Going back returns to the manager |
| Fold or unfold a group | Press OK on its heading |
| Select several albums | Press Space or remote key 0, or use the context menu |
| Create, edit, delete | **New**, **Edit**, **Delete** |
| Leave | **Close** |

<a id="album-create"></a>

#### 3-4-1. Create

Choose **New**, then the kind of album.

![Choosing the album type](images/en/album-type.jpg)

#### Standard album

![Editing a standard album](images/en/standard-album.jpg)

1. Select **Album name** to type a name. A name can be up to 40 characters wide (20 Korean, Chinese, or Japanese characters) and must differ from your other albums; letter case is ignored.
2. On the left, browse your pictures on the **Folders/Files** tab, or your other albums on the **Albums** tab. Only files that are in the library appear.
3. Select one or more items with Space, remote key 0, or the context menu, then press the arrow button (**→**) in the middle of the window to add them. If nothing is selected, the button adds the item the cursor was on just before you moved to it. In the screenshot above, for example, pressing Right on the keyboard or remote moves the cursor to the arrow button, and IMG_0302.jpg stays highlighted. Press the button, and IMG_0302.jpg is added to the members.
4. To take a member out, select it on the right and press **Delete** (or the keyboard Delete key, or **Remove** in the context menu).
5. Optionally, select the **Poster** thumbnail to choose the album's cover picture. The default is the first picture.
6. Choose **Save**. From an item in the **Members** list on the right, you can get there with the keyboard or remote: press Right (the key, not the arrow button on the screen) to move to **Delete**, then Down to move to **Cancel**, and then Left to **Save**.

Members stay in the order you added them. A member that is already there is skipped. An album needs at least one member, and albums cannot contain each other in a circle.

#### Smart album

A smart album is defined by conditions. This example, "Trips in Korea", collects everything dated 2024-01-01 or later **and** taken in South Korea:

![Conditions of a smart album](images/en/smart-album.jpg)

1. Type a name.
2. Choose the **Media type**: All, Pictures, or Videos.
3. Fill in the conditions you need. A row with no value is ignored, so leave unused rows empty.

   | Category | Field | Operators |
   |---|---|---|
   | Date | Date, Date taken, Date added | Before, After, In the last N days, Is empty, Is not empty |
   | Place | Country, City | Is, Is not, Contains, Does not contain, Starts with, Is empty, Is not empty |
   | Folder | Folder 1 to Folder 5, Last folder | Same as Place |
   | Album | The Picture/Clip | Is in, Is not in |
   | Path | Items | are under, are in |

   **Before** and **After** include the date you enter. Text is compared without regard to letter case.

   Date values are entered with a keypad, in the date format of your Kodi region settings:

   ![Entering a date](images/en/date-window.jpg)

4. Choose the **Sort** order (File name, Full path, Date, Date added, Date taken, or Random; ascending or descending) and, if you like, a **Limit** on the number of items.

   ![Sort order, and the Album and Path categories](images/en/smart-album-sort.jpg)

5. Choose **Check**. PictureLib shows what the conditions find:

   ![Result of Check](images/en/check-result.jpg)

6. Choose **OK**. The **Check** button becomes **Save**; press it to save. If you change anything other than the poster, check again.

A smart album needs at least one condition other than the media type.

**Combining conditions**

- Use **+** and **-** to add and remove rows (up to six in each category).
- The **AND/OR** button at the end of a row joins it with the next row. The **AND/OR** button above a category joins it with what comes before.
- The rows of one category are combined first, from top to bottom, and the category then counts as a single condition.
- The categories are then combined from top to bottom. AND and OR have the same priority, so `Date OR Place AND Folder` means `(Date OR Place) AND Folder`.
- To change that order, use the **( )** buttons, which group whole categories. Each press adds one bracket, up to three, then clears them, and the brackets must pair up. `Date OR (Place AND Folder)` needs one opening bracket on Place and one closing bracket on Folder.
- The media type always applies to the result as a whole.

**The Path condition**

Select the value field of the Path row to pick a folder:

![Choosing a folder](images/en/folder-picker.jpg)

| Operator | What the album shows |
|---|---|
| **are under** | The pictures of the folder and all its subfolders, as one flat list. It can be combined with other conditions; sort order and limit apply |
| **are in** | The folder as the Pictures window shows it: its subfolders and the pictures directly in it. **It must be the album's only condition and cannot be combined with any other** (you can still choose the media type), and there is no limit. The sort order applies to the pictures in the folder; subfolders stay first, by name |

If the folder disappears, the next clean or automatic update removes the condition from the smart album. If the folder is merely empty, or on a source that is offline, the condition is kept.

<a id="album-edit"></a>

#### 3-4-2. Edit

Move the cursor to a user album and choose **Edit**. The same window as for creating opens, filled in with the album's current definition. Change it and save. If you choose **Cancel** after changing something, PictureLib asks whether to discard the changes.

**Edit** works on the album under the cursor, even if other albums are selected.

<a id="album-delete"></a>

#### 3-4-3. Delete

Select the albums (or just move the cursor to one) and choose **Delete**. Only the albums are deleted, never pictures.

![Confirmation before deleting an album](images/en/album-delete.jpg)

If other albums use a deleted album (as a member or in a condition), the confirmation lists them too.

**Empty albums:** when **Album → Delete empty albums automatically** (default: on) is on, deleting pictures or albums also deletes every user album left empty. **An "empty" album is a standard album with no members, or a smart album with no conditions** (a media type alone does not count as a condition). An album that still has members or conditions is not empty, so it is never deleted automatically, even if it currently shows nothing.

<a id="slideshow"></a>

### 3-5. Recursive slideshow

Kodi offers **Recursive slideshow** in the context menu of folders in the Pictures window, but not everywhere: not on the picture sources in the top-level list, and not outside that window. In a widget on the home screen, for instance, albums, years, and cities get no **Recursive slideshow** from Kodi.

![Starting a slideshow from an album](images/en/slideshow-menu.jpg)

PictureLib can add **Recursive slideshow(PictureLib)** to the context menu of picture folders and of its own folder items. This is controlled by **Add recursive slideshow(PictureLib) context menu** on the **Tools** tab (default: on).

In the places where Kodi offers no **Recursive slideshow** (top-level picture sources, and PictureLib's folder items in skin widgets), PictureLib also adds its slideshow under that very name, **Recursive slideshow**. This item is always added, whatever the setting above, so with the setting on you see both items in those places.

![Tools settings](images/en/settings-tools.jpg)

How PictureLib's slideshow differs from Kodi's:

| | Kodi's slideshow | PictureLib's slideshow |
|---|---|---|
| What it plays | Reads the folder and its subfolders itself, or plays an add-on list as it is | The pictures of a folder registered in the library, the result of an album, the pictures of a year, city, or last folder, or everything an album node lists |
| Order | The order Kodi reads the folder | Path order for folders; the album's own order for albums; newest first for years and cities |
| Duplicates | May repeat pictures reached through nested sources | Each file once |
| Inaccessible files | Not checked when Kodi reads a folder itself | Checked and left out. For a long list on the network, after 100 files are verified some are added unchecked so that it starts sooner |
| Videos | Follows **Settings → Media → Pictures → Show video files in listings** for folders | Follows **Tools → Exclude videos from slideshow** (default: on) and says how many were left out |
| Nothing to show | No message | Says there is nothing to show |

<a id="how-to-use"></a>

## 4. How to use

<a id="lookup-paths"></a>

### 4-1. Lookup paths

A Kodi plugin add-on offers its lists to skins and other add-ons through addresses that start with `plugin://`. PictureLib's are called **lookup paths**. Use them to fill a skin widget with an album, for instance, wherever your skin asks for a widget's path.

> **Tip:** For a quick shortcut without paths, open an album in the Pictures window and choose **Add to favourites** in its context menu.

To try a path, go to Kodi's home screen and open it in the Pictures window (if that window is already open, Kodi may keep showing the previous list):

```bash
kodi-send --action='ActivateWindow(Pictures,"plugin://script.picturelib/v2/dates",return)'
```

All of PictureLib's lookup paths start with `plugin://script.picturelib`. The examples use the picture source `/media/Pictures`.

| Path | Result |
|---|---|
| `/v2/` | Entries for Albums, Folders, Last folders, Dates, and Places (no Places if location is off) |
| `/v2/albums` | The album nodes, then your albums |
| `/v2/albums?id=<public-id>` | One album or album node |
| `/v2/albums?name=<name>` | One user album, by name |
| `/v2/folders` | Picture sources and their folders |
| `/v2/lastfolders` | Pictures grouped by the name of their last folder |
| `/v2/dates` | Pictures grouped by year |
| `/v2/dates?year=<year>` | The pictures of one year |
| `/v2/places` | Pictures grouped by city |

#### Albums

```text
plugin://script.picturelib/v2/albums
```

![The album list](images/en/lookup-albums.jpg)

Open an album by its public ID or its name (`name`):

```text
# The 12 most recently added pictures
plugin://script.picturelib/v2/albums?id=system.recently-added&limit=12

# Your album "Trips in Korea" (the name must be URL-encoded)
plugin://script.picturelib/v2/albums?name=Trips%20in%20Korea
```

![Recently added pictures](images/en/lookup-recent.jpg)

| System albums | Album nodes |
|---|---|
| `system.all-pictures` | `system.all-albums` |
| `system.all-videos` | `system.system-albums` |
| `system.all-media` | `system.user-albums` |
| `system.recently-added` | `system.recently-added-albums` |
| `system.random` | `system.random-albums` |
| | `system.albums-by-years` |
| | `system.albums-by-places` |

- **`id` or `name`?** A name is easy to read, but a path that uses it stops working when you rename the album. A user album also has a public ID that never changes, so use `id` for a path that must keep working.
- System albums and album nodes can only be opened by `id`. If both are given, `name` is ignored.
- Names are matched ignoring letter case and leading and trailing spaces. If no album matches, the list is empty and a warning is written to the log.
- A smart album with the **are in** path condition returns subfolders followed by pictures, like `/v2/folders`.

#### Folders

```text
plugin://script.picturelib/v2/folders?path=%2Fmedia%2FPictures%2F2025
```

This returns the subfolders of `/media/Pictures/2025`, followed by the pictures directly in it:

![Subfolders of 2025](images/en/lookup-folders.jpg)

```text
plugin://script.picturelib/v2/folders?path=%2Fmedia%2FPictures%2F2025%2FParis
```

![Pictures in the Paris folder](images/en/lookup-folder.jpg)

- `path` is the folder to open. Its value is the `picturelib.folder_path` property of a folder item in the list.
- `media=image` or `media=video` (optional) shows only that kind of file. Subfolders are always listed, and their lists are filtered the same way.

A folder item's picture is chosen the way Kodi chooses it for an ordinary folder. The first that applies is used:

1. The folder's own `folder.jpg`, as the last scan saw it
2. Kodi's composite of four pictures, if the folder directly holds four or more (Kodi 21 or later)
3. The first picture by name, if it directly holds one to three
4. A representative picture from the folder and its subfolders
5. No picture

Steps 1 to 3 are skipped if Kodi's **Settings → Media → Pictures → Automatically generate thumbnails** is off. The fanart is always the representative picture. Because Kodi picks the pictures of a composite itself, a picture you excluded from the library can appear in it.

#### Last folders

```text
plugin://script.picturelib/v2/lastfolders
```

![Pictures grouped by last folder](images/en/lookup-lastfolders.jpg)

Folders with the same name, wherever they are, are merged into one. Add `name` to list the pictures:

```text
plugin://script.picturelib/v2/lastfolders?name=Jeju%20Trip
```

#### Dates

```text
plugin://script.picturelib/v2/dates
```

![Years](images/en/lookup-dates.jpg)

```text
plugin://script.picturelib/v2/dates?year=2024
```

![Pictures of 2024](images/en/lookup-year.jpg)

#### Places

```text
plugin://script.picturelib/v2/places
```

![Cities](images/en/lookup-places.jpg)

```text
plugin://script.picturelib/v2/places?country=South%20Korea&city=Seoul
```

#### Parameters

Values must be URL-encoded as UTF-8: a space is `%20`, `/` is `%2F`, and `여행` is `%EC%97%AC%ED%96%89`.

| Parameter | Used with | Meaning |
|---|---|---|
| `limit` | Picture lists | Number of items to return, 1 to 10000 (default 10000) |
| `offset` | Picture lists | Number of items to skip, 0 or more (default 0) |
| `id`, `name` | `/v2/albums` | Which album |
| `path`, `media` | `/v2/folders` | Which folder, and which kind of file |
| `name` | `/v2/lastfolders` | Folder name |
| `year` | `/v2/dates` | Four-digit year |
| `country`, `city` | `/v2/places` | Place |

Lists that contain only folders or albums ignore `limit` and `offset`. In a list that mixes folders and pictures, they apply to the pictures, and folders appear only when `offset` is omitted or 0.

```text
# 100 pictures of 2024, starting with the 101st
plugin://script.picturelib/v2/dates?year=2024&limit=100&offset=100
```

The `/v1/` paths of earlier releases still work with the same parameters, and are kept for at least one more release. In `/v1/`, a folder item always shows its representative picture, and picture items also carry the `picturelib.added_at` property.

#### Refreshing skin widgets

The Home window property `PictureLib.LibraryVersion` changes whenever the library or an album changes. A skin can append it to a widget's path, so that the widget then reloads its list:

```text
plugin://script.picturelib/v2/albums?id=system.recently-added&limit=20&reload=$INFO[Window(Home).Property(PictureLib.LibraryVersion)]
```

PictureLib ignores the `reload` parameter. Kodi reloads the list because the new value makes the path different.

#### Sorting a list in the Pictures window

Kodi's sort button orders a PictureLib picture list by **Default** (the list's own order), **Name**, **Path**, **Size**, or **Date**. A list of folders offers only **Default**, **Name**, and **Path**. This changes only what you see; smart album contents and PictureLib's slideshow still follow the album's own sort order.

<a id="script-actions"></a>

### 4-2. Script actions

A script action opens a PictureLib window or runs a task. Use one from a keymap, a skin button, or `kodi-send`:

```text
RunScript(script.picturelib,action=<action>)
```

| Action | What it does |
|---|---|
| `settings` | Opens the settings |
| `albums` | Opens the album manager |
| `manage_exclusions` | Manages the excluded paths |
| `clean` | Cleans the library (asks before removing) |
| `update` | Scans all picture sources, then cleans the library. `confirm=true` or `confirm=false` controls the question before removing |
| `export` | Exports the library and albums |
| `import` | Imports an exported file |

```bash
kodi-send --action='RunScript(script.picturelib,action=albums)'
```

Unlike lookup paths, script actions are not guaranteed to stay the same between PictureLib versions.

<a id="limitations"></a>

## Network sources and known limitations

- An external `plugin://` list returns paths without user names and passwords. To open pictures from SMB and similar sources through such a list, the credentials must be in Kodi's password store: enter them in **Add network location...**, or choose to save them in the login dialog.
- A source whose credentials are only in its URL (`smb://user:pass@host/share/`) works for scans and PictureLib slideshows, but a skin or another add-on may be unable to open the items unless the password store has an entry for that server.
- On a case-insensitive file system, two sources that differ only in letter case but point to the same place can register the same file twice.
- Pictures in sources that have sharing turned off, or that are locked, do not appear in external `plugin://` lists or PictureLib slideshows until unlocked. PictureLib cannot delete thumbnails or lists that Kodi saved earlier.
- Scanning and opening lists can be much slower on network sources than on local ones.
- NFS, SFTP, and WebDAV sources have not yet been verified on real devices.

PictureLib does not write credentials from URLs into its database, export files, logs, or external lists. It cannot control Kodi's own files, though, so a source URL with credentials can remain in Kodi's debug log and databases. Use the password store where possible, and check logs and profiles before sending them to anyone.

<a id="license"></a>

## License

PictureLib is licensed under GPL-2.0-or-later, its icons (based on Ionicons) under the MIT License, and its place data (GeoNames) under CC BY 4.0. See [LICENSE.txt](https://github.com/june3474/script.picturelib/blob/main/LICENSE.txt).
