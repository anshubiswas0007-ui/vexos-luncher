import pathlib, re

def patch(path, pairs, required=True):
    p = pathlib.Path(path)
    if not p.exists():
        print("MISSING", path)
        return
    s = p.read_text()
    for old, new in pairs:
        if old in s:
            s = s.replace(old, new)
        elif required:
            print("WARN: pattern not found in", path, "->", old[:60].replace("\n", " "))
    p.write_text(s)
    print("patched", path)

# repositories: drop jitpack, use mavenLocal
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

# branding
patch("ZalithLauncher/gradle.properties", [
    ('launcher_name=ZalithLauncher', 'launcher_name=VEXOS LAUNCHER'),
    ('launcher_app_name=Zalith Launcher', 'launcher_app_name=VEXOS LAUNCHER'),
    ('launcher_short_name=ZL2', 'launcher_short_name=VEXOS'),
])

# dark purple-blue palette (embermire slot = index 0 of ColorTheme)
L = {"primary": "5B3DF5", "onPrimary": "FFFFFF", "primaryContainer": "E4DEFF", "onPrimaryContainer": "190066",
     "secondary": "5A5D8C", "onSecondary": "FFFFFF", "secondaryContainer": "E1E0F9", "onSecondaryContainer": "171A42",
     "tertiary": "00687A", "onTertiary": "FFFFFF", "tertiaryContainer": "B4EBFF", "onTertiaryContainer": "001F27",
     "error": "BA1A1A", "onError": "FFFFFF", "errorContainer": "FFDAD6", "onErrorContainer": "410002",
     "background": "FBFAFF", "onBackground": "1B1B23", "surface": "FBFAFF", "onSurface": "1B1B23",
     "surfaceVariant": "E4E1EC", "onSurfaceVariant": "47464F", "outline": "787680", "outlineVariant": "C8C5D0",
     "scrim": "000000", "inverseSurface": "30303A", "inverseOnSurface": "F2F0FA", "inversePrimary": "C7BFFF",
     "surfaceDim": "DBD9E4", "surfaceBright": "FBFAFF", "surfaceContainerLowest": "FFFFFF",
     "surfaceContainerLow": "F5F3FD", "surfaceContainer": "EFEDF7", "surfaceContainerHigh": "E9E7F1",
     "surfaceContainerHighest": "E3E1EC"}
D = {"primary": "C3B6FF", "onPrimary": "2A1A5E", "primaryContainer": "4B32B8", "onPrimaryContainer": "E8DEFF",
     "secondary": "A8B4FF", "onSecondary": "1B2350", "secondaryContainer": "2E3A78", "onSecondaryContainer": "DDE1FF",
     "tertiary": "7FD8F7", "onTertiary": "00363F", "tertiaryContainer": "0F4C5C", "onTertiaryContainer": "C4F0FF",
     "error": "FFB4AB", "onError": "690005", "errorContainer": "93000A", "onErrorContainer": "FFDAD6",
     "background": "0B0A1A", "onBackground": "E6E1F5", "surface": "0B0A1A", "onSurface": "E6E1F5",
     "surfaceVariant": "2A2740", "onSurfaceVariant": "C9C4DC", "outline": "6F6A88", "outlineVariant": "3A3653",
     "scrim": "000000", "inverseSurface": "E6E1F5", "inverseOnSurface": "1E1B2E", "inversePrimary": "5B3DF5",
     "surfaceDim": "0B0A1A", "surfaceBright": "33304A", "surfaceContainerLowest": "07060F",
     "surfaceContainerLow": "12111F", "surfaceContainer": "161526", "surfaceContainerHigh": "1E1C31",
     "surfaceContainerHighest": "27243D"}

cp = pathlib.Path("ZalithLauncher/src/main/java/com/movtery/zalithlauncher/ui/theme/Color.kt")
src = cp.read_text()
pat = re.compile(r'^(val (\w+?)(Light|Dark) = ColorTheme\()Color\(0x[0-9A-Fa-f]{8}\)(, .*)$')
out, n = [], 0
for line in src.splitlines():
    m = pat.match(line)
    if m:
        table = L if m.group(3) == "Light" else D
        if m.group(2) in table:
            line = m.group(1) + "Color(0xFF" + table[m.group(2)] + ")" + m.group(4)
            n += 1
    out.append(line)
