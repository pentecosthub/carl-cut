# Carl Cut — Project Handoff

## 1. Project Overview & Current Status

**Goal:** Personally branded fork of [jub0t/Concat](https://github.com/jub0t/concat) named **Carl Cut** (two words), using your custom folded crimson-ribbon icon on matte obsidian black, with **automatic cloud builds and in-app updates** whenever upstream `jub0t/Concat` ships new updates.

### Current Status (Completed!)
- **GitHub Repository live:** [pentecosthub/carl-cut](https://github.com/pentecosthub/carl-cut) (public fork of `jub0t/concat` — free GitHub Actions cloud builds + unauthenticated in-app auto-updates).
- **Custom Icon applied everywhere:** Your chosen folded crimson-ribbon icon (`branding/carlcut/`) has been converted and applied to:
  - Desktop rounded PNGs (`assets/concat_logo_512.png`, `assets/icons/concat_logo_{16..512}.png`)
  - Multi-resolution Windows icon (`assets/icons/concat.ico`: 16, 24, 32, 48, 64, 128, 256 px)
  - Windows Store tiles (`assets/windows/store/*.png`)
  - Android launcher mipmaps (`android-native/app/src/main/res/mipmap-*/ic_launcher.png`)
- **Renamed to `Carl Cut` (two words) everywhere user-facing:**
  - Desktop window title (`src/crates/concat/ui/app.slint`), Start screen (`Welcome to Carl Cut`), Settings/About/Update prompts (`src/crates/concat/locales/en.json`), Windows `.exe` Properties (`src/crates/concat/build.rs`), Windows Inno Setup & WiX installers (`assets/windows/concat.iss`, `concat.wxs`), macOS `.app` (`CFBundleName` / `CFBundleDisplayName`), and Linux `.desktop`.
  - Android app label (`AndroidManifest.xml`), top Projects screen header (`ProjectsScreen.kt`: `Text("Carl Cut", ...)`), About details (`SettingsScreen.kt`), and unique `applicationId = "app.carlcut.editor"` (so Carl Cut installs independently of Concat).
- **In-App Auto-Updater wired to your fork:**
  - `src/crates/concat-host/src/updates.rs` now checks `pentecosthub/carl-cut` Releases (`manifest.json`).
  - `scripts/models.py` points app installer URLs to `pentecosthub/carl-cut` while keeping multi-GB AI model downloads (`models-v1`) on upstream `jub0t/Concat`.
- **Conflict-Free Rebrand + Automated Cloud Sync & Release:**
  - `scripts/rebrand-carlcut.py` reapplies all icons, names, and updater settings idempotently after any upstream sync.
  - `.github/workflows/carlcut-sync-release.yml` checks `jub0t/Concat` daily (or on manual click), merges upstream changes, re-runs `scripts/rebrand-carlcut.py`, builds Windows/macOS/Linux/Android installers in the cloud, and publishes a live GitHub Release with `manifest.json`.

---

## 2. Architecture & File Map

### Tech Stack
- **Desktop App:** Rust (edition `2024`, pinned toolchain `1.95.0` in `src/rust-toolchain.toml`) + **Slint** UI (`src/crates/concat/ui/`) + **FFmpeg 7+** + **wgpu/WGSL** shaders + local ONNX/AI models.
- **Android App:** Kotlin + Jetpack Compose (`android-native/`) calling the shared Rust engine via UniFFI (`src/crates/concat-mobile`).
- **Cloud Builds & Auto-Updates:** GitHub Actions (`.github/workflows/carlcut-sync-release.yml` calling `build-app.yml` and `mobile.yml`).

### Key Carl Cut Files
```text
.
├── HANDOFF.md                                  # This handoff document
├── branding/carlcut/
│   ├── icon_source_1024.png                    # Full-bleed 1024x1024 master icon
│   ├── icon_rounded_512.png                    # 512x512 rounded-corner desktop/Android icon
│   └── carlcut.ico                             # Multi-resolution Windows .ico
├── scripts/
│   ├── rebrand-carlcut.py                      # Idempotent Carl Cut rebrand script
│   ├── models.py                               # Generates manifest.json (Carl Cut binaries + upstream models)
│   └── locales.py                              # Locale inventory validator
├── .github/workflows/
│   ├── carlcut-sync-release.yml                # Daily + manual upstream sync, cloud build & Release publisher
│   ├── build-app.yml                           # Windows (.exe/.msi), macOS (.dmg), Linux (.AppImage/.deb/.rpm)
│   └── mobile.yml                              # Android (.apk)
├── src/crates/
│   ├── concat/ui/app.slint                     # Window title ("Carl Cut") & embedded icon
│   ├── concat/build.rs                         # Windows .exe icon & ProductName ("Carl Cut")
│   ├── concat/locales/en.json                  # English UI copy ("Welcome to Carl Cut", etc.)
│   └── concat-host/src/updates.rs              # In-app updater pointing at pentecosthub/carl-cut
├── assets/windows/
│   ├── concat.iss                              # Inno Setup installer (Carl Cut shortcuts & unique AppId)
│   └── concat.wxs                              # WiX MSI installer (Carl Cut & unique UpgradeCode)
└── android-native/app/
    ├── build.gradle.kts                        # applicationId = "app.carlcut.editor"
    └── src/main/
        ├── AndroidManifest.xml                 # android:label="Carl Cut"
        └── java/app/concat/editor/ui/projects/ProjectsScreen.kt  # Top "Carl Cut" header
```

---

## 3. Pending Tasks & Next Steps

1. **Download your first cloud-built Carl Cut installer:**
   - Visit [pentecosthub/carl-cut/actions](https://github.com/pentecosthub/carl-cut/actions) (or wait ~20–40 min for the initial cloud build to finish), then grab the installer from [pentecosthub/carl-cut/releases](https://github.com/pentecosthub/carl-cut/releases):
     - **Windows:** `Concat-<version>-windows-x86_64-setup.exe` (installs as **Carl Cut** with your custom icon).
     - **Android:** `Concat-<version>-android-arm64.apk`.
     - **macOS:** `Concat-<version>-macos-arm64.dmg` (or `x86_64`).
2. **Enable GitHub Actions on your fork (if GitHub paused workflows on fork creation):**
   - Open `https://github.com/pentecosthub/carl-cut/actions` and click **"I understand my workflows, go ahead and enable them"** if prompted, then run **Carl Cut — Sync Upstream & Cloud Release** (with `force_build: true` if needed for the first release).
3. **Future updates (zero effort):**
   - Every day at `08:00 UTC`, GitHub Actions checks `jub0t/Concat` for new releases, automatically rebrands and rebuilds **Carl Cut**, and publishes a new Release.
   - Inside **Carl Cut** on desktop, go to **Settings → Version → Check for updates** to upgrade in one click.
   - On Android, either download the latest `.apk` from Releases or add `https://github.com/pentecosthub/carl-cut` to **Obtainium** for one-tap APK updates.

---

## 4. Environment & Run Commands

### Using Your Local Google Drive Export (`G:\My Drive\Projects\CarlCut`)
Extract the self-contained archive in PowerShell:
```powershell
Expand-Archive -Path "G:\My Drive\Projects\CarlCut\CarlCut-source.zip" -DestinationPath "G:\My Drive\Projects\CarlCut\repo" -Force
```
*(Tip: For Rust builds on Windows, set `$env:CARGO_TARGET_DIR = "C:\cargo-target\carlcut"` or clone `https://github.com/pentecosthub/carl-cut.git` into `C:\Dev\carl-cut` so multi-GB Rust `target\` artifacts stay off Google Drive sync.)*

### Re-applying Carl Cut Branding Locally (after manual upstream pull)
```powershell
python3 scripts/rebrand-carlcut.py
python3 scripts/locales.py --check
python3 scripts/models.py --check
```

### Local Desktop Build Prerequisites (Windows)
1. **Rust `1.95.0`** via [rustup](https://rustup.rs/) (`src/rust-toolchain.toml`).
2. **Visual Studio Build Tools (C++ workload)** (provides MSVC linker + `rc.exe`).
3. **CMake** on `PATH`.
4. **FFmpeg 7+ shared build** from [BtbN/FFmpeg-Builds](https://github.com/BtbN/FFmpeg-Builds/releases):
   ```powershell
   $env:FFMPEG_DIR = "C:\ffmpeg"
   $env:PATH = "C:\ffmpeg\bin;$env:PATH"
   ```

### Build, Run & Test Locally
```powershell
cd src
cargo run -p concat                    # Dev build & run
cargo build --profile app -p concat    # Optimized release binary
cargo test                             # Run test suite
```
