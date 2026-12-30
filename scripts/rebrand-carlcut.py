#!/usr/bin/env python3
"""Apply the Carl Cut rebrand cleanly and idempotently on top of upstream jub0t/Concat.

Usage:
    python3 scripts/rebrand-carlcut.py [--repo pentecosthub/carl-cut]

All custom brand assets live in `branding/carlcut/` so upstream merges from
`jub0t/Concat` stay conflict-free. After pulling or merging upstream updates,
re-run this script to re-apply the "Carl Cut" name, custom icon, and in-app
auto-updater repository target.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import shutil
import sys
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
BRAND_DIR = ROOT / "branding" / "carlcut"

APP_NAME = "Carl Cut"
DEFAULT_REPO = "pentecosthub/carl-cut"
ANDROID_APP_ID = "app.carlcut.editor"
WINDOWS_INNO_APP_ID = "{{D4F8A9C2-71B3-4E2A-9B05-C41C07000001}"
WINDOWS_WIX_UPGRADE_CODE = "E5A9B0D3-82C4-4F3B-AC16-D52D18000002"


def replace_exact(path: pathlib.Path, replacements: list[tuple[str, str]], *, optional: bool = False) -> bool:
    if not path.exists():
        if optional:
            return False
        raise FileNotFoundError(f"Expected file not found: {path}")
    original = path.read_text(encoding="utf-8")
    updated = original
    for old, new in replacements:
        if old in updated:
            updated = updated.replace(old, new)
        elif new in updated:
            # Already rebranded on an earlier run (idempotent).
            continue
        elif not optional:
            print(f"warning: pattern not found in {path.relative_to(ROOT)}: {old!r}", file=sys.stderr)
    if updated != original:
        path.write_text(updated, encoding="utf-8")
        print(f"updated {path.relative_to(ROOT)}")
        return True
    return False


def replace_regex(path: pathlib.Path, pattern: str, repl: str, *, flags: int = 0) -> bool:
    if not path.exists():
        return False
    original = path.read_text(encoding="utf-8")
    updated = re.sub(pattern, repl, original, flags=flags)
    if updated != original:
        path.write_text(updated, encoding="utf-8")
        print(f"updated {path.relative_to(ROOT)}")
        return True
    return False


def _extract_ribbon(square_img: Image.Image) -> Image.Image:
    """Key out the matte obsidian background cleanly so the crimson ribbon floats seamlessly."""
    rgba = square_img.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()
    keyed = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    kpx = keyed.load()
    xs: list[int] = []
    ys: list[int] = []
    for y in range(h):
        for x in range(w):
            r, g, b, _ = px[x, y]
            chroma = r - max(g, b)
            if chroma <= 4 and r <= 24:
                kpx[x, y] = (0, 0, 0, 0)
            elif chroma < 24 and r < 48:
                alpha = int(min(255, max(0, (max(chroma - 4, r - 24) / 20.0) * 255)))
                kpx[x, y] = (r, g, b, alpha)
                if alpha > 80:
                    xs.append(x)
                    ys.append(y)
            else:
                kpx[x, y] = (r, g, b, 255)
                xs.append(x)
                ys.append(y)
    return keyed.crop((min(xs), min(ys), max(xs) + 1, max(ys) + 1))


def apply_icons() -> None:
    from PIL import ImageDraw

    square_src = BRAND_DIR / "icon_source_1024.png"
    if not square_src.exists():
        raise FileNotFoundError(f"Missing brand asset: {square_src}")

    square_raw = Image.open(square_src).convert("RGBA")
    bg_hex = "#0C0C0C"
    bg_rgba = (12, 12, 12, 255)
    ribbon = _extract_ribbon(square_raw)

    # Full-bleed square master (1024x1024) with ribbon scaled boldly to 84% width
    full_square = Image.new("RGBA", (1024, 1024), bg_rgba)
    sq_w = int(1024 * 0.84)
    sq_h = int(ribbon.height * (sq_w / ribbon.width))
    sq_ribbon = ribbon.resize((sq_w, sq_h), Image.Resampling.LANCZOS)
    full_square.paste(sq_ribbon, ((1024 - sq_w) // 2, (1024 - sq_h) // 2), sq_ribbon)

    # Rounded desktop master (512x512) with smooth anti-aliased corners
    mask = Image.new("L", (1024, 1024), 0)
    ImageDraw.Draw(mask).rounded_rectangle([(0, 0), (1023, 1023)], radius=int(1024 * 0.225), fill=255)
    rounded_1024 = Image.new("RGBA", (1024, 1024), (0, 0, 0, 0))
    rounded_1024.paste(full_square, (0, 0), mask)
    rounded_512 = rounded_1024.resize((512, 512), Image.Resampling.LANCZOS)

    # Android Adaptive Icon foreground (1080x1080 transparent canvas):
    # Visible launcher viewport is the center 720x720 (66.7% of 1080), so 56% of 1080
    # (~605px) fills 84% of the visible icon button while keeping 8% breathing margin.
    adaptive_fg = Image.new("RGBA", (1080, 1080), (0, 0, 0, 0))
    fg_w = int(1080 * 0.56)
    fg_h = int(ribbon.height * (fg_w / ribbon.width))
    fg_ribbon = ribbon.resize((fg_w, fg_h), Image.Resampling.LANCZOS)
    adaptive_fg.paste(fg_ribbon, ((1080 - fg_w) // 2, (1080 - fg_h) // 2), fg_ribbon)

    # Keep branding/carlcut/ derived masters updated too
    rounded_512.save(BRAND_DIR / "icon_rounded_512.png", "PNG")
    ico_sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    rounded_1024.save(BRAND_DIR / "carlcut.ico", format="ICO", sizes=ico_sizes)

    # 1. Master 512px PNG & desktop icons (16..512px) + Windows .ico
    rounded_512.save(ROOT / "assets" / "concat_logo_512.png", "PNG")
    icons_dir = ROOT / "assets" / "icons"
    icons_dir.mkdir(parents=True, exist_ok=True)
    for size in (16, 32, 64, 128, 256, 512):
        dest = icons_dir / f"concat_logo_{size}.png"
        rounded_1024.resize((size, size), Image.Resampling.LANCZOS).save(dest, "PNG")
    shutil.copyfile(BRAND_DIR / "carlcut.ico", icons_dir / "concat.ico")

    # 2. Windows Store tile icons (preserve exact upstream dimensions)
    store_dir = ROOT / "assets" / "windows" / "store"
    if store_dir.exists():
        for png in sorted(store_dir.glob("*.png")):
            with Image.open(png) as existing:
                w, h = existing.size
            source = rounded_1024 if "altform-unplated" in png.name else full_square
            source.resize((w, h), Image.Resampling.LANCZOS).save(png, "PNG")

    # 3. Android Adaptive Icon (API 26+) + full-bleed legacy launcher mipmaps
    res_dir = ROOT / "android-native" / "app" / "src" / "main" / "res"
    android_legacy = {
        "mipmap-mdpi": 48,
        "mipmap-hdpi": 72,
        "mipmap-xhdpi": 96,
        "mipmap-xxhdpi": 144,
        "mipmap-xxxhdpi": 192,
    }
    android_foreground = {
        "mipmap-mdpi": 108,
        "mipmap-hdpi": 162,
        "mipmap-xhdpi": 216,
        "mipmap-xxhdpi": 324,
        "mipmap-xxxhdpi": 432,
    }
    for folder, size in android_legacy.items():
        dest = res_dir / folder / "ic_launcher.png"
        if dest.parent.exists():
            full_square.resize((size, size), Image.Resampling.LANCZOS).save(dest, "PNG")
    for folder, size in android_foreground.items():
        dest = res_dir / folder / "ic_launcher_foreground.png"
        if dest.parent.exists():
            adaptive_fg.resize((size, size), Image.Resampling.LANCZOS).save(dest, "PNG")

    values_dir = res_dir / "values"
    values_dir.mkdir(parents=True, exist_ok=True)
    (values_dir / "ic_launcher_background.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        "<resources>\n"
        f'    <color name="ic_launcher_background">{bg_hex}</color>\n'
        "</resources>\n",
        encoding="utf-8",
    )

    anydpi_dir = res_dir / "mipmap-anydpi-v26"
    anydpi_dir.mkdir(parents=True, exist_ok=True)
    (anydpi_dir / "ic_launcher.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
        '    <background android:drawable="@color/ic_launcher_background" />\n'
        '    <foreground android:drawable="@mipmap/ic_launcher_foreground" />\n'
        "</adaptive-icon>\n",
        encoding="utf-8",
    )

    print("updated all desktop, Windows Store, and Android adaptive icons from branding/carlcut/")


def apply_en_locale() -> None:
    path = ROOT / "src" / "crates" / "concat" / "locales" / "en.json"
    data = json.loads(path.read_text(encoding="utf-8"))

    # Keys whose user-facing "Concat" app name should read "Carl Cut".
    # Deliberately keep "Concat Hub", "Concat's mirror", "Concat API",
    # "Concat project folder", and "Concat sounds" so upstream services and
    # project-compatibility descriptions stay accurate.
    rebrand_keys = [
        "close.unsavedMessage",
        "monitor.drawnSlowly",
        "phoneEngine.noEngine",
        "phoneEngine.wouldNotStart",
        "phoneEngineFailed.title",
        "phoneExport.savedToMovies",
        "phoneSettings.logSubject",
        "relink.cantFind",
        "settings.concat",
        "settings.couldNotInstall",
        "settings.downloadBlocked",
        "settings.downloadProxy",
        "settings.downloadingVersion",
        "settings.gpuHint",
        "settings.installerOpened",
        "settings.packageOpened",
        "settings.rememberLayoutHint",
        "settings.restartMessage",
        "settings.restartTitle",
        "settings.scaleHint",
        "settings.scaleSetByEnvironment",
        "settings.scaleTooLarge",
        "settings.upToDate",
        "settings.updateAvailable",
        "settings.versionInstalled",
        "start.gpuHung",
        "start.gpuOff",
        "start.noGraphicsDriver",
        "start.safeMode",
        "start.welcome",
        "studio.earlierProject",
        "studio.earlierProjectMany",
        "studio.earlierProjectOne",
        "studio.notAFont",
        "studio.projectOpenElsewhere",
        "studio.removeBackgroundSkipped",
        "studio.smartBrushSkipped",
        "studio.stabilizeSkipped",
        "studio.unreadKept",
        "voiceover.silent",
    ]

    changed = False
    for key in rebrand_keys:
        val = data.get(key)
        if isinstance(val, str) and "Concat" in val:
            new_val = val.replace("Movies/Concat", "Movies/Carl Cut").replace("Concat", APP_NAME)
            if new_val != val:
                data[key] = new_val
                changed = True

    if changed:
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"updated {path.relative_to(ROOT)}")


def apply_desktop_and_android_branding(repo: str, *, skip_workflows: bool = False) -> None:
    repo_url = f"https://github.com/{repo}"

    # Desktop Slint window title
    replace_exact(
        ROOT / "src" / "crates" / "concat" / "ui" / "app.slint",
        [('title: "Concat";', f'title: "{APP_NAME}";')],
    )

    # Desktop startup error dialog & About info
    replace_exact(
        ROOT / "src" / "crates" / "concat" / "src" / "platform.rs",
        [
            ('let mut description = format!("Concat could not start.\\n\\n{error}");', f'let mut description = format!("{APP_NAME} could not start.\\n\\n{{error}}");'),
            ('.set_title("Concat")', f'.set_title("{APP_NAME}")'),
        ],
    )
    replace_exact(
        ROOT / "src" / "crates" / "concat" / "src" / "sysinfo.rs",
        [('format!("Concat {}", env!("CARGO_PKG_VERSION"))', f'format!("{APP_NAME} {{}}", env!("CARGO_PKG_VERSION"))')],
    )

    # Windows .exe file metadata
    replace_exact(
        ROOT / "src" / "crates" / "concat" / "build.rs",
        [
            ('.set("ProductName", "Concat")', f'.set("ProductName", "{APP_NAME}")'),
            ('.set("FileDescription", "Concat")', f'.set("FileDescription", "{APP_NAME}")'),
        ],
    )

    # English UI strings
    apply_en_locale()

    # Android app label, top screen title ("Carl Cut"), About screen, and unique applicationId
    replace_exact(
        ROOT / "android-native" / "app" / "src" / "main" / "AndroidManifest.xml",
        [('android:label="Concat"', f'android:label="{APP_NAME}"')],
    )
    replace_exact(
        ROOT / "android-native" / "app" / "src" / "main" / "java" / "app" / "concat" / "editor" / "ui" / "projects" / "ProjectsScreen.kt",
        [('Text("Concat",', f'Text("{APP_NAME}",')],
    )
    replace_exact(
        ROOT / "android-native" / "app" / "src" / "main" / "java" / "app" / "concat" / "editor" / "ui" / "settings" / "SettingsScreen.kt",
        [
            ('"Concat ${BuildConfig.VERSION_NAME}', f'"{APP_NAME} ${{BuildConfig.VERSION_NAME}}'),
            ('ClipData.newPlainText("Concat",', f'ClipData.newPlainText("{APP_NAME}",'),
        ],
    )
    replace_exact(
        ROOT / "android-native" / "app" / "build.gradle.kts",
        [('applicationId = "app.concat.editor"', f'applicationId = "{ANDROID_APP_ID}"')],
    )
    replace_exact(
        ROOT / "scripts" / "ci" / "smoke-android.sh",
        [("package=app.concat.editor", f"package={ANDROID_APP_ID}")],
        optional=True,
    )

    # Windows Inno Setup installer (.exe)
    replace_exact(
        ROOT / "assets" / "windows" / "concat.iss",
        [
            ("AppId={{7B1E5C3A-3B9E-4F0B-9C6D-2F1D0C0A0C47}", f"AppId={WINDOWS_INNO_APP_ID}"),
            ("AppName=Concat", f"AppName={APP_NAME}"),
            ("AppVerName=Concat {#Version}", f"AppVerName={APP_NAME} {{#Version}}"),
            ("AppPublisher=Concat contributors", f"AppPublisher={APP_NAME}"),
            ("AppPublisherURL=https://github.com/jub0t/Concat", f"AppPublisherURL={repo_url}"),
            ("AppSupportURL=https://github.com/jub0t/Concat/issues", f"AppSupportURL={repo_url}/issues"),
            ("AppUpdatesURL=https://github.com/jub0t/Concat/releases", f"AppUpdatesURL={repo_url}/releases"),
            (r"DefaultDirName={autopf}\Concat", rf"DefaultDirName={{autopf}}\{APP_NAME}"),
            ("DefaultGroupName=Concat", f"DefaultGroupName={APP_NAME}"),
            ("UninstallDisplayName=Concat", f"UninstallDisplayName={APP_NAME}"),
            (r'Name: "{autoprograms}\Concat";', rf'Name: "{{autoprograms}}\{APP_NAME}";'),
            (r'Name: "{autoprograms}\Concat (safe graphics)";', rf'Name: "{{autoprograms}}\{APP_NAME} (safe graphics)";'),
            (r'Name: "{autodesktop}\Concat";', rf'Name: "{{autodesktop}}\{APP_NAME}";'),
            ("{cm:LaunchProgram,Concat}", f"{{cm:LaunchProgram,{APP_NAME}}}"),
        ],
    )

    # Windows WiX installer (.msi)
    replace_exact(
        ROOT / "assets" / "windows" / "concat.wxs",
        [
            ('<Package Name="Concat"', f'<Package Name="{APP_NAME}"'),
            ('Manufacturer="Concat contributors"', f'Manufacturer="{APP_NAME}"'),
            ('UpgradeCode="6C4D5D8E-9B2A-4F3B-8E1C-5A7D2B9F0C11"', f'UpgradeCode="{WINDOWS_WIX_UPGRADE_CODE}"'),
            ('DowngradeErrorMessage="A newer version of Concat is already installed."', f'DowngradeErrorMessage="A newer version of {APP_NAME} is already installed."'),
            ('Value="https://github.com/jub0t/Concat"', f'Value="{repo_url}"'),
            ('<Directory Id="INSTALLFOLDER" Name="Concat" />', f'<Directory Id="INSTALLFOLDER" Name="{APP_NAME}" />'),
            ('<Directory Id="ShortcutFolder" Name="Concat" />', f'<Directory Id="ShortcutFolder" Name="{APP_NAME}" />'),
            ('<Feature Id="Main" Title="Concat" Level="1">', f'<Feature Id="Main" Title="{APP_NAME}" Level="1">'),
            ('Name="Concat"', f'Name="{APP_NAME}"'),
            ('Name="Concat (safe graphics)"', f'Name="{APP_NAME} (safe graphics)"'),
            ('Description="Concat, drawn in software"', f'Description="{APP_NAME}, drawn in software"'),
            (r'Key="Software\Concat"', rf'Key="Software\{APP_NAME}"'),
        ],
    )

    if not skip_workflows:
        # macOS .app display name & Linux .desktop Name inside build-app.yml
        replace_exact(
            ROOT / ".github" / "workflows" / "build-app.yml",
            [
                ("<key>CFBundleName</key><string>Concat</string>", f"<key>CFBundleName</key><string>{APP_NAME}</string>"),
                ("<key>CFBundleDisplayName</key><string>Concat</string>", f"<key>CFBundleDisplayName</key><string>{APP_NAME}</string>"),
                ("<key>CFBundleIdentifier</key><string>app.concat.editor</string>", f"<key>CFBundleIdentifier</key><string>{ANDROID_APP_ID}</string>"),
                ("Name=Concat\n", f"Name={APP_NAME}\n"),
            ],
        )


def apply_updater_and_manifest(repo: str) -> None:
    # 1. Built-in desktop auto-updater -> read releases & manifest.json from your fork
    updates_rs = ROOT / "src" / "crates" / "concat-host" / "src" / "updates.rs"
    replace_regex(
        updates_rs,
        r'pub const REPO: &str = "[^"]+";',
        f'pub const REPO: &str = "{repo}";',
    )
    replace_regex(
        updates_rs,
        r'const RELEASES_URL: &str = "https://api\.github\.com/repos/[^"]+/releases\?per_page=100";',
        f'const RELEASES_URL: &str = "https://api.github.com/repos/{repo}/releases?per_page=100";',
    )
    replace_regex(
        updates_rs,
        r'"https://github\.com/[^"]+/releases/download/v0\.2\.6/manifest\.json"',
        f'"https://github.com/{repo}/releases/download/v0.2.6/manifest.json"',
    )

    # 2. Release manifest generator -> keep AI model mirror on jub0t/Concat,
    #    point app binary download URLs to your Carl Cut fork's GitHub Releases.
    models_py = ROOT / "scripts" / "models.py"
    text = models_py.read_text(encoding="utf-8")
    updated = text

    if "BINARY_REPO =" not in updated:
        updated = updated.replace(
            'REPO = "jub0t/Concat"\n',
            f'REPO = "jub0t/Concat"\nBINARY_REPO = "{repo}"\n',
            1,
        )
    else:
        updated = re.sub(
            r'BINARY_REPO = "[^"]+"',
            f'BINARY_REPO = "{repo}"',
            updated,
        )

    if "def binary_asset_url(" not in updated:
        updated = updated.replace(
            'def asset_url(release: str, file: str) -> str:\n    return f"https://github.com/{REPO}/releases/download/{release}/{file}"\n',
            (
                'def asset_url(release: str, file: str) -> str:\n'
                '    return f"https://github.com/{REPO}/releases/download/{release}/{file}"\n\n\n'
                'def binary_asset_url(release: str, file: str) -> str:\n'
                '    return f"https://github.com/{BINARY_REPO}/releases/download/{release}/{file}"\n'
            ),
            1,
        )

    updated = updated.replace(
        '"url": asset_url(tag, file),',
        '"url": binary_asset_url(tag, file),',
    )
    updated = updated.replace('"product": "Concat",', f'"product": "{APP_NAME}",')

    if updated != text:
        models_py.write_text(updated, encoding="utf-8")
        print(f"updated {models_py.relative_to(ROOT)}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo",
        default=DEFAULT_REPO,
        help=f"GitHub owner/repo for Carl Cut releases & in-app updates (default: {DEFAULT_REPO})",
    )
    parser.add_argument(
        "--skip-workflows",
        action="store_true",
        help="Skip editing .github/workflows/* (for automated GITHUB_TOKEN sync runs)",
    )
    args = parser.parse_args()

    apply_icons()
    apply_desktop_and_android_branding(args.repo, skip_workflows=args.skip_workflows)
    apply_updater_and_manifest(args.repo)
    print(f"\nCarl Cut rebrand complete (updater repo: {args.repo}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
