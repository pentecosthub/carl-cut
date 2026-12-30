# Carl Cut — Project Handoff

## 1. Project Overview & Current Status

**Carl Cut** is a personally rebranded **Android** fork of [jub0t/Concat](https://github.com/jub0t/concat) (the free, open-source, offline-first CapCut alternative, licensed under AGPL-3.0-or-later).

- **GitHub Repository (Source of Truth):** https://github.com/pentecosthub/carl-cut
- **APK Releases (Direct Download & Obtainium):** https://github.com/pentecosthub/carl-cut/releases
- **Cloud Build Workflows (GitHub Actions):** https://github.com/pentecosthub/carl-cut/actions
- **Upstream Source:** https://github.com/jub0t/concat
- **Obsidian Docs Location:** `G:\My Drive\Obsidian\Technology\13 Apps\Carl Cut` *(markdown docs only — all source code, icon assets, and APK releases live on GitHub)*

### What Was Built & Verified
- **App Name:** Renamed everywhere user-facing to **`Carl Cut`** (two words):
  - Android launcher label (`android-native/app/src/main/AndroidManifest.xml`)
  - Android top Projects screen header (`ProjectsScreen.kt`: `Text("Carl Cut", ...)`)
  - Android Settings / About details (`SettingsScreen.kt`)
  - Unique Android Package ID: `app.carlcut.editor` (installs cleanly alongside or independently of Concat)
  - Desktop/localization strings also kept in sync via `scripts/rebrand-carlcut.py`
- **App Icon:** Replaced with your chosen folded two-tone crimson-ribbon icon on matte obsidian black (`branding/carlcut/`), converted cleanly to all Android `mipmap-{mdpi,hdpi,xhdpi,xxhdpi,xxxhdpi}/ic_launcher.png` sizes (plus desktop PNG/ICO assets).
- **Verified on Android:** Built and passed GitHub Actions Android emulator smoke tests on both **Android API 30** and **Android API 35** (boot + real video export verified), and installed on your phone.

---

## 2. How Automatic Updates Work

### Upstream Sync & Cloud APK Build (Automatic)
- Workflow: `.github/workflows/carlcut-sync-release.yml`
- **Schedule:** Runs automatically every day at **08:00 UTC** (and can be triggered manually anytime from **GitHub → Actions → Carl Cut — Sync Upstream & Android Release → Run workflow**).
- **What it does automatically:**
  1. Checks `jub0t/Concat` for the latest release tag (or `main` when manually chosen).
  2. Skips building if `pentecosthub/carl-cut` already has a published release for that version (zero wasted runs).
  3. Pulls the fresh upstream code cleanly while preserving `branding/carlcut/`, `scripts/rebrand-carlcut.py`, `.github/workflows/`, and `HANDOFF.md`.
  4. Runs `python3 scripts/rebrand-carlcut.py --repo pentecosthub/carl-cut --skip-workflows` to idempotently re-apply the **Carl Cut** name, package ID, and folded crimson icon.
  5. Builds the `arm64` Android APK in the cloud via `.github/workflows/mobile.yml` (including API 30 & API 35 emulator smoke tests) and publishes **`CarlCut-<version>-android-arm64.apk`** + `SHA256SUMS` as a live GitHub Release.

### Updating on Your Phone
- **Recommended (Obtainium):** Add `https://github.com/pentecosthub/carl-cut` as an app source in **Obtainium** — it will detect every new `CarlCut-*-android-arm64.apk` release automatically.
- **Manual:** Open https://github.com/pentecosthub/carl-cut/releases on your phone and tap the latest `CarlCut-*-android-arm64.apk`.
- **Optional — In-place upgrades without uninstalling:** By default, each cloud build signs with a fresh ephemeral key (so Android asks you to uninstall before installing a newer version). To enable seamless in-place upgrades over existing installs, generate a keystore once and save two secrets in `pentecosthub/carl-cut` → **Settings → Secrets and variables → Actions**:
  - `ANDROID_KEYSTORE` — base64-encoded `.jks` keystore file
  - `ANDROID_KEYSTORE_PASSWORD` — keystore password
  *(Optional: `ANDROID_KEY_ALIAS` and `ANDROID_KEY_PASSWORD` if different from the default alias/keystore password.)*

---

## 3. Architecture & File Map (On GitHub)

### Tech Stack
- **Android UI:** Kotlin + Jetpack Compose (`android-native/`)
- **Video/AI Engine:** Shared Rust engine (pinned Rust `1.95.0`, FFmpeg, WGSL GPU renderer, local ONNX/Whisper/Kokoro AI models) bridged to Kotlin via UniFFI (`src/crates/concat-mobile`)
- **AI Models:** Downloaded on demand inside the app directly from upstream `jub0t/Concat`'s `models-v1` mirror & Hugging Face (no large model files stored in your fork)

### Key Carl Cut Files in `pentecosthub/carl-cut`
```text
pentecosthub/carl-cut/
├── HANDOFF.md                                  # Technical handoff (mirrored in Obsidian)
├── branding/carlcut/
│   ├── icon_source_1024.png                    # Full-bleed 1024x1024 master icon
│   ├── icon_rounded_512.png                    # 512x512 rounded-corner icon
│   └── carlcut.ico                             # Multi-resolution Windows .ico
├── scripts/
│   └── rebrand-carlcut.py                      # Conflict-free idempotent rebrand script
├── .github/workflows/
│   ├── carlcut-sync-release.yml                # Daily + manual upstream sync & Android APK release
│   └── mobile.yml                              # Android Rust + Gradle APK build & emulator smoke tests
├── android-native/app/
│   ├── build.gradle.kts                        # applicationId = "app.carlcut.editor"
│   └── src/main/
│       ├── AndroidManifest.xml                 # android:label="Carl Cut"
│       ├── res/mipmap-*/ic_launcher.png        # Carl Cut launcher icons
│       └── java/app/concat/editor/ui/
│           ├── projects/ProjectsScreen.kt      # Top "Carl Cut" header
│           └── settings/SettingsScreen.kt      # About screen ("Carl Cut ...")
└── scripts/ci/smoke-android.sh                 # Updated to test package=app.carlcut.editor
```

---

## 4. Local Development & Manual Commands (If Ever Needed)

Because GitHub Actions handles all Android APK builds in the cloud, you don't need to compile locally. If you ever want to clone and edit locally:

```powershell
# Clone your fork locally (keep outside Google Drive so Rust/Gradle build artifacts don't sync)
git clone https://github.com/pentecosthub/carl-cut.git C:\Dev\carl-cut
cd C:\Dev\carl-cut

# Re-apply Carl Cut branding after editing branding/carlcut/ or pulling upstream manually
python3 scripts/rebrand-carlcut.py
python3 scripts/locales.py --check
python3 scripts/models.py --check

# Trigger a fresh cloud Android build manually from CLI (requires gh CLI)
gh workflow run carlcut-sync-release.yml -R pentecosthub/carl-cut --ref main -f source=latest-release -f force_build=true
```