cp.write_text("\n".join(out) + "\n")
print("palette slots recolored:", n)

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

pathlib.Path("ZalithLauncher/src/main/res/values/ic_launcher_background.xml").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
    '    <color name="ic_launcher_background">#0B0A1A</color>\n</resources>\n')

FG = """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:aapt="http://schemas.android.com/aapt"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:pathData="M0,0h108v108h-108z">
        <aapt:attr name="android:fillColor">
            <gradient android:type="linear" android:startX="0" android:startY="0"
                android:endX="108" android:endY="108"
                android:startColor="#241A55" android:centerColor="#140F33" android:endColor="#07060F"/>
        </aapt:attr>
    </path>
    <path android:pathData="M34,32h13l7,26l7,-26h13l-14,46h-12z">
        <aapt:attr name="android:fillColor">
            <gradient android:type="linear" android:startX="34" android:startY="32"
                android:endX="74" android:endY="78"
                android:startColor="#C3B6FF" android:centerColor="#8B6CFF" android:endColor="#5B3DF5"/>
        </aapt:attr>
    </path>
    <path android:pathData="M47,84h14v4h-14z" android:fillColor="#00E5FF" android:fillAlpha="0.85"/>
</vector>
"""
pathlib.Path("ZalithLauncher/src/main/res/drawable/ic_launcher_foreground.xml").write_text(FG)

MONO = """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:pathData="M34,32h13l7,26l7,-26h13l-14,46h-12z" android:fillColor="#FFFFFF"/>
</vector>
"""
pathlib.Path("ZalithLauncher/src/main/res/drawable/ic_launcher_monochrome.xml").write_text(MONO)

patch("ZalithLauncher/src/main/res/values/themes.xml", [
    ('<item name="windowSplashScreenAnimatedIcon">@drawable/splash_launcher</item>',
     '<item name="windowSplashScreenAnimatedIcon">@drawable/splash_launcher</item>\n'
     '        <item name="windowSplashScreenBackground">#FF0B0A1A</item>'),
])

# PetLib: Rust toolchain optional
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

# --- remove the forced "test version" warning card on the home screen ---
patch("ZalithLauncher/src/main/java/com/movtery/zalithlauncher/ui/screens/content/home/HomeCards.kt", [
    ('        if (BuildConfig.DEBUG) {\n            add(debugWarningCard())\n        }',
     '        // VEXOS: test-build warning card removed'),
])

# --- keep the touch-controller socket name stable while the display name changes ---
patch("ZalithLauncher/src/main/java/com/movtery/zalithlauncher/game/support/touch_controller/ControllerProxy.kt", [
    ('Os.setenv("TOUCH_CONTROLLER_PROXY_SOCKET", BuildKeys.LAUNCHER_NAME, true)',
     'Os.setenv("TOUCH_CONTROLLER_PROXY_SOCKET", "VexosLauncher", true)'),
])

# --- VEXOS logo for welcome / about screens (replaces the upstream logo) ---
VEXOS_LOGO = """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:aapt="http://schemas.android.com/aapt"
    android:width="192dp" android:height="192dp"
    android:viewportWidth="192" android:viewportHeight="192">
    <path android:pathData="M60,52h24l12,44l12,-44h24l-24,88h-24z">
        <aapt:attr name="android:fillColor">
            <gradient android:type="linear" android:startX="60" android:startY="52"
                android:endX="132" android:endY="140"
                android:startColor="#C3B6FF" android:centerColor="#8B6CFF" android:endColor="#5B3DF5"/>
        </aapt:attr>
    </path>
    <path android:pathData="M84,150h24v6h-24z" android:fillColor="#00E5FF"/>
</vector>
"""
pathlib.Path("ZalithLauncher/src/main/res/drawable/ic_vexos_logo.xml").write_text(VEXOS_LOGO)

