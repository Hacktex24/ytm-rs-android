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

# Mobile presentation only, 2026-11-29.
MOBILE_SHELL = "\n// Android-only compact chrome. Original pages, artwork and playback state are reused.\n#[cfg(target_os = \"android\")]\nfn mobile_hit(ui: &Ui, rect: Rect, id: &str, glyph: char, active: bool) -> bool {\n    let hit = ui.interact(rect, ui.scope_id().with(id), Sense::click());\n    let color = if active { theme::text() } else { theme::text_dim() };\n    if active || hit.is_pointer_button_down_on() {\n        ui.painter().rect_filled(rect.shrink(3.0), 12.0, theme::glass(0.12));\n    }\n    icon_at(ui, rect.center(), glyph, 20.0, color);\n    hit.clicked()\n}\n#[cfg(target_os = \"android\")]\npub fn mobile_nav(app: &mut App, ui: &mut Ui) {\n    let r = ui.max_rect();\n    let w = r.width() / 5.0;\n    let items = [\n        (icon::HOUSE, crate::tr!(\"settings-home\"), Page::Home, app.page == Page::Home),\n        (icon::COMPASS, crate::tr!(\"nav-explore\"), Page::Explore, matches!(app.page, Page::Explore | Page::Mood(_))),\n        (icon::LIBRARY, crate::tr!(\"nav-library\"), Page::Library(LibTab::Playlists), matches!(app.page, Page::Library(_))),\n        (icon::USERS, crate::tr!(\"nav-listen-together\"), Page::Jam, app.page == Page::Jam),\n        (icon::SETTINGS, crate::tr!(\"settings-title\"), Page::Settings, app.settings_open),\n    ];\n    for (i,(glyph,label,page,selected)) in items.into_iter().enumerate() {\n        let cell = Rect::from_min_size(pos2(r.left() + i as f32*w,r.top()),vec2(w,54.0));\n        let active = selected && (!app.settings_open || i == 4);\n        let hit = ui.interact(cell, ui.scope_id().with((\"mobile-nav\",i)), Sense::click());\n        if active { ui.painter().rect_filled(cell.shrink2(vec2(3.0,3.0)),12.0,theme::glass(0.15)); }\n        let color = if active { theme::text() } else { theme::text_dim() };\n        icon_at(ui,pos2(cell.center().x,cell.top()+17.0),glyph,20.0,color);\n        let label = if i == 3 && app.locale.hl.starts_with(\"es\") { \"Juntos\" } else if i == 3 { \"Together\" } else { label };\n        let text = widgets::galley(ui,label,theme::regular(10.0),color,(w-5.0).max(10.0));\n        ui.painter().galley(pos2(cell.center().x-text.size().x/2.0,cell.top()+31.0),text,color);\n        if hit.clicked() { app.actions.push(Action::Go(page)); }\n    }\n}\n#[cfg(target_os = \"android\")]\npub fn mobile_top(app: &mut App, ui: &mut Ui) {\n    let w=ui.available_width().max(120.0);\n    let (r,_) = ui.allocate_exact_size(vec2(w,46.0),Sense::hover());\n    let back=Rect::from_min_size(r.min,vec2(38.0,44.0));\n    if mobile_hit(ui,back,\"mobile-back\",icon::CHEVRON_LEFT,false) { app.nav_back(ui.ctx()); }\n    let account=Rect::from_min_size(pos2(r.right()-40.0,r.top()),vec2(40.0,44.0));\n    let resp=ui.interact(account,ui.scope_id().with(\"mobile-account\"),Sense::click());\n    account_button(app,ui,account.shrink(4.0),resp,15.0);\n    let search=Rect::from_min_max(pos2(back.right()+4.0,r.top()+2.0),pos2(account.left()-4.0,r.bottom()-2.0));\n    let submit=Rect::from_min_size(pos2(search.right()-40.0,search.top()),vec2(40.0,search.height()));\n    let editrect=Rect::from_min_max(search.min,pos2(submit.left()-2.0,search.bottom()));\n    let edit=ui.put(editrect,egui::TextEdit::singleline(&mut app.search_text).hint_text(crate::tr!(\"nav-search-music\")).desired_width(editrect.width()));\n    if std::mem::take(&mut app.search_refocus) { edit.request_focus(); }\n    app.search_focused=edit.has_focus();\n    app.search_rect=Some(editrect);\n    if edit.changed() { app.suggest_sel=None; app.suggest_due=Some(ui.input(|i| i.time)+0.22); }\n    let send=mobile_hit(ui,submit,\"mobile-submit\",icon::SEARCH,false);\n    if send || (edit.lost_focus() && ui.input(|i|i.key_pressed(egui::Key::Enter))) {\n        let q=app.search_text.trim().to_owned();\n        if !q.is_empty() {\n            if let Some(link)=link::parse(&q) {app.actions.push(Action::OpenLink(link,false));}\n            else {app.actions.push(Action::Go(Page::Search(q)));}\n            app.suggestions=Default::default();app.suggest_sel=None;\n            app.search_focused=false;edit.surrender_focus();\n        }\n    }\n}\n#[cfg(target_os = \"android\")]\npub fn mobile_player(app: &mut App, ui: &mut Ui) {\n    let r=ui.max_rect();\n    let track=app.current().cloned();\n    let total=app.audio.status.duration().map(|d|d.as_secs_f32()).or(track.as_ref().and_then(|t|t.duration).map(|d|d as f32)).unwrap_or(0.0);\n    let pos=app.seek_drag.unwrap_or(app.audio.status.position_smooth().as_secs_f32()).clamp(0.0,total.max(0.0));\n    let seek=Rect::from_min_size(r.min,vec2(r.width(),14.0));\n    let hit=ui.interact(seek,ui.scope_id().with(\"mobile-seek\"),Sense::click_and_drag());\n    let line=Rect::from_min_size(pos2(r.left(),r.top()+5.0),vec2(r.width(),3.0));\n    ui.painter().rect_filled(line,2.0,theme::glass(0.22));\n    if total>0.0 {\n        let fill=Rect::from_min_size(line.min,vec2(line.width()*pos/total,line.height()));\n        ui.painter().rect_filled(fill,2.0,app.accent_color());\n        if (hit.clicked()||hit.dragged()||hit.drag_stopped()) && let Some(p)=hit.interact_pointer_pos() {\n            let at=((p.x-seek.left())/seek.width()).clamp(0.0,1.0)*total;\n            if hit.dragged() {app.seek_drag=Some(at);}\n            else {app.seek_drag=None;app.actions.push(Action::Seek(at));}\n        }\n        if hit.drag_stopped() && let Some(at)=app.seek_drag.take(){app.actions.push(Action::Seek(at));}\n    }\n    let y=r.top()+15.0;\n    let art=Rect::from_min_size(pos2(r.left()+8.0,y+5.0),vec2(45.0,45.0));\n    let control=36.0_f32.min((r.width()*0.10).max(27.0));\n    let text_right=r.right()-4.0-4.0*control;\n    if let Some(t)=&track {widgets::paint_cover(ui,art,&t.thumbs,6.0,1.0);}\n    let info=Rect::from_min_max(pos2(r.left()+4.0,y),pos2(text_right,y+56.0));\n    if ui.interact(info,ui.scope_id().with(\"mobile-now-playing\"),Sense::click()).clicked() && track.is_some() {app.actions.push(Action::OpenNowPlaying(!app.np_open));}\n    let x=art.right()+8.0;\n    let width=(text_right-x-4.0).max(1.0);\n    let (title,artist)=track.as_ref().map(|t|(t.title.as_str(),t.artist_line())).unwrap_or((crate::tr!(\"player-nothing-playing\"),String::new()));\n    widgets::text_at_elided(ui,pos2(x,y+8.0),title,theme::semibold(13.0),theme::text(),width);\n    widgets::text_at_elided(ui,pos2(x,y+28.0),&artist,theme::regular(11.0),theme::text_dim(),width);\n    let btn=|i:usize|Rect::from_min_size(pos2(text_right+i as f32*control,y+3.0),vec2(control,49.0));\n    if mobile_hit(ui,btn(0),\"mobile-prev\",icon::SKIP_BACK,false){app.prev();}\n    let play=btn(1);\n    if ui.interact(play,ui.scope_id().with(\"mobile-play\"),Sense::click()).clicked(){app.toggle();}\n    let c=play.center();let color=theme::text();\n    if app.playing(){for dx in [-4.0,4.0]{ui.painter().rect_filled(Rect::from_center_size(c+vec2(dx,0.0),vec2(4.0,16.0)),1.0,color);}}\n    else{ui.painter().add(egui::Shape::convex_polygon(vec![c+vec2(-6.0,-9.0),c+vec2(9.0,0.0),c+vec2(-6.0,9.0)],color,egui::Stroke::NONE));}\n    if mobile_hit(ui,btn(2),\"mobile-next\",icon::SKIP_FORWARD,false){app.next();}\n    if mobile_hit(ui,btn(3),\"mobile-queue\",icon::LIST_MUSIC,app.queue_open){app.toggle_queue();}\n}\n"

