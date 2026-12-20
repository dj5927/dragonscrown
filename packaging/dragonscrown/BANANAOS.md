# Dragon's Crown for BananaOS RG DS / RG DS Plus

This experimental launcher keeps the original ARMv7 engine, with the upstream dcgl helper handling graphics in a separate ARM64 process. It keeps the original Vita aspect ratio on the top screen and does not replace firmware files.

1. Extract the matching BananaOS ZIP directly into the SD card's `roms/ports/` directory.
2. Keep `Dragons Crown.sh` next to `dragonscrown/`. Place your own compatible game files in `dragonscrown/gamedata/`. The package includes no game files.
3. Launch **Dragon's Crown** from **Ports**. On a failure, collect `dragonscrown/log.txt`.

**Language:** The Asian edition (PCSH00050) now defaults to Korean text when its original `sce_sys/param.sfo` is present. Existing explicit `language=` settings still win; set `language=korean` or `language=chinese` in `dragonscrown/settings.txt` to choose manually. The US edition stays in English. Keep your existing saves and game files when updating.

**한글:** 아시아판(PCSH00050)은 원본 `sce_sys/param.sfo`가 있으면 기본으로 한글이 표시됩니다. 기존에 언어를 직접 지정했다면 `dragonscrown/settings.txt`의 `language=korean` 줄로 바꿔 주세요. 미국판은 영어 그대로입니다. 기존 게임과 세이브는 유지됩니다.


**검증 범위:** BananaOS 0.8.0.27 커널의 가상 기기에서 32비트 엔진과 64비트 그래픽 모듈 연결을 확인했습니다. 가상 환경에 KMSDRM 화면이 없어 실제 상단 화면·소리·패드 및 Plus 1GB 장시간 플레이는 실기 미검증입니다. 화면은 원본 비율을 유지합니다. 기기 OTA나 별도 앱 설치는 필요하지 않습니다.

Original runtime: [AeolusUX v2.0.1](https://github.com/AeolusUX/dragonscrown-r36s/releases/tag/v2.0.1). Ubuntu ARM32 dependency versions and licensing are listed under `licenses/armhf/`. Use `python3 tools/make_banana_release.py --help` for the local packager.