# --- use the real VEXOS logo image if the repo provides one (vexos_logo.png) ---
import os, shutil
_logo_src = None
_ws = os.environ.get("GITHUB_WORKSPACE")
if _ws:
    _cand = pathlib.Path(_ws) / "vexos_logo.png"
    if _cand.is_file():
        _logo_src = _cand
if _logo_src is None:
    _cand = pathlib.Path("../vexos_logo.png")
    if _cand.is_file():
        _logo_src = _cand
if _logo_src is not None:
    shutil.copyfile(_logo_src, "ZalithLauncher/src/main/res/drawable/vexos_logo.png")
    print("VEXOS: real logo image installed")
else:
    print("VEXOS: vexos_logo.png not found, using vector logo")


LOGO_RES = "vexos_logo" if _logo_src is not None else "ic_vexos_logo"

# --- app icon + splash use the real logo when available ---
if _logo_src is not None:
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
    ("painterResource(R.drawable.img_launcher)", "painterResource(R.drawable." + LOGO_RES + ")"),
])
patch("ZalithLauncher/src/main/java/com/movtery/zalithlauncher/ui/screens/content/settings/AboutInfoScreen.kt", [
    ("painterResource(R.drawable.img_launcher)", "painterResource(R.drawable." + LOGO_RES + ")"),
])

# --- VEXOS hero card at the top of the home screen ---
HERO = """    private fun vexosHeroCard() = SystemCard(id = "system_vexos_hero") {
        BackgroundCard(
            modifier = Modifier.fillMaxWidth(),
            shape = MaterialTheme.shapes.extraLarge
        ) {
            Column(
                modifier = Modifier.padding(horizontal = 16.dp, vertical = 14.dp),
                verticalArrangement = Arrangement.spacedBy(6.dp)
            ) {
                Text(
                    text = BuildKeys.LAUNCHER_NAME,
                    style = MaterialTheme.typography.headlineSmall
                )
                Text(
                    text = "Minecraft Java Edition launcher",
                    style = MaterialTheme.typography.bodyMedium
                )
            }
        }
    }

"""
patch("ZalithLauncher/src/main/java/com/movtery/zalithlauncher/ui/screens/content/home/HomeCards.kt", [
    ("    fun systemCards(): List<SystemCard> = buildList {",
     "    fun systemCards(): List<SystemCard> = buildList {\n        add(vexosHeroCard())"),
    ("    private fun debugWarningCard()", HERO + "    private fun debugWarningCard()"),
])

# --- custom VEXOS rail icons ---
ICONS = {
"ic_vexos_home": '<path android:pathData="M3,11 L12,3 L21,11" android:strokeColor="#C3B6FF" android:strokeWidth="2" android:strokeLineCap="round" android:strokeLineJoin="round"/><path android:pathData="M6,10 V20 H18 V10" android:strokeColor="#C3B6FF" android:strokeWidth="2" android:strokeLineCap="round" android:strokeLineJoin="round"/>',
"ic_vexos_versions": '<path android:pathData="M12,3 L21,7.5 L12,12 L3,7.5 Z" android:strokeColor="#C3B6FF" android:strokeWidth="2" android:strokeLineJoin="round"/><path android:pathData="M3,12 L12,16.5 L21,12" android:strokeColor="#C3B6FF" android:strokeWidth="2" android:strokeLineCap="round" android:strokeLineJoin="round"/><path android:pathData="M3,16.5 L12,21 L21,16.5" android:strokeColor="#C3B6FF" android:strokeWidth="2" android:strokeLineCap="round" android:strokeLineJoin="round"/>',
"ic_vexos_settings": '<path android:pathData="M4,8 H20 M4,16 H20" android:strokeColor="#C3B6FF" android:strokeWidth="2" android:strokeLineCap="round"/><path android:pathData="M9,5.5 A2.5,2.5 0 1,0 9,10.5 A2.5,2.5 0 1,0 9,5.5" android:fillColor="#0B0A1A" android:strokeColor="#C3B6FF" android:strokeWidth="2"/><path android:pathData="M15,13.5 A2.5,2.5 0 1,0 15,18.5 A2.5,2.5 0 1,0 15,13.5" android:fillColor="#0B0A1A" android:strokeColor="#C3B6FF" android:strokeWidth="2"/>',
}
for name, body in ICONS.items():
    pathlib.Path("ZalithLauncher/src/main/res/drawable/" + name + ".xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
        '    android:width="24dp" android:height="24dp"\n'
        '    android:viewportWidth="24" android:viewportHeight="24">\n'
        '    ' + body + '\n</vector>\n')