# Mobile UI pass: keep upstream playback, requests, persistence and themes.
if True:
    mod = root / "src/ui/mod.rs"
    s = mod.read_text()
    s = change(s, '    fn bar_height(&self) -> f32 {\n', '    fn bar_height(&self) -> f32 {\n        if cfg!(target_os = "android") { return 76.0; }\n')
    s = change(s, '        self.request_lyric_extras();', '        if cfg!(target_os = "android") { self.show_roman = false; self.show_trans = false; self.lyrics_full_rate = false; }\n        else { self.request_lyric_extras(); }')
    for key in ("show_roman","show_trans","lyrics_full_rate"):
        before = next(l for l in s.splitlines() if l.strip().startswith(key + ': get('))
        s = change(s, before, before.replace(': get(', ': !cfg!(target_os = "android") && get('))
    s = change(s, '        if !self.fullscreen {\n            let pages = theme::set_mode(&ctx, bar_light);', '''        #[cfg(target_os = "android")]
        if !self.fullscreen && !self.np_open && !covered {
            egui::Panel::bottom("mobile-navigation").resizable(false).exact_size(68.0)
                .frame(egui::Frame::new().fill(theme::panel(0.93)))
                .show_separator_line(false).show(ui, |ui| shell::mobile_nav(self, ui));
        }
        if !self.fullscreen {
            let pages = theme::set_mode(&ctx, bar_light);''')
    s = change(s, 'let floating = look.chrome.player_bar == crate::preset::PlayerBar::Floating;', 'let floating = !cfg!(target_os = "android") && look.chrome.player_bar == crate::preset::PlayerBar::Floating;')
    s = change(s, '            use crate::preset::SidebarStyle;', '            let mut side_w = 0.0;\n            if !cfg!(target_os = "android") {\n            use crate::preset::SidebarStyle;')
    s = change(s, '            let side_w = full_side -', '            side_w = full_side -')
    s = change(s, '            let q = theme::anim_bool(&ctx, "queue-drawer"', '            }\n            let q = theme::anim_bool(&ctx, "queue-drawer"')
    s = change(s, 'let w = shell::queue_w(self, (screen.width() - 40.0).min(shell::QUEUE_W.1));', 'let w = if cfg!(target_os = "android") { screen.width() } else { shell::queue_w(self, (screen.width() - 40.0).min(shell::QUEUE_W.1)) };')
    s = change(s, 'vec2(w, screen.height() - self.bar_height())', 'vec2(w, (screen.height() - self.bar_height() - if cfg!(target_os = "android") { 68.0 } else { 0.0 }).max(1.0))') if s.count('vec2(w, screen.height() - self.bar_height())') == 1 else s
    s = change(s, 'inner_margin(egui::Margin { left: 28, right: 0, top: titlebar::top_margin(14, 42.0), bottom: 0 })', 'inner_margin(if cfg!(target_os = "android") { egui::Margin { left: 10, right: 10, top: 26, bottom: 0 } } else { egui::Margin { left: 28, right: 0, top: titlebar::top_margin(14, 42.0), bottom: 0 } })')
    s = change(s, '                    let glass = crate::shader::glass_ready() && !light;', '''                    #[cfg(target_os = "android")]
                    {
                        self.page_insets = [0.0, 0.0];
                        shell::mobile_top(self, ui);
                        ui.add_space(6.0);
                        ui.scope_builder(egui::UiBuilder::new().scope_id(egui::Id::unique("main-page")), |ui| pages::page(self, ui, now));
                        return;
                    }
                    let glass = crate::shader::glass_ready() && !light;''')
    s = change(s, 'let under_bar = if self.fullscreen { 0.0 } else { self.bar_height() };', 'let under_bar = if self.fullscreen { 0.0 } else { self.bar_height() + if cfg!(target_os = "android") && !self.np_open && !covered { 68.0 } else { 0.0 } };')
    mod.write_text(s)
    shell = root / "src/ui/shell.rs"
    s = shell.read_text()
    s = change(s, 'pub fn player_bar(app: &mut App, ui: &mut Ui, now: f64) {\n', 'pub fn player_bar(app: &mut App, ui: &mut Ui, now: f64) {\n    #[cfg(target_os = "android")]\n    { mobile_player(app, ui); return; }\n')
    shell.write_text(s + MOBILE_SHELL)
    pages = root / "src/ui/pages.rs"
    s = pages.read_text()
    s = change(s, 'const CARD: f32 = 180.0;', 'const CARD: f32 = if cfg!(target_os = "android") { 136.0 } else { 180.0 };')
    s = change(s, 'ui.set_max_width((ui.available_width() - 20.0).max(0.0));', 'ui.set_max_width((ui.available_width() - if cfg!(target_os = "android") { 2.0 } else { 20.0 }).max(0.0));')
    s = change(s, 'let col_w = (ui.available_width() / 2.6).clamp(300.0, 420.0);', 'let col_w = if cfg!(target_os = "android") { ui.available_width().clamp(120.0, 420.0) } else { (ui.available_width() / 2.6).clamp(300.0, 420.0) };')
    s = change(s, 'let w = ui.available_width().clamp(260.0, TOP_RESULT_W);', 'let w = ui.available_width().min(TOP_RESULT_W).max(1.0);')
    s = change(s, '    // A control wider than its room (a long button label, in some languages) takes', '''    if cfg!(target_os = "android") && w < 680.0 {
        let result = ui.vertical(|ui| {
            ui.set_max_width(w);
            ui.add_space(10.0);
            ui.label(egui::RichText::new(title).font(theme::semibold(14.5)).color(theme::text()));
            if let Some(d) = desc { ui.label(egui::RichText::new(d).font(theme::regular(12.5)).color(theme::text_dim())); }
            ui.add_space(4.0);
            ui.horizontal_wrapped(|ui| control(ui));
            ui.add_space(10.0);
        });
        return Some(result.response);
    }
    // A control wider than its room (a long button label, in some languages) takes''')
    for key in ("settings-romanization","settings-translation","settings-translate-into","settings-lyrics-full-frame-rate"):
        anchor = '        setting_row(ui, tr!("' + key + '"),'
        s = change(s, anchor, '        #[cfg(not(target_os = "android"))]\n' + anchor)
    pages.write_text(s)
    np = root / "src/ui/nowplaying.rs"
    s = np.read_text()
    s = change(s, 'let [pad_x, pad_y] = look.now_playing.fullscreen_padding.filter(|_| app.fullscreen).unwrap_or([32.0, 20.0]);', 'let [pad_x, pad_y] = if cfg!(target_os = "android") { [12.0, 28.0] } else { look.now_playing.fullscreen_padding.filter(|_| app.fullscreen).unwrap_or([32.0, 20.0]) };')
    s = change(s, 'let (roman, trans) = decorations(app.show_roman, app.show_trans,', 'let (roman, trans) = decorations(!cfg!(target_os = "android") && app.show_roman, !cfg!(target_os = "android") && app.show_trans,')
    s = change(s, '        if app.lyrics_full_rate {', '        if cfg!(target_os = "android") { super::pace::repaint_after(ui.ctx(), std::time::Duration::from_millis(33)); }\n        else if app.lyrics_full_rate {')
    s = change(s, '    switch_row(ui, &tip, &mut app.show_trans);', '    #[cfg(not(target_os = "android"))]\n    switch_row(ui, &tip, &mut app.show_trans);')
    s = change(s, '    switch_row(ui, crate::tr!("settings-romanization"), &mut app.show_roman);', '    #[cfg(not(target_os = "android"))]\n    switch_row(ui, crate::tr!("settings-romanization"), &mut app.show_roman);')
    # Dedicated always-visible mobile tabs, rather than hover-only desktop controls.
    anchor='    let (header, content) = np_rects(area, app.fullscreen);'
    s = change(s, anchor, '''    #[cfg(target_os = "android")]
    {
        let head = Rect::from_min_size(area.min, vec2(area.width(), 88.0));
        let mut h = ui.new_child(egui::UiBuilder::new().max_rect(head));
        h.horizontal(|ui| {
            if ui.button(crate::tr!("ui-close-now-playing")).clicked() { app.np_open = false; }
            let heard = app.playing_track().cloned().unwrap_or_else(|| track.clone());
            let lyrics_menu = app.np_tab == NpTab::Lyrics;
            options_menu(app, ui, &heard, lyrics_menu, false);
        });
        h.horizontal_wrapped(|ui| {
            for (tab, label) in [(NpTab::Art, "Portada"), (NpTab::Lyrics, crate::tr!("settings-lyrics")), (NpTab::UpNext, crate::tr!("ui-up-next")), (NpTab::Comments, crate::tr!("player-comments"))] {
                if tab == NpTab::Comments && !app.show_comments { continue; }
                if ui.selectable_label(app.np_tab == tab, label).clicked() { app.np_tab = tab; }
            }
        });
        let bottom = (h.min_rect().bottom() + 8.0).max(area.top() + 82.0);
        let content = Rect::from_min_max(pos2(area.left(), bottom.min(area.bottom()-1.0)), area.max);
        let no_lyrics = app.no_lyrics() || video_mode;
        np_content(app, ui, content, &track, video.as_ref(), false, no_lyrics, now);
        return;
    }
''' + anchor)
    np.write_text(s)

# Avoid expensive lyric-only blur/glow passes on mobile, but keep word timing,
# line tracking, scrolling, accent color, and the album-art background.
karaoke = root / "src/ui/karaoke.rs"
s = karaoke.read_text()
s = change(s, '                let cfg = Arc::new(soft);', '''                #[cfg(target_os = "android")]
                {
                    for table in [&mut soft.past, &mut soft.upcoming, &mut soft.past_lines, &mut soft.upcoming_lines] {
                        for row in table.iter_mut() { row[1] = 0.0; }
                    }
                    soft.glow_rem = 0.0;
                    soft.glow_alpha = 0.0;
                    soft.long_glow_alpha = 0.0;
                    soft.active_glow = None;
                    soft.hover_glow = None;
                    soft.aura = None;
                    soft.blur_from = None;
                    soft.word_shadow = None;
                    soft.wobble = false;
                    soft.wave.on = false;
                }
                let cfg = Arc::new(soft);''')
karaoke.write_text(s)
