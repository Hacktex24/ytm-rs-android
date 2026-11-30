"""Prepare a first Android compilation of the COMPLETE upstream source tree.
Run with the path to an exact checkout of the upstream revision. No mock UI.
This is a work-in-progress compile target, not a supported release.
"""
from pathlib import Path
import sys
root = Path(sys.argv[1])
def change(s, before, after):
    if s.count(before) != 1:
        raise RuntimeError(f"Unexpected upstream source: {before[:100]}")
    return s.replace(before, after, 1)
cargo = root / "Cargo.toml"
s = cargo.read_text()
s = change(s, 'edition = "2024"\n', 'edition = "2024"\nautobins = false\n')
s = change(s, '[dependencies]\n', '[lib]\npath = "src/main.rs"\ncrate-type = ["cdylib"]\n\n[dependencies]\n')
s = change(s, '"persistence", "wayland", "x11"]', '"persistence", "android-native-activity"]')
# eframe 0.37 requires GameActivity for AccessKit on Android; retain NativeActivity.
s = change(s, '"clipboard", "accesskit", "persistence"', '"clipboard", "persistence"')
s += """
[target.'cfg(target_os = "android")'.dependencies]
winit = { version = "0.30", default-features = false, features = ["android-native-activity"] }
android_logger = "0.15"
# Android has no pre-generated bindings in rquickjs-sys 0.14.0.
rquickjs = { version = "0.14.0", features = ["bindgen"] }
openssl = { version = "0.10", features = ["vendored"] }

[package.metadata.android]
package = "com.hacktex.ytmrs.port"
apk_name = "ytm-rs-android-port"
build_targets = ["aarch64-linux-android"]
resources = "android-res"

[package.metadata.android.sdk]
min_sdk_version = 26
target_sdk_version = 35

[[package.metadata.android.uses_permission]]
name = "android.permission.INTERNET"

[package.metadata.android.application]
label = "YTM Rust"
icon = "@mipmap/ic_launcher"
theme = "@android:style/Theme.DeviceDefault.NoActionBar"
"""
# Desktop tray-icon depends on muda, which has no Android platform backend.
s = change(s, 'tray-icon = "0.26.1"\n', '')
s += '\n[target.\'cfg(not(target_os = "android"))\'.dependencies]\ntray-icon = "0.26.1"\n'
# rfd's desktop file picker has no Android backend.
s = change(s, 'rfd = "0.17.2"\n', '')
s += '\n[target.\'cfg(any(target_os = "windows", target_os = "linux", target_os = "macos"))\'.dependencies]\nrfd = "0.17.2"\n'
cargo.write_text(s)
main = root / "src/main.rs"
s = main.read_text()
s = change(s, 'fn main() -> eframe::Result {', '''static ANDROID_DATA_DIR: OnceLock<std::path::PathBuf> = OnceLock::new();

#[cfg(target_os = "android")]
#[unsafe(no_mangle)]
fn android_main(app: winit::platform::android::activity::AndroidApp) {
    android_logger::init_once(android_logger::Config::default().with_max_level(log::LevelFilter::Info));
    let Some(path) = app.internal_data_path() else {
        log::error!("Android private data directory unavailable");
        return;
    };
    let _ = ANDROID_DATA_DIR.set(path);
    if let Err(err) = run_android(app) {
        log::error!("YTM upstream Android startup: {err}");
    }
}

#[cfg(target_os = "android")]
fn run_android(app: winit::platform::android::activity::AndroidApp) -> eframe::Result {''')
# Keep the actual upstream UI, theme, backend, and audio creation in this function.
# Desktop process hand-off is not part of Android lifecycle.
start = s.index("    // The updater's helper")
end = s.index("    stream::init_dev_hooks();", start)
s = s[:start] + s[end:]
s = change(s, 'let background = std::env::var_os("YTM_BACKGROUND").is_some();', 'let background = false;')
s = change(s, '.with_inner_size(DEFAULT_SIZE)\n        .with_min_inner_size(MIN_SIZE)', '.with_inner_size([400.0, 760.0])')
s = change(s, 'let options = eframe::NativeOptions {\n        viewport,', 'let options = eframe::NativeOptions {\n        android_app: Some(app),\n        viewport,')
s = change(s, 'pub fn data_dir() -> std::path::PathBuf {\n', 'pub fn data_dir() -> std::path::PathBuf {\n    if let Some(dir) = ANDROID_DATA_DIR.get() { return dir.clone(); }\n')
# Avoid launching desktop executable processes on renderer failure.
start = s.index("    if let Err(error) = &run {")
end = s.index("\n    run\n}", start)
s = s[:start] + s[end:]
s = change(s, 'mod tray;', '#[cfg(not(target_os = "android"))]\nmod tray;\n#[cfg(target_os = "android")]\n#[path = "android_tray.rs"]\nmod tray;')
main.write_text(s)
# Android does not have a desktop tray. Return an explicit unsupported error
# so upstream never hides its window behind a nonexistent icon.
(root / "src/android_tray.rs").write_text("""//! Android platform adapter: desktop notification-area icons do not exist.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Cmd { Click, Toggle, PlayPause, Next, Prev, Recognize, Quit }
#[derive(Debug)]
pub struct Unsupported(pub String);
impl std::fmt::Display for Unsupported {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str(&self.0)
    }
}
impl std::error::Error for Unsupported {}
pub struct Tray;
impl Tray {
    pub fn new(_icon: &crate::appicon::Variant, _wake: impl Fn() + Send + Sync + Clone + 'static) -> anyhow::Result<Self> {
        Err(Unsupported("Desktop tray is unavailable on Android; native media controls are not implemented yet.".to_owned()).into())
    }
    pub fn set_shown(&mut self, _shown: bool) {}
    pub fn set_now(&mut self, _song: Option<(&str, &str)>, _playing: bool) {}
}
pub fn take() -> Vec<Cmd> { Vec::new() }
pub fn double_click_time() -> std::time::Duration { std::time::Duration::from_millis(500) }
""")
ui = root / "src/ui/mod.rs"
s = ui.read_text()
s = change(s, 'close_to_tray: get("close_to_tray").is_some_and(|v| v == "1"),', 'close_to_tray: !cfg!(target_os = "android") && get("close_to_tray").is_some_and(|v| v == "1"),')
ui.write_text(s)
pages = root / "src/ui/pages.rs"
s = pages.read_text()
s = change(s, 'toggle(ui, &mut app.close_to_tray, tr!("settings-close-to-tray"));', 'ui.add_enabled_ui(!cfg!(target_os = "android"), |ui| { toggle(ui, &mut app.close_to_tray, tr!("settings-close-to-tray")); });')
pages.write_text(s)
# Keep the original library/download UI. Android uses private app storage until
# a Storage Access Framework bridge is implemented. Explicitly disable only the
# unavailable file-picker actions; never pretend that a file was selected.
account = root / "src/ui/account.rs"
s = account.read_text()
s = change(s, '    pub(super) fn pick_uploads(&self, ctx: &egui::Context) {', '    #[cfg(not(target_os = "android"))]\n    pub(super) fn pick_uploads(&self, ctx: &egui::Context) {')
s = change(s, '    pub(super) fn pick_cover(&self, ctx: &egui::Context, playlist: String) {', '    #[cfg(not(target_os = "android"))]\n    pub(super) fn pick_cover(&self, ctx: &egui::Context, playlist: String) {')
account.write_text(s)
downloads = root / "src/downloads.rs"
s = downloads.read_text()
s = change(s, 'pub fn default_folder() -> PathBuf {', '#[cfg(target_os = "android")]\npub fn default_folder() -> PathBuf { crate::data_dir().join("music") }\n\n#[cfg(not(target_os = "android"))]\npub fn default_folder() -> PathBuf {')
s = change(s, 'pub fn pick_folder(ctx: &egui::Context) {', '#[cfg(not(target_os = "android"))]\npub fn pick_folder(ctx: &egui::Context) {')
s = change(s, 'st.folder = if folder.is_empty() { default_folder() } else { PathBuf::from(folder) };', 'st.folder = if cfg!(target_os = "android") || folder.is_empty() { default_folder() } else { PathBuf::from(folder) };')
# Prevent desktop xdg-open subprocess calls on Android.
s = s.replace('#[cfg(all(unix, not(target_os = "macos")))]', '#[cfg(all(unix, not(any(target_os = "macos", target_os = "android"))))]')
downloads.write_text(s)
pages = root / "src/ui/pages.rs"
s = pages.read_text()
s = change(s, '                if pill(ui, crate::tr!("nav-upload-music"), Some(icon::UPLOAD), true).clicked() {', '                #[cfg(target_os = "android")]\n                ui.label("Android: file import not available yet");\n                #[cfg(not(target_os = "android"))]\n                if pill(ui, crate::tr!("nav-upload-music"), Some(icon::UPLOAD), true).clicked() {')
s = change(s, '            if pill(ui, tr!("settings-change"), None, false).clicked() {\n                crate::downloads::pick_folder(ui.ctx());', '            #[cfg(target_os = "android")]\n            ui.label("Android: private app storage");\n            #[cfg(not(target_os = "android"))]\n            if pill(ui, tr!("settings-change"), None, false).clicked() {\n                crate::downloads::pick_folder(ui.ctx());')
s = change(s, '            if pill(ui, tr!("settings-open"), Some(icon::FOLDER_OPEN), false).clicked() {\n                crate::downloads::open_folder();', '            #[cfg(not(target_os = "android"))]\n            if pill(ui, tr!("settings-open"), Some(icon::FOLDER_OPEN), false).clicked() {\n                crate::downloads::open_folder();')
s = change(s, '                if pill(ui, crate::tr!("nav-open-folder"), Some(icon::FOLDER_OPEN), false).clicked() {\n                    crate::downloads::open_folder();', '                #[cfg(not(target_os = "android"))]\n                if pill(ui, crate::tr!("nav-open-folder"), Some(icon::FOLDER_OPEN), false).clicked() {\n                    crate::downloads::open_folder();')
pages.write_text(s)
dialogs = root / "src/ui/dialogs.rs"
s = dialogs.read_text()
s = change(s, '                            Some(CoverPick::Change) => self.pick_cover(ui.ctx(), id.clone()),', '                            Some(CoverPick::Change) => {\n                                #[cfg(not(target_os = "android"))]\n                                self.pick_cover(ui.ctx(), id.clone());\n                                #[cfg(target_os = "android")]\n                                self.toast("Android: image picker not available yet".to_owned());\n                            },')
dialogs.write_text(s)
# A new Android resource only; existing upstream UI assets remain intact.
import shutil
icon = Path(__file__).resolve().parent.parent / "res/mipmap-anydpi/ic_launcher.xml"
dest = root / "android-res/mipmap-anydpi/ic_launcher.xml"
dest.parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile(icon, dest)
print("Prepared complete upstream Android target. Desktop integration adapters are still required.")
