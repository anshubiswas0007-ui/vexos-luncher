#!/usr/bin/env python3
"""VEXOS LAUNCHER - patch script part 2 (rail, logo, home cards)."""
import os
import pathlib
import shutil

print("VEXOS: part 2 started")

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
    c = []
    if ws:
        c.append(pathlib.Path(ws) / name)
    c += [pathlib.Path("..") / name, pathlib.Path(name)]
    for x in c:
        if x.is_file():
            return x
    return None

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
        '                    )\n'
        '                }\n'
        '            )\n'
        '            Column(\n'
        '                modifier = Modifier\n'
        '                    .fillMaxSize()\n'
        '            ) { // VEXOS_RAIL_OPEN\n'
        '            TopBar('
    )

    if anchor in ms:
        ms = ms.replace(anchor, rail_open, 1)

        # close the inner Column, then the Row, then the gradient Box
        mi = ms.index("// VEXOS_RAIL_OPEN")
        oi = ms.rindex("{", 0, mi)
        depth, ci = 0, None
        for i in range(oi, len(ms)):
            if ms[i] == "{":
                depth += 1
            elif ms[i] == "}":
                depth -= 1
                if depth == 0:
                    ci = i
                    break
        if ci is not None:
            ms = ms[:ci + 1] + "\n        }\n        }" + ms[ci + 1:]
            print("VEXOS: main screen rail patched")
        else:
            print("VEXOS: WARN rail brace not matched")
    else:
        print("VEXOS: WARN main screen anchor not found")

    rail_functions = '''

@Composable
private fun VexosRail(
    inLauncherScreen: Boolean,
    inSettingsScreen: Boolean,
    onHome: () -> Unit,
    onVersions: () -> Unit,
    onAccount: () -> Unit,
    onSettings: () -> Unit
) {
    Column(
        modifier = Modifier
            .fillMaxHeight()
            .width(82.dp)
            .padding(vertical = 10.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(4.dp)
    ) {
        Box(
            modifier = Modifier
                .size(48.dp)
                .clip(MaterialTheme.shapes.large),
            contentAlignment = Alignment.Center
        ) {
            Text(text = "V", style = MaterialTheme.typography.titleLarge)
        }
        Spacer(modifier = Modifier.height(6.dp))
        VexosRailItem("Home", R.drawable.ic_vexos_home, inLauncherScreen, onHome)
        VexosRailItem("Versions", R.drawable.ic_vexos_versions, false, onVersions)
        VexosRailItem("Account", R.drawable.ic_vexos_account, false, onAccount)
        VexosRailItem("Settings", R.drawable.ic_vexos_settings, inSettingsScreen, onSettings)
        Spacer(modifier = Modifier.weight(1f))
        Text(text = "VEXOS", style = MaterialTheme.typography.titleSmall)
        Text(text = "Launch Beyond Limits", style = MaterialTheme.typography.labelSmall)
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
            .padding(vertical = 6.dp, horizontal = 6.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(2.dp)
    ) {
        Icon(
            modifier = Modifier.size(22.dp),
            painter = painterResource(icon),
            contentDescription = label
        )
        Text(text = label, style = MaterialTheme.typography.labelSmall)
    }
}
'''
    if "private fun VexosRail(" not in ms:
        ms = ms.rstrip() + "\n" + rail_functions
        print("VEXOS: rail composables appended")

    main.write_text(ms)

print("VEXOS: patching finished")
