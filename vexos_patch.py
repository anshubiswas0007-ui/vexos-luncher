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

# ---------------------------------------------------------------- custom rail icons
ICON_BODY = {
    "ic_vexos_home": '<path android:pathData="M3,11 L12,3 L21,11" android:strokeColor="#C3B6FF" android:strokeWidth="2" android:strokeLineCap="round" android:strokeLineJoin="round"/><path android:pathData="M6,10 V20 H18 V10" android:strokeColor="#C3B6FF" android:strokeWidth="2" android:strokeLineCap="round" android:strokeLineJoin="round"/>',
    "ic_vexos_versions": '<path android:pathData="M12,3 L21,7.5 L12,12 L3,7.5 Z" android:strokeColor="#C3B6FF" android:strokeWidth="2" android:strokeLineJoin="round"/><path android:pathData="M3,12 L12,16.5 L21,12" android:strokeColor="#C3B6FF" android:strokeWidth="2" android:strokeLineCap="round"/><path android:pathData="M3,16.5 L12,21 L21,16.5" android:strokeColor="#C3B6FF" android:strokeWidth="2" android:strokeLineCap="round"/>',
    "ic_vexos_account": '<path android:pathData="M12,5 A3.2,3.2 0 1,0 12,11.4 A3.2,3.2 0 1,0 12,5" android:strokeColor="#C3B6FF" android:strokeWidth="2"/><path android:pathData="M5,20 C5,16.5 8,14.5 12,14.5 C16,14.5 19,16.5 19,20" android:strokeColor="#C3B6FF" android:strokeWidth="2" android:strokeLineCap="round"/>',
    "ic_vexos_settings": '<path android:pathData="M4,8 H20 M4,16 H20" android:strokeColor="#C3B6FF" android:strokeWidth="2" android:strokeLineCap="round"/><path android:pathData="M9,5.5 A2.5,2.5 0 1,0 9,10.5 A2.5,2.5 0 1,0 9,5.5" android:fillColor="#0B0A1A" android:strokeColor="#C3B6FF" android:strokeWidth="2"/><path android:pathData="M15,13.5 A2.5,2.5 0 1,0 15,18.5 A2.5,2.5 0 1,0 15,13.5" android:fillColor="#0B0A1A" android:strokeColor="#C3B6FF" android:strokeWidth="2"/>',
}
for name, body in ICON_BODY.items():
    pathlib.Path("ZalithLauncher/src/main/res/drawable/" + name + ".xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
        '    android:width="24dp" android:height="24dp"\n'
        '    android:viewportWidth="24" android:viewportHeight="24">\n'
        '    ' + body + '\n</vector>\n')
print("VEXOS: custom icons written")

# ---------------------------------------------------------------- logo / artwork
logo_src = find_workspace_file("vexos_logo.png")
if logo_src is not None:
    shutil.copyfile(logo_src, "ZalithLauncher/src/main/res/drawable/vexos_logo.png")
    pathlib.Path("ZalithLauncher/src/main/res/drawable/vexos_icon_fg.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<inset xmlns:android="http://schemas.android.com/apk/res/android"\n'
        '    android:drawable="@drawable/vexos_logo"\n'
        '    android:inset="20%" />\n')
    patch("ZalithLauncher/src/main/res/mipmap-anydpi-v26/ic_launcher.xml", [
        ('android:drawable="@drawable/ic_launcher_foreground"', 'android:drawable="@drawable/vexos_icon_fg"'),
    ])
    patch("ZalithLauncher/src/main/res/mipmap-anydpi-v26/ic_launcher_round.xml", [
        ('android:drawable="@drawable/ic_launcher_foreground"', 'android:drawable="@drawable/vexos_icon_fg"'),
    ])
    patch("ZalithLauncher/src/main/res/drawable/splash_launcher.xml", [
        ('android:drawable="@drawable/ic_launcher_foreground"', 'android:drawable="@drawable/vexos_logo"'),
    ])
    patch("ZalithLauncher/src/main/java/com/movtery/zalithlauncher/ui/screens/splash/WelcomeScreen.kt", [
        ("painterResource(R.drawable.img_launcher)", "painterResource(R.drawable.vexos_logo)"),
    ])
    patch("ZalithLauncher/src/main/java/com/movtery/zalithlauncher/ui/screens/content/settings/AboutInfoScreen.kt", [
        ("painterResource(R.drawable.img_launcher)", "painterResource(R.drawable.vexos_logo)"),
    ])
    print("VEXOS: real logo installed")
else:
    print("VEXOS: no vexos_logo.png, keeping the vector icon")

art_src = find_workspace_file("vexos_bg.png")
if art_src is not None:
    shutil.copyfile(art_src, "ZalithLauncher/src/main/res/drawable/vexos_bg.png")
    print("VEXOS: hero artwork installed")
else:
    print("VEXOS: no vexos_bg.png, hero card stays text only")

