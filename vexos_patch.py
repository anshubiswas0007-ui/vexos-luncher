#!/usr/bin/env python3
"""VEXOS LAUNCHER - patch script for the upstream Zalith Launcher 2 source.

Run from the cloned source root:
    python3 vexos_patch.py

Optional files in the repo root (picked up automatically):
    vexos_logo.png   - launcher logo (welcome / about / app icon)
    vexos_bg.png     - artwork used on the home hero card
"""
import os
import pathlib
import re
import shutil

print("VEXOS: patching started")


def patch(path, pairs, required=False):
    p = pathlib.Path(path)
    if not p.exists():
        print("VEXOS: missing", path)
        return
    s = p.read_text()
    for old, new in pairs:
        if old in s:
            s = s.replace(old, new)
        elif required:
            print("VEXOS: WARN pattern not found in", path)
    p.write_text(s)
    print("VEXOS: patched", path)


def find_workspace_file(name):
    ws = os.environ.get("GITHUB_WORKSPACE")
    candidates = []
    if ws:
        candidates.append(pathlib.Path(ws) / name)
    candidates += [pathlib.Path("..") / name, pathlib.Path(name)]
    for c in candidates:
        if c.is_file():
            return c
    return None


# ---------------------------------------------------------------- repositories
patch("settings.gradle.kts", [
    ('plugins {\n    id("org.gradle.toolchains.foojay-resolver-convention") version("1.0.0")\n}\n\n', ''),
    ('pluginManagement {\n    repositories {\n        google {',
     'pluginManagement {\n    repositories {\n        mavenLocal()\n        google {'),
    ('        maven("https://jitpack.io")\n', ''),
    ('    repositories {\n        google()\n        mavenCentral()\n    }\n}',
     '    repositories {\n        mavenLocal()\n        google()\n        mavenCentral()\n    }\n}'),
])

patch("build.gradle.kts", [
    ('        maven { url = uri("https://jitpack.io") }\n', '        mavenLocal()\n'),
])

# ---------------------------------------------------------------- branding
patch("ZalithLauncher/gradle.properties", [
    ('launcher_name=ZalithLauncher', 'launcher_name=VEXOS LAUNCHER'),
    ('launcher_app_name=Zalith Launcher', 'launcher_app_name=VEXOS LAUNCHER'),
    ('launcher_short_name=ZL2', 'launcher_short_name=VEXOS'),
])

# ---------------------------------------------------------------- palette
LIGHT = {
    "primary": "5B3DF5", "onPrimary": "FFFFFF", "primaryContainer": "E4DEFF", "onPrimaryContainer": "190066",
    "secondary": "5A5D8C", "onSecondary": "FFFFFF", "secondaryContainer": "E1E0F9", "onSecondaryContainer": "171A42",
    "tertiary": "00687A", "onTertiary": "FFFFFF", "tertiaryContainer": "B4EBFF", "onTertiaryContainer": "001F27",
    "error": "BA1A1A", "onError": "FFFFFF", "errorContainer": "FFDAD6", "onErrorContainer": "410002",
    "background": "FBFAFF", "onBackground": "1B1B23", "surface": "FBFAFF", "onSurface": "1B1B23",
    "surfaceVariant": "E4E1EC", "onSurfaceVariant": "47464F", "outline": "787680", "outlineVariant": "C8C5D0",
    "scrim": "000000", "inverseSurface": "30303A", "inverseOnSurface": "F2F0FA", "inversePrimary": "C7BFFF",
    "surfaceDim": "DBD9E4", "surfaceBright": "FBFAFF", "surfaceContainerLowest": "FFFFFF",
    "surfaceContainerLow": "F5F3FD", "surfaceContainer": "EFEDF7", "surfaceContainerHigh": "E9E7F1",
    "surfaceContainerHighest": "E3E1EC",
}
DARK = {
    "primary": "C3B6FF", "onPrimary": "2A1A5E", "primaryContainer": "4B32B8", "onPrimaryContainer": "E8DEFF",
    "secondary": "A8B4FF", "onSecondary": "1B2350", "secondaryContainer": "2E3A78", "onSecondaryContainer": "DDE1FF",
    "tertiary": "7FD8F7", "onTertiary": "00363F", "tertiaryContainer": "0F4C5C", "onTertiaryContainer": "C4F0FF",
    "error": "FFB4AB", "onError": "690005", "errorContainer": "93000A", "onErrorContainer": "FFDAD6",
    "background": "0B0A1A", "onBackground": "E6E1F5", "surface": "0B0A1A", "onSurface": "E6E1F5",
    "surfaceVariant": "2A2740", "onSurfaceVariant": "C9C4DC", "outline": "6F6A88", "outlineVariant": "3A3653",
    "scrim": "000000", "inverseSurface": "E6E1F5", "inverseOnSurface": "1E1B2E", "inversePrimary": "5B3DF5",
    "surfaceDim": "0B0A1A", "surfaceBright": "33304A", "surfaceContainerLowest": "07060F",
    "surfaceContainerLow": "12111F", "surfaceContainer": "161526", "surfaceContainerHigh": "1E1C31",
    "surfaceContainerHighest": "27243D",
}

color_kt = pathlib.Path("ZalithLauncher/src/main/java/com/movtery/zalithlauncher/ui/theme/Color.kt")
if color_kt.exists():
    pattern = re.compile(r'^(val (\w+?)(Light|Dark) = ColorTheme\()Color\(0x[0-9A-Fa-f]{8}\)(, .*)$')
    out, changed = [], 0
    for line in color_kt.read_text().splitlines():
        m = pattern.match(line)
        if m:
            table = LIGHT if m.group(3) == "Light" else DARK
            if m.group(2) in table:
                line = m.group(1) + "Color(0xFF" + table[m.group(2)] + ")" + m.group(4)
                changed += 1
        out.append(line)
    color_kt.write_text("\n".join(out) + "\n")
    print("VEXOS: palette slots recolored:", changed)

