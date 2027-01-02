# PictureLib

Kodi의 사진에 대한 지원은 영화나 음악에 비해 많이 빈약합니다. 버전 21(Omega) 현재, 사진 라이브러리(DB)를 아예 생성하지 않기 때문에 Kodi에서 사진 미디어 활용은 아주 제한될 수밖에 없습니다. PictureLib은 Kodi의 사진 소스 아래에 있는 사진과 짧은 비디오 클립의 라이브러리를 만드는 Kodi 애드온입니다. 폴더·날짜·장소별로 탐색하고, 앨범으로 묶고, 슬라이드쇼로 재생하고, 스킨의 홈 화면에 띄울 수 있습니다. 만약 당신이 jurialmunkey의 arctic 계열 skin을 쓴다면, PictureLib을 이용하여 홈 화면에 영화나 음악처럼 멋진 사진 메뉴를 만들 수 있습니다.

**PictureLib은 원본 사진·비디오 파일과 폴더를 생성·수정·삭제하지 않습니다.**

**사용 설명서:** [한국어](https://june3474.github.io/script.picturelib/manual-ko.html) · [English](https://june3474.github.io/script.picturelib/)

## 주요 기능

- Kodi에 등록된 로컬 및 네트워크 사진 소스의 재귀 스캔
- 폴더, 마지막 폴더(사진이 바로 들어 있는 폴더), 연도, 장소별 탐색
- 사용자가 구성원을 선택하거나 조건을 정하여 만드는 앨범
- 폴더와 앨범의 순환 슬라이드쇼
- 스킨과 다른 애드온에서 쓸 수 있는 사진 목록
- 라이브러리 수동/자동 업데이트, 내보내기·가져오기

## 요구 사항

- Kodi 20 (Nexus) 이상
- Python 3.8 이상, SQLite 3.31 이상
- 사진: `.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`. 비디오 클립: `.mov`, `.mp4`, `.mkv`

Gentoo Linux의 Kodi 21.3, Estuary 스킨에서 검증했습니다. 다른 운영체제, 다른 기기와 다른 스킨도 고려하여 작성하였지만 실제 동작과 성능은 보증하지 않습니다.

## 설치

### Git clone (권장)

[Kodi data folder](https://kodi.wiki/view/Kodi_data_folder) 아래의 `addons` 디렉토리에 저장소를 clone합니다. 일반적인 Linux 환경에서는 다음과 같습니다.

```bash
cd ~/.kodi/addons
git clone https://github.com/june3474/script.picturelib.git
```

Kodi를 다시 시작합니다. 애드온이 꺼져 있으면 **애드온 → 내 애드온 → 사진 애드온 → PictureLib**에서 **사용함**으로 바꿉니다.

### ZIP으로 설치

1. GitHub 저장소의 **Releases**에서 설치할 버전의 **Source code (zip)** 파일을 내려받습니다.
2. Kodi에서 **설정 → 시스템 → 애드온 → 알 수 없는 소스**를 켭니다.
3. **설정 → 애드온 → 압축 파일에서 설치**를 열고 내려받은 ZIP 파일을 선택합니다.

## 시작하기

1. 처음 사용할 때 PictureLib이 사진 소스를 스캔할지 묻습니다. **예**를 누르면 라이브러리를 만듭니다.
2. 나중에 폴더를 추가하려면 **사진** 창에서 그 폴더의 컨텍스트 메뉴를 열고 **PictureLib… → 재귀 스캔**을 선택합니다.
3. **애드온 → 사진 애드온 → PictureLib**에서 설정을 열면 여러 가지 옵션을 바꿀 수 있습니다. 설정의 **앨범 → 앨범 관리 화면 열기**에서는 앨범을 만들고 수정하고 삭제할 수 있습니다.
4. 스킨과 다른 애드온은 `plugin://` 경로로 PictureLib의 목록을 쓸 수 있습니다. 예를 들어 스킨의 홈 화면에 최근 추가된 사진을 띄우려면 위젯 경로를 `plugin://script.picturelib/v2/albums?id=system.recently-added`로 지정합니다.

> **사진이 빠졌나요?** 기본 설정에서는 스캔할 때 폴더 그림이나 썸네일로 보이는 파일과 폴더(`poster*`, `fanart*`, `thumb*` 등)를 제외합니다. [이 패턴은 바꿀 수 있습니다](https://june3474.github.io/script.picturelib/manual-ko.html#스캔에서-제외하기).

## 설명서에서 더 보기

- [라이브러리 관리](https://june3474.github.io/script.picturelib/manual-ko.html#managing): 추가, 삭제, 자동 업데이트, 백업, 내보내기와 가져오기
- [앨범](https://june3474.github.io/script.picturelib/manual-ko.html#album)과 [순환 슬라이드쇼](https://june3474.github.io/script.picturelib/manual-ko.html#slideshow)
- 스킨과 다른 애드온을 위한 [조회 경로](https://june3474.github.io/script.picturelib/manual-ko.html#lookup-paths)와 [스크립트 액션](https://june3474.github.io/script.picturelib/manual-ko.html#script-actions)
- [네트워크 소스와 알려진 제한 사항](https://june3474.github.io/script.picturelib/manual-ko.html#limitations)

## 라이선스와 출처

- 코드, 문서와 그 밖의 애드온 파일(아래 항목 제외): GPL-2.0-or-later
- Ionicons 기반 아이콘: MIT License
- 오프라인 장소 데이터: [GeoNames](https://www.geonames.org/) `cities15000`과 `countryInfo`,
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

전체 저작권 고지와 라이선스 본문은 [LICENSE.txt](../LICENSE.txt)를 참조하십시오.
