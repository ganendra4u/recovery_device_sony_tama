#!/usr/bin/env python3
"""Apply build-time CI patches to the synced OrangeFox source tree."""

import pathlib
import sys


def replace_unique(
    path: pathlib.Path,
    anchor: str,
    replacement: str,
    marker: str,
    *,
    expected_count: int = 1,
    optional: bool = False,
) -> None:
    if not path.is_file():
        if optional:
            print(f"WARN: {path} not found; skipping optional patch")
            return
        print(f"ERROR: {path} not found", file=sys.stderr)
        sys.exit(1)

    src = path.read_text(encoding="utf-8")
    if marker in src:
        print(f"Already patched: {path} ({marker[:48]}...)")
        return

    count = src.count(anchor)
    if count != expected_count:
        if optional:
            print(f"WARN: expected {expected_count} anchor(s) in {path}, found {count}; skipping")
            return
        print(
            f"ERROR: expected {expected_count} anchor(s) in {path}, found {count}:\n{anchor}",
            file=sys.stderr,
        )
        sys.exit(1)

    path.write_text(src.replace(anchor, replacement), encoding="utf-8")
    print(f"Patched {path} ({count} replacement(s))")


def patch_recovery(build_dir: pathlib.Path) -> None:
    rec = build_dir / "bootable/recovery"

    # 1. Custom console banner in TWFunc::Welcome_Message()
    replace_unique(
        rec / "twrp-functions.cpp",
        '    gui_print("--------------------------\\n");\n    Fox_Has_Welcomed++;\n',
        '    gui_print("\\n");\n'
        '    gui_print_color("green", "Powered by Ganendra4u!\\n");\n'
        '    gui_print("--------------------------\\n");\n'
        '    Fox_Has_Welcomed++;\n',
        'Powered by Ganendra4u!',
    )

    # 2. Use the device-specific flashlight helper script when present
    replace_unique(
        rec / "gui/action.cpp",
        'int GUIAction::flashlightImpl(std::string arg __unused)\n'
        '{\n'
        '    string enable_flash;\n'
        '    DataManager::GetValue(OF_FLASHLIGHT_ENABLE_STR, enable_flash);\n'
        '    if (enable_flash == "1") {\n',
        'int GUIAction::flashlightImpl(std::string arg __unused)\n'
        '{\n'
        '    string enable_flash;\n'
        '    DataManager::GetValue(OF_FLASHLIGHT_ENABLE_STR, enable_flash);\n'
        '    if (enable_flash == "1") {\n'
        '\t\tconst std::string fl_script = "/system/bin/fox_flashlight.sh";\n'
        '\t\tif (TWFunc::Path_Exists(fl_script)) {\n'
        '\t\t\tstd::string fl_used;\n'
        '\t\t\tDataManager::GetValue("of_flash_on", fl_used);\n'
        '\t\t\tif (fl_used == "1") {\n'
        '\t\t\t\tTWFunc::RunFoxScript(fl_script, "off");\n'
        '\t\t\t\tDataManager::SetValue("of_flash_on", "0");\n'
        '\t\t\t} else {\n'
        '\t\t\t\tTWFunc::RunFoxScript(fl_script, "on");\n'
        '\t\t\t\tDataManager::SetValue("of_flash_on", "1");\n'
        '\t\t\t}\n'
        '\t\t\treturn 0;\n'
        '\t\t}\n',
        'fox_flashlight.sh',
    )

    # 3. Install custom maintainer avatar in Settings -> About
    avatar_src = pathlib.Path(__file__).resolve().parent / "maintainer.png"
    avatar_dst = rec / "gui/theme/portrait_hdpi/images/Default/About/maintainer.png"
    if not avatar_src.is_file():
        print(f"ERROR: {avatar_src} not found", file=sys.stderr)
        sys.exit(1)
    if not avatar_dst.parent.is_dir():
        print(f"ERROR: {avatar_dst.parent} not found", file=sys.stderr)
        sys.exit(1)
    avatar_bytes = avatar_src.read_bytes()
    if avatar_dst.is_file() and avatar_dst.read_bytes() == avatar_bytes:
        print(f"Already installed: {avatar_dst}")
    else:
        avatar_dst.write_bytes(avatar_bytes)
        print(f"Installed maintainer avatar: {avatar_dst}")


def main() -> None:
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <BUILD_DIR>", file=sys.stderr)
        sys.exit(2)

    build_dir = pathlib.Path(sys.argv[1]).resolve()
    patch_recovery(build_dir)


if __name__ == "__main__":
    main()
