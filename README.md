# PictureLib

Kodi's support for pictures lags far behind its support for movies and music. As of version 21 (Omega), it does not create a picture library (database) at all, which severely limits what you can do with pictures in Kodi. PictureLib is a Kodi add-on that builds a library of the pictures and short video clips in your picture sources. You can browse them by folder, date, or place, group them into albums, play them as slideshows, and show them on your skin's home screen. If you use one of the Arctic skins by jurialmunkey, you can use PictureLib to build a picture menu on the home screen as attractive as the ones for movies and music.

**PictureLib never creates, modifies, or deletes your original picture or video files or folders.**

**User manual:** [English](https://june3474.github.io/script.picturelib/) · [한국어](https://june3474.github.io/script.picturelib/manual-ko.html)

## Features

- Recursive scanning of the local and network picture sources registered in Kodi
- Browsing by folder, last folder (the folder that directly contains a picture), year, and place
- Albums that you build from selected members or from conditions
- Recursive slideshows of folders and albums
- Picture lists for skins and other add-ons
- Manual or automatic library updates, and export and import

## Requirements

- Kodi 20 (Nexus) or later
- Python 3.8 or later and SQLite 3.31 or later
- Pictures: `.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`. Video clips: `.mov`, `.mp4`, `.mkv`

Tested on Gentoo Linux with Kodi 21.3 and the Estuary skin. PictureLib is written to work on other operating systems, devices, and skins too, but its behavior and performance there are not guaranteed.

## Installation

### Git clone (recommended)

Clone the repository into the `addons` directory of the [Kodi data folder](https://kodi.wiki/view/Kodi_data_folder). On a typical Linux installation:

```bash
cd ~/.kodi/addons
git clone https://github.com/june3474/script.picturelib.git
```

Restart Kodi. If the add-on is disabled, open **Add-ons → My add-ons → Picture add-ons → PictureLib** and choose **Enable**.

### Install from ZIP

1. Download the **Source code (zip)** file of the version you want from **Releases** in the GitHub repository.
2. In Kodi, turn on **Settings → System → Add-ons → Unknown sources**.
3. Open **Settings → Add-ons → Install from zip file** and select the ZIP file.

## Getting started

1. On first use, PictureLib asks whether to scan your picture sources. Choose **Yes** to build the library.
2. To add a folder later, open its context menu in the **Pictures** window and choose **PictureLib… → Scan recursively**.
3. Open the settings from **Add-ons → Picture add-ons → PictureLib** to adjust a range of options. **Album → Open album manager** there lets you create, edit, and delete albums.
4. Skins and other add-ons can use PictureLib's lists through its `plugin://` paths. For example, to show your recently added pictures on a skin's home screen, set a widget's path to `plugin://script.picturelib/v2/albums?id=system.recently-added`.

> **Missing pictures?** By default, a scan skips files and folders that look like artwork or thumbnails, such as those named `poster*`, `fanart*`, or `thumb*`. You can [change these patterns](https://june3474.github.io/script.picturelib/#leaving-files-out).

## More in the manual

- [Managing the library](https://june3474.github.io/script.picturelib/#managing): adding, removing, automatic updates, backup, export, and import
- [Albums](https://june3474.github.io/script.picturelib/#album) and the [recursive slideshow](https://june3474.github.io/script.picturelib/#slideshow)
- [Lookup paths](https://june3474.github.io/script.picturelib/#lookup-paths) for skins and other add-ons, and [script actions](https://june3474.github.io/script.picturelib/#script-actions)
- [Network sources and known limitations](https://june3474.github.io/script.picturelib/#limitations)

## License and attribution

- Code, documentation, and other add-on files (except the items below): GPL-2.0-or-later
- Icons based on Ionicons: MIT License
- Offline place data: [GeoNames](https://www.geonames.org/) `cities15000` and `countryInfo`,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

See [LICENSE.txt](LICENSE.txt) for the complete copyright notices and license texts.