print("custom rail icons written:", len(ICONS))

# --- left navigation rail on the main screen ---
main = pathlib.Path("ZalithLauncher/src/main/java/com/movtery/zalithlauncher/ui/screens/main/MainScreen.kt")
ms = main.read_text()

anchor = "        Column(\n            modifier = Modifier\n                .fillMaxSize()\n        ) {\n            TopBar("
rail = """        Row(
            modifier = Modifier.fillMaxSize()
        ) {
            VexosRail(
                inLauncherScreen = inLauncherScreen,
                inSettingsScreen = mainScreenKey is NestedNavKey.Settings,
                onHome = toMainScreen,
                onVersions = {
                    screenBackStackModel.mainScreen.navigateTo(NormalNavKey.VersionsManager)
                },
                onSettings = {
                    screenBackStackModel.mainScreen.removeAndNavigateTo(
                        removes = screenBackStackModel.clearBeforeNavKeys,
                        screenKey = screenBackStackModel.settingsScreen
                    )
                }
            )
            Column(
                modifier = Modifier
                    .fillMaxSize()
            ) { // VEXOS_RAIL_OPEN
            TopBar("""

if anchor in ms:
    ms = ms.replace(anchor, rail, 1)
    # find the Column's opening brace (the one right before our marker) and its match
    marker = "// VEXOS_RAIL_OPEN"
    mi = ms.index(marker)
    open_idx = ms.rindex("{", 0, mi)
    depth = 0
    close_idx = None
    for i in range(open_idx, len(ms)):
        ch = ms[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                close_idx = i
                break
    if close_idx is not None:
        ms = ms[:close_idx + 1] + "\n        }" + ms[close_idx + 1:]
        print("patched MainScreen rail (balanced)")
    else:
        print("WARN: could not find matching brace")
else:
    print("WARN: MainScreen anchor not found")

RAIL_FUNCS = """

@Composable
private fun VexosRail(
    inLauncherScreen: Boolean,
    inSettingsScreen: Boolean,
    onHome: () -> Unit,
    onVersions: () -> Unit,
    onSettings: () -> Unit
) {
    Column(
        modifier = Modifier
            .fillMaxHeight()
            .width(76.dp)
            .padding(vertical = 10.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(6.dp)
    ) {
        Box(
            modifier = Modifier
                .size(46.dp)
                .clip(MaterialTheme.shapes.large),
            contentAlignment = Alignment.Center
        ) {
            Text(
                text = "V",
                style = MaterialTheme.typography.titleLarge
            )
        }
        Spacer(modifier = Modifier.height(4.dp))
        VexosRailItem(
            label = "Home",
            icon = R.drawable.ic_vexos_home,
            selected = inLauncherScreen,
            onClick = onHome
        )
        VexosRailItem(
            label = "Versions",
            icon = R.drawable.ic_vexos_versions,
            selected = false,
            onClick = onVersions
        )
        VexosRailItem(
            label = "Settings",
            icon = R.drawable.ic_vexos_settings,
            selected = inSettingsScreen,
            onClick = onSettings
        )
    }
}

@Composable
private fun VexosRailItem(
    label: String,
    icon: Int,
    selected: Boolean,
    onClick: () -> Unit
) {
    Column(
        modifier = Modifier
            .clip(MaterialTheme.shapes.large)
            .clickable(onClick = onClick)
            .padding(vertical = 6.dp, horizontal = 10.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(2.dp)
    ) {
        Icon(
            modifier = Modifier.size(22.dp),
            painter = painterResource(icon),
            contentDescription = label
        )
        Text(
            text = label,
            style = MaterialTheme.typography.labelSmall
        )
    }
}
"""
if "private fun VexosRail(" not in ms:
    ms = ms.rstrip() + "\n" + RAIL_FUNCS
main.write_text(ms)

print("VEXOS patches applied")