patch("ZalithLauncher/src/main/java/com/movtery/zalithlauncher/ui/theme/NativeThemeUtils.kt", [
    ("ColorThemeType.EMBERMIRE -> if (darkTheme) 0xFFFFB598.toInt() else 0xFFA63A17.toInt()",
     "ColorThemeType.EMBERMIRE -> if (darkTheme) 0xFFC3B6FF.toInt() else 0xFF5B3DF5.toInt()"),
])

patch("ZalithLauncher/src/main/java/com/movtery/zalithlauncher/setting/LauncherSettings.kt", [
    ('        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) ColorThemeType.DYNAMIC\n'
     '        else ColorThemeType.EMBERMIRE', '        ColorThemeType.EMBERMIRE'),
    ('val launcherDarkMode = enumSetting("launcherDarkMode", DarkMode.FollowSystem)',
     'val launcherDarkMode = enumSetting("launcherDarkMode", DarkMode.Enable)'),
])

patch("ZalithLauncher/src/main/res/values/strings.xml", [
    ('<string name="theme_color_embermire">Embermire</string>',
     '<string name="theme_color_embermire">Vexos Purple</string>'),
])

# ---------------------------------------------------------------- launcher icon
pathlib.Path("ZalithLauncher/src/main/res/values/ic_launcher_background.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
    '    <color name="ic_launcher_background">#0B0A1A</color>\n</resources>\n')

pathlib.Path("ZalithLauncher/src/main/res/drawable/ic_launcher_foreground.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
    '    xmlns:aapt="http://schemas.android.com/aapt"\n'
    '    android:width="108dp" android:height="108dp"\n'
    '    android:viewportWidth="108" android:viewportHeight="108">\n'
    '    <path android:pathData="M0,0h108v108h-108z">\n'
    '        <aapt:attr name="android:fillColor">\n'
    '            <gradient android:type="linear" android:startX="0" android:startY="0"\n'
    '                android:endX="108" android:endY="108"\n'
    '                android:startColor="#241A55" android:centerColor="#140F33" android:endColor="#07060F"/>\n'
    '        </aapt:attr>\n'
    '    </path>\n'
    '    <path android:pathData="M34,32h13l7,26l7,-26h13l-14,46h-12z">\n'
    '        <aapt:attr name="android:fillColor">\n'
    '            <gradient android:type="linear" android:startX="34" android:startY="32"\n'
    '                android:endX="74" android:endY="78"\n'
    '                android:startColor="#C3B6FF" android:centerColor="#8B6CFF" android:endColor="#5B3DF5"/>\n'
    '        </aapt:attr>\n'
    '    </path>\n'
    '    <path android:pathData="M47,84h14v4h-14z" android:fillColor="#00E5FF" android:fillAlpha="0.85"/>\n'
    '</vector>\n')

pathlib.Path("ZalithLauncher/src/main/res/drawable/ic_launcher_monochrome.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
    '    android:width="108dp" android:height="108dp"\n'
    '    android:viewportWidth="108" android:viewportHeight="108">\n'
    '    <path android:pathData="M34,32h13l7,26l7,-26h13l-14,46h-12z" android:fillColor="#FFFFFF"/>\n'
    '</vector>\n')

patch("ZalithLauncher/src/main/res/values/themes.xml", [
    ('<item name="windowSplashScreenAnimatedIcon">@drawable/splash_launcher</item>',
     '<item name="windowSplashScreenAnimatedIcon">@drawable/splash_launcher</item>\n'
     '        <item name="windowSplashScreenBackground">#FF0B0A1A</item>'),
])

# ---------------------------------------------------------------- PetLib rust optional
patch("PetLib/build.gradle.kts", [
    ('        if (tool("cargo", listOf("--version")) == null) {\n'
     '            throw GradleException(\n'
     '                "Rust toolchain is required to build PetLib. Install it from https://rustup.rs and retry."\n'
     '            )\n        }',
     '        if (tool("cargo", listOf("--version")) == null) {\n'
     '            logger.warn("VEXOS: cargo not found - skipping PetLib native build.")\n'
     '            return@doLast\n        }'),
    ('        if (tool("cargo", listOf("ndk", "--version")) == null) {\n'
     '            throw GradleException(\n'
     '                "cargo-ndk is required to build PetLib. Install it with: cargo install cargo-ndk"\n'
     '            )\n        }',
     '        if (tool("cargo", listOf("ndk", "--version")) == null) {\n'
     '            logger.warn("VEXOS: cargo-ndk not found - skipping PetLib native build.")\n'
     '            return@doLast\n        }'),
    ('        if (missing.isNotEmpty()) {\n'
     '            throw GradleException(\n'
     '                "Missing Rust Android targets for PetLib. Install them with: rustup target add ${missing.joinToString(" ")}"\n'
     '            )\n        }',
     '        if (missing.isNotEmpty()) {\n'
     '            logger.warn("VEXOS: missing Rust targets - skipping PetLib native build.")\n'
     '            return@doLast\n        }'),
])

patch("ZalithLauncher/src/main/java/com/movtery/zalithlauncher/game/support/touch_controller/ControllerProxy.kt", [
    ('Os.setenv("TOUCH_CONTROLLER_PROXY_SOCKET", BuildKeys.LAUNCHER_NAME, true)',
     'Os.setenv("TOUCH_CONTROLLER_PROXY_SOCKET", "VexosLauncher", true)'),
])

print("VEXOS: part 1 done")