# ---------------------------------------------------------------- home cards
home_cards = pathlib.Path("ZalithLauncher/src/main/java/com/movtery/zalithlauncher/ui/screens/content/home/HomeCards.kt")
if home_cards.exists():
    hc = home_cards.read_text()

    # drop the forced debug warning card
    hc = hc.replace('        if (BuildConfig.DEBUG) {\n            add(debugWarningCard())\n        }',
                    '        add(vexosHeroCard())')

    hero_image = ""
    if art_src is not None:
        hero_image = (
            '                Image(\n'
            '                    painter = painterResource(R.drawable.vexos_bg),\n'
            '                    contentDescription = null,\n'
            '                    modifier = Modifier\n'
            '                        .fillMaxWidth()\n'
            '                        .height(150.dp),\n'
            '                    contentScale = ContentScale.Crop\n'
            '                )\n'
        )

    hero_fn = (
        '    private fun vexosHeroCard() = SystemCard(id = "system_vexos_hero") {\n'
        '        BackgroundCard(\n'
        '            modifier = Modifier.fillMaxWidth(),\n'
        '            shape = MaterialTheme.shapes.extraLarge\n'
        '        ) {\n'
        '            Column(\n'
        '                modifier = Modifier.padding(horizontal = 16.dp, vertical = 14.dp),\n'
        '                verticalArrangement = Arrangement.spacedBy(6.dp)\n'
        '            ) {\n'
        + hero_image +
        '                Text(\n'
        '                    text = BuildKeys.LAUNCHER_NAME,\n'
        '                    style = MaterialTheme.typography.headlineMedium\n'
        '                )\n'
        '                Text(\n'
        '                    text = "Launch Beyond Limits  ·  Minecraft Java Edition",\n'
        '                    style = MaterialTheme.typography.bodyLarge\n'
        '                )\n'
        '            }\n'
        '        }\n'
        '    }\n\n'
    )

    if "private fun vexosHeroCard()" not in hc:
        hc = hc.replace("    private fun debugWarningCard()", hero_fn + "    private fun debugWarningCard()")

    if art_src is not None:
        if "import androidx.compose.foundation.Image" not in hc:
            hc = hc.replace("import androidx.compose.foundation.layout.Arrangement",
                            "import androidx.compose.foundation.Image\nimport androidx.compose.foundation.layout.Arrangement", 1)
        if "import androidx.compose.ui.layout.ContentScale" not in hc:
            hc = hc.replace("import androidx.compose.ui.draw.alpha",
                            "import androidx.compose.ui.draw.alpha\nimport androidx.compose.ui.layout.ContentScale", 1)
        if "import androidx.compose.ui.res.painterResource" not in hc:
            hc = hc.replace("import androidx.compose.ui.res.stringResource",
                            "import androidx.compose.ui.res.painterResource\nimport androidx.compose.ui.res.stringResource", 1)
        if "import androidx.compose.foundation.layout.height" not in hc:
            hc = hc.replace("import androidx.compose.foundation.layout.fillMaxWidth",
                            "import androidx.compose.foundation.layout.fillMaxWidth\nimport androidx.compose.foundation.layout.height", 1)

    home_cards.write_text(hc)
    print("VEXOS: home cards patched")

# ---------------------------------------------------------------- main screen rail
main = pathlib.Path("ZalithLauncher/src/main/java/com/movtery/zalithlauncher/ui/screens/main/MainScreen.kt")
if main.exists():
    ms = main.read_text()

    # imports
    if "import androidx.compose.foundation.background" not in ms:
        ms = ms.replace("import androidx.compose.foundation.clickable",
                        "import androidx.compose.foundation.background\nimport androidx.compose.foundation.clickable", 1)
    if "import androidx.compose.ui.graphics.Brush" not in ms:
        ms = ms.replace("import androidx.compose.ui.graphics.Color",
                        "import androidx.compose.ui.graphics.Brush\nimport androidx.compose.ui.graphics.Color", 1)

    anchor = ("        Column(\n            modifier = Modifier\n"
              "                .fillMaxSize()\n        ) {\n            TopBar(")
    rail_open = (
        '        Box(\n'
        '            modifier = Modifier\n'
        '                .fillMaxSize()\n'
        '                .background(\n'
        '                    Brush.verticalGradient(\n'
        '                        listOf(Color(0xFF1D0B45), Color(0xFF0B0A1A), Color(0xFF160934))\n'
        '                    )\n'
        '                )\n'
        '        ) { // VEXOS_BG\n'
        '        Row(\n'
        '            modifier = Modifier.fillMaxSize()\n'
        '        ) {\n'
        '            VexosRail(\n'
        '                inLauncherScreen = inLauncherScreen,\n'
        '                inSettingsScreen = mainScreenKey is NestedNavKey.Settings,\n'
        '                onHome = toMainScreen,\n'
        '                onVersions = {\n'
        '                    screenBackStackModel.mainScreen.navigateTo(NormalNavKey.VersionsManager)\n'
        '                },\n'
        '                onAccount = {\n'
        '                    screenBackStackModel.mainScreen.navigateTo(NormalNavKey.AccountManager())\n'
        '                },\n'
        '                onSettings = {\n'
        '                    screenBackStackModel.mainScreen.removeAndNavigateTo(\n'
        '                        removes = screenBackStackModel.clearBeforeNavKeys,\n'
        '                        screenKey = screenBackStackModel.settingsScreen\n'
        '
