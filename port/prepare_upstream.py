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

MOBILE_FULL_TRANSPORT = "\n#[cfg(target_os = \"android\")]\nfn mobile_full_transport(app: &mut App, ui: &mut Ui) {\n    let r = ui.max_rect().shrink2(vec2(14.0, 0.0));\n    let total = app.audio.status.duration().map(|d| d.as_secs_f32())\n        .or(app.current().and_then(|t| t.duration).map(|d| d as f32)).unwrap_or(0.0);\n    let pos = app.seek_drag.unwrap_or(app.audio.status.position_smooth().as_secs_f32()).clamp(0.0,total.max(0.0));\n    let seek = Rect::from_min_size(pos2(r.left(),r.top()+3.0),vec2(r.width(),27.0));\n    let hit = ui.interact(seek,ui.scope_id().with(\"mobile-full-seek\"),Sense::click_and_drag());\n    let line = Rect::from_center_size(seek.center(),vec2(seek.width(),4.0));\n    ui.painter().rect_filled(line,2.0,theme::glass(0.27));\n    if total>0.0 {\n        let x=line.left()+line.width()*pos/total;\n        ui.painter().rect_filled(Rect::from_min_max(line.min,pos2(x,line.bottom())),2.0,app.accent_color());\n        ui.painter().circle_filled(pos2(x,line.center().y),5.5,theme::text());\n        if (hit.clicked()||hit.dragged()||hit.drag_stopped()) && let Some(p)=hit.interact_pointer_pos() {\n            let at=((p.x-seek.left())/seek.width()).clamp(0.0,1.0)*total;\n            if hit.dragged() {app.seek_drag=Some(at);}\n            else {app.seek_drag=None;app.actions.push(Action::Seek(at));}\n        }\n        if hit.drag_stopped() && let Some(at)=app.seek_drag.take(){app.actions.push(Action::Seek(at));}\n    }\n    ui.painter().text(pos2(r.left(),r.top()+30.0),egui::Align2::LEFT_TOP,fmt_time(pos as u32),theme::regular(12.0),theme::text_dim());\n    ui.painter().text(pos2(r.right(),r.top()+30.0),egui::Align2::RIGHT_TOP,fmt_time(total as u32),theme::regular(12.0),theme::text_dim());\n    let w=r.width()/5.0;\n    let y=r.top()+73.0;\n    let btn=|i:usize|Rect::from_center_size(pos2(r.left()+(i as f32+0.5)*w,y),vec2(w.min(52.0),52.0));\n    if mobile_hit(ui,btn(0),\"full-shuffle\",icon::SHUFFLE,app.queue.shuffled()){app.toggle_shuffle();}\n    if mobile_hit(ui,btn(1),\"full-prev\",icon::SKIP_BACK,false){app.prev();}\n    let center=btn(2).center();\n    let play=Rect::from_center_size(center,Vec2::splat(w.min(62.0)));\n    if ui.interact(play,ui.scope_id().with(\"full-play\"),Sense::click()).clicked(){app.toggle();}\n    ui.painter().circle_filled(center,play.width()*0.5,Color32::WHITE);\n    let ink=Color32::from_rgb(20,20,22);\n    if app.playing(){for dx in [-5.0,5.0]{ui.painter().rect_filled(Rect::from_center_size(center+vec2(dx,0.0),vec2(5.0,22.0)),1.5,ink);}}\n    else{ui.painter().add(egui::Shape::convex_polygon(vec![center+vec2(-7.0,-12.0),center+vec2(12.0,0.0),center+vec2(-7.0,12.0)],ink,egui::Stroke::NONE));}\n    if mobile_hit(ui,btn(3),\"full-next\",icon::SKIP_FORWARD,false){app.next();}\n    let (glyph,on)=match app.queue.repeat {Repeat::Off=>(icon::REPEAT,false),Repeat::All=>(icon::REPEAT,true),Repeat::One=>(icon::REPEAT_1,true)};\n    if mobile_hit(ui,btn(4),\"full-repeat\",glyph,on){app.queue.repeat=app.queue.repeat.next();}\n}\n"
MOBILE_NP_CONTENT = "\n#[cfg(target_os = \"android\")]\nfn mobile_song_actions(app: &mut App, ui: &mut Ui, track: &crate::model::Track) {\n    let heard=app.playing_track().cloned().unwrap_or_else(||track.clone());\n    let liked=app.heard_liked();\n    let downloaded=crate::downloads::file_for(&heard).is_some();\n    let w=ui.available_width();\n    let (r,_)=ui.allocate_exact_size(vec2(w,40.0),Sense::hover());\n    let items=[(icon::HEART,liked),(icon::DOWNLOAD,downloaded),(icon::LINK,false),(icon::LIST_MUSIC,app.np_tab==NpTab::UpNext)];\n    for (i,(glyph,active)) in items.into_iter().enumerate(){\n        let cell=Rect::from_center_size(pos2(r.left()+(i as f32+0.5)*w/4.0,r.center().y),vec2((w/4.0-8.0).min(54.0),36.0));\n        let resp=ui.interact(cell,ui.scope_id().with((\"mobile-song-action\",i)),Sense::click());\n        ui.painter().rect_filled(cell,10.0,theme::glass(if active {0.23} else {0.10}));\n        widgets::icon_at(ui,cell.center(),glyph,20.0,if active{app.accent_color()}else{theme::text()});\n        if resp.clicked(){\n            match i{\n                0=>{if let Some(a)=app.heard_like_action(!liked){app.actions.push(a);}},\n                1=>{if !downloaded{app.actions.push(Action::Download(heard.clone()));}},\n                2=>app.actions.push(Action::Share(crate::model::Target::Song(heard.clone()))),\n                _=>app.np_tab=NpTab::UpNext,\n            }\n        }\n    }\n}\n#[cfg(target_os = \"android\")]\nfn mobile_np_content(app: &mut App, ui: &mut Ui, content: Rect, track: &crate::model::Track, video: Option<&crate::model::Track>, now:f64) {\n    if content.height()<120.0 || (content.width()>content.height()*1.65 && app.np_tab==NpTab::Art){\n        let no_lyrics=app.no_lyrics()||video.is_some();\n        np_content(app,ui,content,track,video,false,no_lyrics,now);return;\n    }\n    if let Some(video)=video{\n        if app.np_tab==NpTab::Art {video_stage(app,ui,content,video);return;}\n    }else if app.video.take().is_some(){app.video_frame=None;app.glow=None;app.restore_art();}\n    let mut child=ui.new_child(egui::UiBuilder::new().max_rect(content).layout(egui::Layout::top_down(egui::Align::Min)));\n    child.set_clip_rect(content.intersect(ui.clip_rect()));\n    child.set_max_width(content.width());\n    let w=content.width();\n    if app.np_tab==NpTab::Art{\n        let side=(w-28.0).min(content.height()-152.0).max(56.0).min(w);\n        child.vertical_centered(|ui|{\n            ui.add_space(((content.height()-side-142.0)*0.25).max(0.0));\n            let (art,_)=ui.allocate_exact_size(Vec2::splat(side),Sense::hover());\n            widgets::soft_shadow(ui,art,14.0,15.0,0.25);\n            widgets::paint_cover(ui,art,&track.thumbs,14.0,1.0);\n            let px=(side*ui.ctx().pixels_per_point()) as u32;\n            if let Some((tex,shown))=cover_clip(app,ui.ctx(),track,px,now){\n                egui::Image::from_texture(&tex).corner_radius(14.0).tint(Color32::WHITE.gamma_multiply(shown)).paint_at(ui,art);\n            }\n            ui.add_space(10.0);\n            ui.label(egui::RichText::new(&track.title).font(theme::bold(23.0)).color(theme::text()));\n            ui.label(egui::RichText::new(track.artist_line()).font(theme::regular(15.0)).color(theme::text_dim()));\n            if let Some(album)=&track.album{ui.label(egui::RichText::new(&album.name).font(theme::regular(12.0)).color(theme::text_dim()));}\n            ui.add_space(5.0);\n        });\n        mobile_song_actions(app,&mut child,track);\n        return;\n    }\n    app.drop_cover_clip(now);\n    let (head,_)=child.allocate_exact_size(vec2(w,64.0),Sense::hover());\n    child.painter().rect_filled(head,12.0,theme::glass(0.09));\n    let art=Rect::from_min_size(head.min+vec2(7.0,7.0),Vec2::splat(50.0));\n    widgets::paint_cover(&child,art,&track.thumbs,7.0,1.0);\n    let x=art.right()+10.0;\n    let tw=(head.right()-x-12.0).max(1.0);\n    widgets::text_at_elided(&child,pos2(x,head.top()+11.0),&track.title,theme::bold(17.0),theme::text(),tw);\n    widgets::text_at_elided(&child,pos2(x,head.top()+35.0),&track.artist_line(),theme::regular(13.0),theme::text_dim(),tw);\n    child.add_space(8.0);\n    match app.np_tab{\n        NpTab::Lyrics=>{\n            let rect=Rect::from_min_max(pos2(content.left(),child.cursor().top()),content.max);\n            let mut lyr=child.new_child(egui::UiBuilder::new().max_rect(rect));\n            lyr.set_clip_rect(rect);\n            lyrics_panel(app,&mut lyr,rect,now,true);\n        }\n        NpTab::UpNext=>{\n            child.horizontal_wrapped(|ui|{\n                ui.label(egui::RichText::new(crate::tr!(\"ui-up-next\")).font(theme::bold(19.0)).color(theme::text()));\n                if ui.button(if app.locale.hl.starts_with(\"es\"){\"Agregar canciones\"}else{\"Add songs\"}).clicked(){\n                    app.np_open=false; app.search_refocus=true;\n                }\n            });\n            super::shell::queue_list(app,&mut child,\"android-now-playing\");\n        }\n        NpTab::Comments=>super::comments::panel(app,&mut child),\n        _=>{}\n    }\n}\n"
MOBILE_MOOD_PREVIEWS = "\n#[cfg(target_os = \"android\")]\nfn mobile_mood_previews(app: &mut App, ui: &mut Ui, groups: Vec<(String,Vec<(String,String)>)>, now:f64) {\n    for (idx,(title,categories)) in groups.into_iter().enumerate(){\n        if categories.is_empty(){continue;}\n        ui.add_space(14.0);\n        ui.label(RichText::new(browse_label(&title)).font(theme::bold(22.0)).color(theme::text()));\n        let id=ui.id().with((\"mobile-mood-choice\",idx));\n        let mut chosen=ui.data(|d|d.get_temp::<usize>(id)).unwrap_or(0).min(categories.len()-1);\n        egui::ComboBox::from_id_salt(id).selected_text(browse_label(&categories[chosen].0)).width(ui.available_width().min(310.0)).show_ui(ui,|ui|{\n            for (i,(name,_)) in categories.iter().enumerate(){ui.selectable_value(&mut chosen,i,browse_label(name));}\n        });\n        ui.data_mut(|d|d.insert_temp(id,chosen));\n        // Two categories are previewed directly; the selector exposes the others.\n        let indices=[Some(chosen),(chosen+1<categories.len()).then_some(chosen+1)];\n        for i in indices.into_iter().flatten(){\n            let (name,param)=&categories[i];\n            let label=browse_label(name);\n            let mut cards=Vec::<Card>::new();\n            if let Some(m)=app.mobile_mood_cache.get(param){\n                for shelf in &m.shelves{\n                    if let ShelfKind::Cards(items)=&shelf.kind{\n                        for c in items{\n                            if matches!(&c.target,Target::Playlist(_)) && !cards.iter().any(|x|x.target==c.target){cards.push(c.clone());}\n                            if cards.len()>=12{break;}\n                        }\n                    }\n                    if cards.len()>=12{break;}\n                }\n            }\n            if !cards.is_empty(){\n                let refs:Vec<&Card>=cards.iter().collect();\n                cards_shelf(ui,&app.liked,&mut app.actions,&format!(\"mobile-mood-{idx}-{i}\"),label,None,None,&refs);\n            }else{\n                ui.label(RichText::new(label).font(theme::semibold(17.0)));\n                if app.mobile_mood_cache.contains_key(param){\n                    ui.label(if app.locale.hl.starts_with(\"es\"){\"Sin listas disponibles\"}else{\"No playlists available\"});\n                }else if let Some(at)=app.mobile_mood_pending.get(param).copied(){\n                    if now-at>20.0 {\n                        if ui.button(if app.locale.hl.starts_with(\"es\"){\"Reintentar\"}else{\"Retry\"}).clicked(){app.mobile_mood_pending.remove(param);}\n                    }else{ui.spinner();ui.ctx().request_repaint_after(std::time::Duration::from_secs(1));}\n                }else if now>=app.mobile_mood_next{\n                    app.mobile_mood_next=now+1.0;\n                    app.mobile_mood_pending.insert(param.clone(),now);\n                    app.backend.request(crate::backend::Req::Mood(param.clone()));\n                    ui.spinner();\n                }else{ui.spinner();ui.ctx().request_repaint_after(std::time::Duration::from_secs(1));}\n            }\n            if ui.button(if app.locale.hl.starts_with(\"es\"){\"Ver todas las listas\"}else{\"See all playlists\"}).clicked(){app.actions.push(Action::Go(Page::Mood(param.clone())));}\n        }\n    }\n}\n"

# Mobile v2: full transport, real mood playlist previews and Android back.
shell = root / "src/ui/shell.rs"
s = shell.read_text()
s = change(s, 'pub fn mobile_player(app: &mut App, ui: &mut Ui) {\n', 'pub fn mobile_player(app: &mut App, ui: &mut Ui) {\n    if app.np_open && app.current().is_some() { mobile_full_transport(app, ui); return; }\n')
shell.write_text(s + MOBILE_FULL_TRANSPORT)

mod = root / "src/ui/mod.rs"
s = mod.read_text()
s = change(s, 'if cfg!(target_os = "android") { return 76.0; }', 'if cfg!(target_os = "android") { return if self.np_open && self.current().is_some() { 112.0 } else { 76.0 }; }')
s = change(s, '    mood: Option<crate::ytm::MoodPage>,', '''    mood: Option<crate::ytm::MoodPage>,
    #[cfg(target_os = "android")]
    mobile_mood_cache: HashMap<String, crate::ytm::MoodPage>,
    #[cfg(target_os = "android")]
    mobile_mood_pending: HashMap<String, f64>,
    #[cfg(target_os = "android")]
    mobile_mood_next: f64,''')
s = change(s, '            mood: None,', '''            mood: None,
            #[cfg(target_os = "android")]
            mobile_mood_cache: HashMap::new(),
            #[cfg(target_os = "android")]
            mobile_mood_pending: HashMap::new(),
            #[cfg(target_os = "android")]
            mobile_mood_next: 0.0,''')
s = change(s, '    fn nav_back(&mut self, ctx: &egui::Context) {\n', '''    fn nav_back(&mut self, ctx: &egui::Context) {
        #[cfg(target_os = "android")]
        if !self.fullscreen && !self.np_open {
            if self.settings_open {
                if !self.settings_query.is_empty() { self.settings_query.clear(); }
                else if self.settings_page { self.settings_page = false; }
                else { self.settings_open = false; }
                return;
            }
            if self.queue_open { self.queue_open = false; return; }
        }
''')
mod.write_text(s)
# NativeActivity receives Android KEYCODE_BACK as a key event. The vendored
# Winit maps it to BrowserBack, which egui does not handle as Escape.
keycodes = root / "vendor/winit/src/platform_impl/android/keycodes.rs"
s = keycodes.read_text()
s = change(s, 'Back => Key::Named(NamedKey::BrowserBack),', 'Back => Key::Named(NamedKey::Escape),')
keycodes.write_text(s)
actions = root / "src/ui/actions.rs"
s = actions.read_text()
s = change(s, '            if self.row_drag.take().is_some() {\n                // Just the drag.\n            } else if self.fullscreen {', '''            if self.row_drag.take().is_some() {
                // Just the drag.
            } else if cfg!(target_os = "android") {
                if !typing { self.nav_back(ctx); }
            } else if self.fullscreen {''')
# On mobile, Escape (including Android Back) is also allowed after a widget
# has focus; only an actual active text edit gets first refusal.
s = change(s, 'if !typing { self.nav_back(ctx); }', 'if !editing { self.nav_back(ctx); }')
actions.write_text(s)

responses = root / "src/ui/responses.rs"
s = responses.read_text()
s = change(s, '            Resp::Mood(m) => {\n', '''            Resp::Mood(m) => {
                #[cfg(target_os = "android")]
                if self.mobile_mood_pending.remove(&m.params).is_some() && self.page != Page::Mood(m.params.clone()) {
                    self.mobile_mood_cache.insert(m.params.clone(),m);
                    return;
                }
''')
s = change(s, '            Resp::LoggedIn(v) => self.on_logged_in(v, now),', '''            Resp::LoggedIn(v) => {
                #[cfg(target_os = "android")]
                if self.logged_in != v {
                    self.mobile_mood_cache.clear();
                    self.mobile_mood_pending.clear();
                    self.mobile_mood_next = 0.0;
                }
                self.on_logged_in(v, now);
            },''')
responses.write_text(s)

pages = root / "src/ui/pages.rs"
s = pages.read_text()
s = change(s, '    for g in &e.moods {\n        mood_grid(ui, g, &mut app.actions);\n    }', '''    #[cfg(target_os = "android")]
    {
        let groups = e.moods.iter().map(|g| (g.title.clone(),g.moods.iter().map(|m|(m.title.clone(),m.params.clone())).collect())).collect();
        mobile_mood_previews(app,ui,groups,now);
    }
    #[cfg(not(target_os = "android"))]
    for g in &e.moods { mood_grid(ui, g, &mut app.actions); }''')
pages.write_text(s + MOBILE_MOOD_PREVIEWS)

np = root / "src/ui/nowplaying.rs"
s = np.read_text()
s = change(s, '            if ui.button(crate::tr!("ui-close-now-playing")).clicked() { app.np_open = false; }', '''            if icon_button(ui,icon::CHEVRON_DOWN,24.0,crate::tr!("ui-close-now-playing"),false).clicked() { app.np_open=false; }
            let reserve = (ui.available_width()-46.0).max(0.0);
            let (r,_) = ui.allocate_exact_size(vec2(reserve,34.0),Sense::hover());
            let caption = track.album.as_ref().map(|a|a.name.as_str()).unwrap_or(track.title.as_str());
            widgets::text_at_elided(ui,pos2(r.left()+5.0,r.top()+8.0),caption,theme::semibold(14.0),theme::text(),(reserve-10.0).max(1.0));''')
s = change(s, '        let bottom = (h.min_rect().bottom() + 8.0).max(area.top() + 82.0);', '        let bottom = (h.min_rect().bottom() + 6.0).max(area.top() + 70.0);')
s = change(s, '        let no_lyrics = app.no_lyrics() || video_mode;\n        np_content(app, ui, content, &track, video.as_ref(), false, no_lyrics, now);', '        mobile_np_content(app,ui,content,&track,video.as_ref(),now);')
np.write_text(s + MOBILE_NP_CONTENT)

MOBILE_LIBRARY_TABS = "\n#[cfg(target_os = \"android\")]\nfn mobile_library_tabs(app:&mut App,ui:&mut Ui,tab:LibTab){\n    let tabs:Vec<_>=LibTab::ALL.into_iter().filter(|t|app.show_podcasts||*t!=LibTab::Podcasts).collect();\n    let gap=8.0;\n    let w=((ui.available_width()-2.0*gap)/3.0).max(1.0);\n    let es=crate::i18n::current().starts_with(\"es\");\n    for line in tabs.chunks(3){\n        ui.horizontal(|ui|{\n            ui.spacing_mut().item_spacing.x=gap;\n            for &t in line{\n                let (glyph,label)=match t{\n                    LibTab::Playlists=>(icon::LIST_MUSIC,if es{\"Listas\"}else{\"Playlists\"}),\n                    LibTab::Saved=>(icon::MUSIC,if es{\"Canciones\"}else{\"Songs\"}),\n                    LibTab::Songs=>(icon::HEART,if es{\"Me gusta\"}else{\"Liked\"}),\n                    LibTab::Albums=>(icon::DISC_3,t.label()),\n                    LibTab::Artists=>(icon::USERS,t.label()),\n                    LibTab::Podcasts=>(icon::MIC_VOCAL,t.label()),\n                    LibTab::History=>(icon::HISTORY,t.label()),\n                    LibTab::Uploads=>(icon::UPLOAD,t.label()),\n                    LibTab::Downloads=>(icon::DOWNLOAD,t.label()),\n                };\n                let (r,hit)=ui.allocate_exact_size(vec2(w,61.0),Sense::click());\n                let active=t==tab;\n                let color=if active{app.accent_color()}else{theme::text()};\n                ui.painter().rect_filled(r,12.0,theme::glass(if active{0.20}else{0.08}));\n                widgets::icon_at(ui,pos2(r.center().x,r.top()+20.0),glyph,22.0,color);\n                let g=widgets::galley(ui,label,theme::semibold(11.0),theme::text(),(w-6.0).max(1.0));\n                ui.painter().galley(pos2(r.center().x-g.size().x*0.5,r.top()+38.0),g,theme::text());\n                if hit.clicked(){\n                    if tab==t {app.refresh();}\n                    else {app.actions.push(Action::Go(Page::Library(t)));}\n                }\n            }\n        });\n        ui.add_space(gap);\n    }\n}\n"
MOBILE_PROGRESS_WAVE = "\n#[cfg(target_os = \"android\")]\nfn mobile_progress_wave(app:&App,ui:&Ui,line:Rect,ratio:f32,animated:bool){\n    let fraction=ratio.clamp(0.0,1.0);\n    let end=line.left()+line.width()*fraction;\n    let color=app.accent_color();\n    let phase=ui.input(|i|i.time) as f32*6.0;\n    let amplitude=if animated{2.8}else{0.0};\n    let length=(end-line.left()).max(0.0);\n    if length>0.0{\n        let steps=((length/2.5).ceil() as usize).clamp(2,180);\n        let points:Vec<_>=(0..=steps).map(|i|{\n            let dx=length*i as f32/steps as f32;\n            let taper=(dx/8.0).min(1.0)*((length-dx)/8.0).min(1.0);\n            pos2(line.left()+dx,line.center().y+amplitude*taper*(dx*0.33-phase).sin())\n        }).collect();\n        ui.painter().add(egui::Shape::line(points,egui::Stroke::new(4.0,color)));\n    }\n    ui.painter().circle_filled(pos2(end,line.center().y),if animated{6.0}else{5.0},theme::text());\n    if animated{ui.ctx().request_repaint_after(std::time::Duration::from_millis(33));}\n}\n"

# Mobile v3: portrait detail pages, visual library and active transport.
pages = root / "src/ui/pages.rs"
s = pages.read_text()
s = change(s, '    if let Some(h) = &app.home\n        && !h.chips.is_empty()', '    if !cfg!(target_os = "android") && let Some(h) = &app.home\n        && !h.chips.is_empty()')
# Keep the original collection action handlers, editing, downloads, filters,
# pagination, row selection and track list; change only header geometry.
s = change(s, '    ui.horizontal_top(|ui| {\n        let (img, img_resp) = ui.allocate_exact_size(Vec2::splat(232.0),', '''    let mobile = cfg!(target_os = "android");
    let header_w = ui.available_width();
    let art_side = if mobile { (header_w * 0.68).min(236.0).max(1.0) } else { 232.0 };
    let header_layout = if mobile { egui::Layout::top_down(egui::Align::Center) } else { egui::Layout::left_to_right(egui::Align::Min) };
    ui.with_layout(header_layout, |ui| {
        let (img, img_resp) = ui.allocate_exact_size(Vec2::splat(art_side),''')
s = change(s, '        ui.add_space(26.0);\n        ui.vertical(|ui| {\n            let full = ui.available_width();\n            ui.add_space(24.0);', '''        ui.add_space(if mobile { 12.0 } else { 26.0 });
        ui.vertical(|ui| {
            let full = if mobile { header_w } else { ui.available_width() };
            if mobile { ui.set_width(full); }
            ui.add_space(if mobile { 0.0 } else { 24.0 });''')
s = change(s, '                ui.label(RichText::new(kind.to_uppercase()).font(theme::semibold(12.0)).color(theme::text_dim()));', '                if !mobile { ui.label(RichText::new(kind.to_uppercase()).font(theme::semibold(12.0)).color(theme::text_dim())); }')
s = change(s, 'theme::weighted(look.app.header_title_weight, look.app.header_title_px)', 'theme::weighted(look.app.header_title_weight, if mobile { 25.0 } else { look.app.header_title_px })')
# On phones, the search and sorting controls use separate lines.
s = change(s, '    let layout = if right { egui::Layout::right_to_left(egui::Align::Center) } else { egui::Layout::left_to_right(egui::Align::Center) };', '''    if cfg!(target_os = "android") {
        ui.vertical(|ui| {
            match page {
                Page::Playlist(id) if !saved.is_empty() => saved_sort_pill(ui, find, page, id, saved, busy, sorting, acts),
                _ => sort_pill(ui, find, page),
            }
            find_field(ui, find, sel, page, tracks);
        });
        return;
    }
    let layout = if right { egui::Layout::right_to_left(egui::Align::Center) } else { egui::Layout::left_to_right(egui::Align::Center) };''')
# Artist titles must wrap rather than being painted past the right edge.
s = change(s, 'let hero_h = (w * 0.34).clamp(240.0, 380.0);', 'let hero_h = if cfg!(target_os = "android") { (w * 0.53).clamp(110.0, 210.0) } else { (w * 0.34).clamp(240.0, 380.0) };')
s = change(s, '    ui.painter().text(base - vec2(0.0, 44.0), Align2::LEFT_BOTTOM, &a.name, theme::bold(58.0), Color32::WHITE);', '''    if cfg!(target_os = "android") {
        ui.add_space(8.0);
        ui.label(RichText::new(&a.name).font(theme::bold(27.0)).color(theme::text()));
    } else {
        ui.painter().text(base - vec2(0.0, 44.0), Align2::LEFT_BOTTOM, &a.name, theme::bold(58.0), Color32::WHITE);
    }''')
s = change(s, '    ui.horizontal(|ui| {\n        ui.spacing_mut().item_spacing.x = 10.0;\n        play_pill(ui, acts, &Target::Artist', '    ui.horizontal_wrapped(|ui| {\n        ui.spacing_mut().item_spacing.x = 10.0;\n        play_pill(ui, acts, &Target::Artist')
# Keep charts and real artwork shelves, remove text-only category selectors.
start = s.index('        let id=ui.id().with(("mobile-mood-choice",idx));')
end = s.index('            let (name,param)=&categories[i];',start)
s = s[:start] + '        for i in 0..categories.len() {\n' + s[end:]
# Load previews only near the viewport and at a limited rate; not every category at once.
s = change(s, '            let label=browse_label(name);\n            let mut cards=Vec::<Card>::new();', '''            let label=browse_label(name);
            let visible = ui.clip_rect().expand(260.0).contains(pos2(ui.clip_rect().center().x, ui.cursor().top()));
            let mut cards=Vec::<Card>::new();''')
s = change(s, '                }else if now>=app.mobile_mood_next{', '                }else if visible && now>=app.mobile_mood_next{')
# Match the outer loading branch by its preceding statement. The inner
# pending-request branch has the same else text and must not confuse change().
s = change(s, '                    ui.spinner();\n                }else{ui.spinner();ui.ctx().request_repaint_after(std::time::Duration::from_secs(1));}', '                    ui.spinner();\n                }else if visible{ui.spinner();ui.ctx().request_repaint_after(std::time::Duration::from_secs(1));}')
# Keep every library destination, but replace long text chips with icon tiles.
s = change(s, '    page_title(ui, tr!("nav-library"));\n    ui.add_space(12.0);\n    ui.horizontal_wrapped(|ui| {', '''    page_title(ui, tr!("nav-library"));
    ui.add_space(8.0);
    #[cfg(target_os = "android")]
    mobile_library_tabs(app,ui,tab);
    #[cfg(not(target_os = "android"))]
    ui.horizontal_wrapped(|ui| {''')
s = change(s, 'arrive::item(ui, g, k, 16.0, |ui| card(ui, &cards[i], CARD, false, pin, acts));', 'arrive::item(ui, g, k, 16.0, |ui| card(ui, &cards[i], if cfg!(target_os = "android") { CARD } else { CARD }, false, pin, acts));')
# Use wrap for action rows in library (also helps small desktop windows).
a = s.index('fn library(app:')
b = s.index('// ------------------------------------------------------------------ settings',a)
lib = s[a:b].replace('ui.horizontal(|ui| {','ui.horizontal_wrapped(|ui| {')
lib = lib.replace('            ui.label(\n                RichText::new(crate::tr!("nav-offline-downloads"))','            if !cfg!(target_os = "android") { ui.label(\n                RichText::new(crate::tr!("nav-offline-downloads"))').replace('                    .color(theme::text_dim()),\n            );\n            ui.add_space(12.0);','                    .color(theme::text_dim()),\n            ); }\n            ui.add_space(12.0);')
s = s[:a]+lib+s[b:]
pages.write_text(s + MOBILE_LIBRARY_TABS)

mod = root / "src/ui/mod.rs"
s = mod.read_text()
s = change(s, 'np_tab: if get("np_art").is_some_and(|v| v == "1") { NpTab::Art } else { NpTab::Lyrics },','np_tab: if cfg!(target_os = "android") || get("np_art").is_some_and(|v| v == "1") { NpTab::Art } else { NpTab::Lyrics },')
s = change(s, 'return if self.np_open && self.current().is_some() { 112.0 } else { 76.0 };','return if self.np_open && self.current().is_some() { 128.0 } else { 76.0 };')
mod.write_text(s)

actions = root / "src/ui/actions.rs"
s = actions.read_text()
s = change(s, '        match a {\n            // Clicking the song', '''        #[cfg(target_os = "android")]
        if !self.np_open && matches!(&self.page,Page::Home|Page::Explore|Page::Mood(_)|Page::Search(_)|Page::Album(_)|Page::Playlist(_)|Page::Artist(_)|Page::Library(_)) {
            let selected = match &a {
                Action::Play(tracks,i) | Action::PlayFound(tracks,i) => tracks.get(*i),
                Action::Open(Target::Song(t)) => Some(t),
                _ => None,
            };
            if selected.is_some_and(|t|!self.explicit_hidden(t)) {
                self.np_tab = NpTab::Art;
                self.np_open = true;
            }
        }
        match a {
            // Clicking the song''')
s = change(s, '                    self.np_open = open;\n', '                    if cfg!(target_os = "android") && open && !self.np_open { self.np_tab = NpTab::Art; }\n                    self.np_open = open;\n')
actions.write_text(s)

shell = root / "src/ui/shell.rs"
s = shell.read_text()
s = change(s, 'app.locale.hl.starts_with("es") { "Juntos" }', 'crate::i18n::current().starts_with("es") { "Juntos" }')
s = change(s, '        let x=line.left()+line.width()*pos/total;\n        ui.painter().rect_filled(Rect::from_min_max(line.min,pos2(x,line.bottom())),2.0,app.accent_color());\n        ui.painter().circle_filled(pos2(x,line.center().y),5.5,theme::text());', '        mobile_progress_wave(app,ui,line,pos/total,app.playing() && app.seek_drag.is_none());')
s = change(s, '    let y=r.top()+73.0;', '    let y=r.top()+78.0;')
s = change(s, 'Vec2::splat(w.min(62.0))', 'Vec2::splat(w.min(56.0))')
shell.write_text(s + MOBILE_PROGRESS_WAVE)

np = root / "src/ui/nowplaying.rs"
s = np.read_text()
s = change(s, '(NpTab::Art, "Portada")', '(NpTab::Art, if crate::i18n::current().starts_with("es") { "Reproductor" } else { "Player" })')
s = s.replace('app.locale.hl.starts_with("es")','crate::i18n::current().starts_with("es")')
# Use a balanced portrait cover with enough room for metadata and controls.
s = change(s, 'let side=(w-28.0).min(content.height()-152.0).max(56.0).min(w);', 'let side=(w-42.0).min(content.height()-162.0).max(48.0).min(w);')
s = change(s, 'ui.add_space(((content.height()-side-142.0)*0.25).max(0.0));', 'ui.add_space(((content.height()-side-150.0)*0.35).clamp(0.0,32.0));')
s = change(s, '            ui.add_space(10.0);\n            ui.label(egui::RichText::new(&track.title).font(theme::bold(23.0))', '            ui.add_space(16.0);\n            ui.label(egui::RichText::new(&track.title).font(theme::bold(24.0))')
s = change(s, '        ui.painter().rect_filled(cell,10.0,theme::glass(if active {0.23} else {0.10}));','        ui.painter().circle_filled(cell.center(),18.0,theme::glass(if active {0.20} else {0.06}));')
np.write_text(s)

# Music Mha - next mobile release
MHA_STATS = "\nuse crate::model::Track;\nuse std::{collections::HashMap,path::PathBuf,time::Instant};\n#[derive(Clone,serde::Serialize,serde::Deserialize)]\nstruct Count {track:Track,plays:u64}\npub struct Stats {\n    path:PathBuf, counts:HashMap<String,Count>, pub top:Vec<Track>,\n    id:Option<String>, last:Option<(u64,u64,Instant,bool)>, listened:f64, counted:bool,\n}\nimpl Stats{\n    pub fn load(path:PathBuf)->Self{\n        let counts=std::fs::read(&path).ok().and_then(|v|serde_json::from_slice(&v).ok()).unwrap_or_default();\n        let mut s=Self{path,counts,top:Vec::new(),id:None,last:None,listened:0.,counted:false};\n        s.rebuild();s\n    }\n    fn rebuild(&mut self){\n        let mut rows:Vec<_>=self.counts.values().collect();\n        rows.sort_by(|a,b|b.plays.cmp(&a.plays).then_with(||a.track.id.cmp(&b.track.id)));\n        self.top=rows.into_iter().take(100).map(|c|c.track.clone()).collect();\n    }\n    pub fn reset(&mut self){self.id=None;self.last=None;self.listened=0.;self.counted=false;}\n    pub fn count(&self,id:&str)->u64{self.counts.get(id).map_or(0,|c|c.plays)}\n    pub fn tick(&mut self,track:Option<Track>,generation:u64,pos:u64,playing:bool)->Option<Track>{\n        let Some(track)=track else {self.last=None;return None};\n        if self.id.as_deref()!=Some(track.id.as_str()){self.reset();self.id=Some(track.id.clone());}\n        let now=Instant::now();\n        if let Some((g,prev,at,was_playing))=self.last.take(){\n            let dt=now.duration_since(at).as_secs_f64();\n            let advance=pos.saturating_sub(prev) as f64/1000.;\n            // Count real elapsed listening, not seeks, buffering, pauses or a suspended UI.\n            if g==generation && playing && was_playing && dt<=1.5 && pos>prev && advance<=dt*4.+0.15{\n                self.listened+=dt.min(advance);\n            }\n        }\n        self.last=Some((generation,pos,now,playing));\n        if self.counted||self.listened<20.0{return None}\n        self.counted=true;\n        let count=self.counts.entry(track.id.clone()).or_insert(Count{track:track.clone(),plays:0});\n        count.track=track.clone();count.plays=count.plays.saturating_add(1);\n        self.rebuild();\n        let save=(||->anyhow::Result<()>{\n            let bytes=serde_json::to_vec(&self.counts)?;\n            let tmp=self.path.with_extension(\"tmp\");\n            std::fs::write(&tmp,bytes)?;std::fs::rename(tmp,&self.path)?;Ok(())\n        })();\n        if let Err(e)=save{log::warn!(\"Music Mha: could not save play counts: {e:#}\");}\n        Some(track)\n    }\n}\n"
MHA_STORAGE = "\nstatic MHA_LIMIT:std::sync::atomic::AtomicU64=std::sync::atomic::AtomicU64::new(50);\npub fn limit_gb()->u64{MHA_LIMIT.load(std::sync::atomic::Ordering::Relaxed)}\npub fn set_limit_gb(gb:u64){MHA_LIMIT.store(gb.clamp(1,500),std::sync::atomic::Ordering::Relaxed);}\npub fn used_bytes()->u64{\n    let paths:HashSet<PathBuf>=STATE.read().unwrap().index.values().map(|e|e.path.clone()).collect();\n    paths.iter().filter_map(|p|std::fs::metadata(p).ok().map(|m|m.len())).fold(0,u64::saturating_add)\n}\nfn mha_quota(incoming:u64,replacing:u64)->anyhow::Result<()>{\n    if cfg!(target_os=\"android\") && used_bytes().saturating_sub(replacing).saturating_add(incoming)>limit_gb()*1_000_000_000{\n        anyhow::bail!(\"Music Mha: límite de almacenamiento alcanzado\");\n    }\n    Ok(())\n}\n#[cfg(target_os=\"android\")]\npub fn allowed_folder(path:&Path)->bool{\n    if !path.is_absolute()||path.components().any(|c|matches!(c,std::path::Component::ParentDir)){return false;}\n    let inside=|base:&Path|path!=base&&path.starts_with(base);\n    inside(&crate::data_dir())||crate::ANDROID_EXTERNAL_DIR.get().is_some_and(|p|inside(p))\n}\n"
MHA_COMPACT = "\npub fn compact_begin(ui:&mut Ui,n:usize){\n    let width=((ui.available_width()-4.0*n.saturating_sub(1) as f32-1.0)/n.max(1) as f32).max(1.0);\n    ui.spacing_mut().item_spacing.x=4.0;\n    ui.data_mut(|d|d.insert_temp(egui::Id::unique(\"mha-list-action-width\"),width));\n}\npub fn compact_end(ui:&Ui){ui.data_mut(|d|d.insert_temp(egui::Id::unique(\"mha-list-action-width\"),0.0_f32));}\npub fn compact_active(ui:&Ui)->bool{compact_width(ui).is_some()}\nfn compact_width(ui:&Ui)->Option<f32>{\n    ui.data(|d|d.get_temp::<f32>(egui::Id::unique(\"mha-list-action-width\"))).filter(|w|*w>0.0)\n}\nfn compact_button(ui:&mut Ui,width:f32,label:&str,glyph:char,primary:bool)->Response{\n    let (r,hit)=ui.allocate_exact_size(vec2(width,38.0),Sense::click());\n    let hit=named(hit,label).on_hover_text(label);\n    let fg=if primary{theme::on_text()}else{theme::text()};\n    ui.painter().rect_filled(r.shrink(1.0),10.0,if primary{theme::text()}else{theme::glass(if hit.is_pointer_button_down_on(){0.23}else{0.10})});\n    icon_at(ui,r.center(),glyph,19.0_f32.min(width*0.56),fg);\n    hit\n}\n"
MHA_LIST_TOOLS = "\nfn mha_list_tools(ui:&mut Ui,find:&mut ListFind,sel:&mut Selection,page:&Page,tracks:&[Track],acts:&mut Vec<Action>){\n    if !tracks.is_empty(){\n        ui.horizontal(|ui|{\n            let sorting=!find.holding(page)&&!sort_options(page).is_empty();\n            widgets::compact_begin(ui,3+usize::from(sorting));\n            if pill(ui,crate::tr!(\"ui-play\"),Some(icon::PLAY),true).clicked(){acts.push(play_all(find,page,tracks));}\n            if pill(ui,crate::tr!(\"ui-shuffle\"),Some(icon::SHUFFLE),false).clicked(){acts.push(Action::Shuffle(tracks.to_vec()));}\n            select_pill(ui,sel,page);\n            if sorting{sort_pill(ui,find,page);}\n            widgets::compact_end(ui);\n        });\n        ui.add_space(6.0);\n        find_field(ui,find,sel,page,tracks);\n    }\n}\nfn mha_desktop_setting(tab:SettingsTab)->bool{\n    cfg!(target_os=\"android\") && matches!(tab,SettingsTab::Mini|SettingsTab::Shortcuts|SettingsTab::Discord|SettingsTab::AppIcon)\n}\n"
MHA_SETTINGS = "\n#[cfg(target_os=\"android\")]\nfn mha_download_settings(app:&mut App,ui:&mut Ui){\n    let current=crate::downloads::folder();\n    let folder_id=egui::Id::unique(\"mha-folder-draft\");\n    let base=crate::data_dir();\n    let external=crate::ANDROID_EXTERNAL_DIR.get().cloned();\n    let mut use_external=ui.data(|d|d.get_temp::<bool>(folder_id.with(\"external\"))).unwrap_or_else(||external.as_ref().is_some_and(|p|current.starts_with(p)));\n    let mut name=ui.data(|d|d.get_temp::<String>(folder_id)).unwrap_or_else(||current.file_name().map(|s|s.to_string_lossy().into_owned()).unwrap_or_else(||\"music\".to_owned()));\n    ui.label(\"Ubicación de nuevas descargas\");\n    ui.radio_value(&mut use_external,false,\"Almacenamiento privado interno\");\n    if external.is_some(){ui.radio_value(&mut use_external,true,\"Almacenamiento externo de la aplicación\");}else{use_external=false;}\n    ui.label(\"Nombre de carpeta\");\n    ui.text_edit_singleline(&mut name);\n    ui.data_mut(|d|{d.insert_temp(folder_id,name.clone());d.insert_temp(folder_id.with(\"external\"),use_external);});\n    if ui.button(\"Aplicar carpeta\").clicked(){\n        let name=name.trim();\n        if name.is_empty()||name==\".\"||name==\"..\"||name.contains(['/', '\\\\', '\\0']){\n            app.toast(\"Introduce un nombre de carpeta válido.\".to_owned());\n        }else{\n            let dir=if use_external{external.as_ref().unwrap_or(&base)}else{&base};\n            let dest=dir.join(name);\n            if crate::downloads::allowed_folder(&dest){\n                match std::fs::create_dir_all(&dest){\n                    Ok(())=>{crate::downloads::set_folder(dest);app.toast(\"Carpeta actualizada para nuevas descargas.\".to_owned());}\n                    Err(e)=>app.toast(format!(\"No se pudo crear la carpeta: {e}\")),\n                }\n            }\n        }\n    }\n    ui.label(egui::RichText::new(current.display().to_string()).size(12.0).color(theme::text_dim()));\n    ui.label(egui::RichText::new(\"Las descargas anteriores permanecen disponibles en su ubicación original.\").size(12.0).color(theme::text_dim()));\n    divider(ui);\n    let mut limit=crate::downloads::limit_gb();\n    ui.label(\"Límite de almacenamiento (GB)\");\n    if ui.add(egui::Slider::new(&mut limit,1..=500).suffix(\" GB\")).changed(){crate::downloads::set_limit_gb(limit);}\n    let now=ui.input(|i|i.time);\n    let id=egui::Id::unique(\"mha-download-usage\");\n    let (at,mut used)=ui.data(|d|d.get_temp::<(f64,u64)>(id)).unwrap_or((-10.0,0));\n    if now-at>=2.0{used=crate::downloads::used_bytes();ui.data_mut(|d|d.insert_temp(id,(now,used)));}\n    ui.label(format!(\"{:.2} GB utilizados de {} GB\",used as f64/1e9,limit));\n    ui.add(egui::ProgressBar::new((used as f64/(limit as f64*1e9)).clamp(0.,1.) as f32));\n    ui.label(\"Al alcanzar el límite no se guardan archivos nuevos; no se borran canciones automáticamente.\");\n    divider(ui);\n    ui.checkbox(&mut app.mobile_auto_download,\"Descargar canciones escuchadas (20 s)\");\n    ui.label(\"Actívalo solo para música que tienes autorización de guardar. No descarga archivos duplicados.\");\n    divider(ui);\n}\n"

# Music Mha: mobile presentation, local listening statistics and bounded downloads.
cargo = root / "Cargo.toml"
s = cargo.read_text()
s = change(s, 'label = "YTM Rust"', 'label = "Music Mha"')
cargo.write_text(s)
main = root / "src/main.rs"
s = main.read_text()
s = change(s, 'static ANDROID_DATA_DIR: OnceLock<std::path::PathBuf> = OnceLock::new();', '''static ANDROID_DATA_DIR: OnceLock<std::path::PathBuf> = OnceLock::new();
#[cfg(target_os = "android")]
static ANDROID_EXTERNAL_DIR: OnceLock<std::path::PathBuf> = OnceLock::new();''')
s = change(s, '    let _ = ANDROID_DATA_DIR.set(path);', '    let _ = ANDROID_DATA_DIR.set(path);\n    if let Some(p) = app.external_data_path() { let _ = ANDROID_EXTERNAL_DIR.set(p); }')
s = change(s, '    let run = eframe::run_native(\n        "ytm-rs",', '    let run = eframe::run_native(\n        "Music Mha",')
main.write_text(s)

# Keep existing index and files, but validate stored Android folder paths and
# enforce a byte quota before committing each file, including final tags.
downloads = root / "src/downloads.rs"
s = downloads.read_text()
s = change(s, 'st.folder = if cfg!(target_os = "android") || folder.is_empty() { default_folder() } else { PathBuf::from(folder) };', '''st.folder = if folder.is_empty() { default_folder() } else { PathBuf::from(folder) };
    #[cfg(target_os = "android")]
    if !allowed_folder(&st.folder) { st.folder = default_folder(); }''')
s = change(s, '    std::fs::create_dir_all(&folder)?;\n    // Opus comes as WebM', '''    let folder = if cfg!(target_os = "android") && per_list() {
        // Existing entries stay where they are so a re-save doesn't orphan a file.
        if let Some((path,_)) = &mine {
            path.parent().map(Path::to_path_buf).unwrap_or(folder)
        } else {
            let artist = safe_name(t.artists.first().map(|a|a.name.as_str()).unwrap_or("Artista desconocido"),90);
            let album = safe_name(t.album.as_ref().map(|a|a.name.as_str()).unwrap_or("Sin álbum"),90);
            folder_for_artist_album(&root,&artist,&album)
        }
    } else { folder };
    std::fs::create_dir_all(&folder)?;
    // Opus comes as WebM''')
# Root is moved by the existing None branch, so retain a clone before that match.
s = change(s, '(None, None) => (root, None),', '(None, None) => (root.clone(), None),')
s = change(s, '    std::fs::write(&part, &audio)?;\n    let tagged = match ext {', '''    let replacing=if mine.as_ref()==Some(&path){std::fs::metadata(&path).map_or(0,|m|m.len())}else{0};
    mha_quota(audio.len() as u64,replacing)?;
    std::fs::write(&part, &audio)?;
    let tagged = match ext {''')
s = change(s, '    std::fs::rename(&part, &path)?;\n    drop(_writing);', '''    if let Err(e)=mha_quota(std::fs::metadata(&part)?.len(),replacing){
        let _=std::fs::remove_file(&part);
        return Err(e);
    }
    std::fs::rename(&part, &path)?;
    drop(_writing);''')
downloads.write_text(s+MHA_STORAGE+'''
fn folder_for_artist_album(root:&Path,artist:&str,album:&str)->PathBuf{
    root.join(if artist.is_empty(){"Artista desconocido"}else{artist}).join(if album.is_empty(){"Sin álbum"}else{album})
}
''')
(root / "src/ui/mobile_stats.rs").write_text(MHA_STATS)
mod = root / "src/ui/mod.rs"
s = mod.read_text()
s = change(s, 'mod playback;', 'mod playback;\nmod mobile_stats;')
s = change(s, '    Downloads,\n}\n\nimpl LibTab', '    Downloads,\n    Top100,\n}\n\nimpl LibTab')
s = change(s, 'const ALL: [Self; 9]', 'const ALL: [Self; 10]')
s = change(s, 'Self::History, Self::Uploads, Self::Downloads,', 'Self::History, Self::Uploads, Self::Downloads, Self::Top100,')
s = change(s, '            Self::Downloads => crate::tr!("settings-downloads"),', '            Self::Downloads => crate::tr!("settings-downloads"),\n            Self::Top100 => "Top 100",')
s = change(s, 'Page::Library(t) if !logged_in && *t != LibTab::Downloads => Page::Home,', 'Page::Library(t) if !logged_in && !matches!(t, LibTab::Downloads|LibTab::Top100) => Page::Home,')
s = change(s, 'pub struct App {', 'pub struct App {\n    mobile_stats: mobile_stats::Stats,\n    mobile_auto_download: bool,')
s = change(s, '        let mut app = Self {', '''        let mobile_stats=mobile_stats::Stats::load(backend.data_dir().join("mha-listening.json"));
        crate::downloads::set_limit_gb(get("mha_limit_gb").and_then(|v|v.parse().ok()).unwrap_or(50));
        let mut app = Self {
            mobile_stats,
            mobile_auto_download: get("mha_auto_download").is_some_and(|v|v=="1"),''')
s = change(s, 'get("download_folder_per_list").is_some_and(|v| v == "1"),', 'get("download_folder_per_list").map_or(cfg!(target_os = "android"),|v|v=="1"),')
s = change(s, '            Page::Library(_) if self.logged_in => Some(Req::Library),', '            Page::Library(LibTab::Top100) => None,\n            Page::Library(_) if self.logged_in => Some(Req::Library),')
s = change(s, '            Page::Library(LibTab::Downloads) => true,', '            Page::Library(LibTab::Downloads | LibTab::Top100) => true,')
s = change(s, '        self.pump(ctx, now);', '''        self.pump(ctx, now);
        #[cfg(target_os = "android")]
        {
            let track=self.current().cloned();
            let active=self.audio.status.started(self.generation)&&!self.buffering&&self.resume_at.is_none()&&self.seek_drag.is_none();
            let pos=self.audio.status.position_smooth().as_millis() as u64;
            if let Some(t)=self.mobile_stats.tick(track,self.generation,pos,active){
                if self.mobile_auto_download && !crate::downloads::is_listed(&t) && !self.jam.guest(){
                    self.actions.push(Action::Download(t));
                }
            }
        }''')
s = change(s, '        storage.set_string("download_folder_per_list", b(crate::downloads::per_list()));', '''        storage.set_string("download_folder_per_list", b(crate::downloads::per_list()));
        storage.set_string("mha_limit_gb",crate::downloads::limit_gb().to_string());
        storage.set_string("mha_auto_download",b(self.mobile_auto_download));''')
s = change(s, 'return if self.np_open && self.current().is_some() { 128.0 } else { 76.0 };', 'return if self.mobile_inline_player() { 0.0 } else if self.np_open && self.current().is_some() { 128.0 } else { 76.0 };')
s = change(s, '    fn bar_height(&self) -> f32 {', '''    fn mobile_inline_player(&self)->bool {
        cfg!(target_os="android") && self.np_open && self.current().is_some() && self.np_tab != NpTab::Lyrics && self.shown_video().is_none()
    }
    fn bar_height(&self) -> f32 {''')
s = change(s, '        if !self.fullscreen {\n            let pages = theme::set_mode(&ctx, bar_light);', '        if !self.fullscreen && !self.mobile_inline_player() {\n            let pages = theme::set_mode(&ctx, bar_light);')
mod.write_text(s)

playback = root / "src/ui/playback.rs"
s = playback.read_text()
s = change(s, '        let swap = std::mem::take(&mut self.resume_as_song) || swap;', '        let swap = std::mem::take(&mut self.resume_as_song) || swap;\n        if report && !swap && at.is_zero() { self.mobile_stats.reset(); }')
s = change(s, '        self.generation = generation;', '        self.generation = generation;\n        self.mobile_stats.reset();')
playback.write_text(s)
find = root / "src/ui/find.rs"
s = find.read_text()
s = change(s, 'let w = ui.available_width().min(BOX_W);', 'let w = if cfg!(target_os="android") {ui.available_width()} else {ui.available_width().min(BOX_W)};')
s = change(s, '        Page::Library(LibTab::Downloads) => "downloads",', '        Page::Library(LibTab::Downloads) => "downloads",\n        Page::Library(LibTab::Top100) => "mha-top100",')
find.write_text(s)

# Use compact action icons only within song lists, keeping original actions.
widgets = root / "src/ui/widgets.rs"
s = widgets.read_text()
s = change(s, 'pub fn pill(ui: &mut Ui, label: &str, glyph: Option<char>, primary: bool) -> Response {\n', '''pub fn pill(ui: &mut Ui, label: &str, glyph: Option<char>, primary: bool) -> Response {
    if let Some(w)=compact_width(ui) { return compact_button(ui,w,label,glyph.unwrap_or(icon::LIST_PLUS),primary); }
''')
s = change(s, 'pub fn more_pill(ui: &mut Ui, name: &str) -> Response {\n', '''pub fn more_pill(ui: &mut Ui, name: &str) -> Response {
    if let Some(w)=compact_width(ui) {return compact_button(ui,w,name,icon::ELLIPSIS_VERTICAL,false);}
''')
widgets.write_text(s+MHA_COMPACT)

pages = root / "src/ui/pages.rs"
s = pages.read_text()
s = change(s, 'let resp = pill(ui, &label, None, false);', 'let glyph = widgets::compact_active(ui).then_some(icon::LIST_MINUS);\n    let resp = pill(ui, &label, glyph, false);')
s = change(s, 'let resp = ui.add_enabled_ui(!busy, |ui| pill(ui, &label, None, false)).inner;', 'let resp = ui.add_enabled_ui(!busy, |ui| {let glyph=widgets::compact_active(ui).then_some(icon::LIST_MINUS);pill(ui, &label, glyph, false)}).inner;')
# Sorting joins the existing action row; the find box is below it at full width.
s = change(s, '        ui.vertical(|ui| {\n            match page {\n                Page::Playlist(id) if !saved.is_empty() => saved_sort_pill(ui, find, page, id, saved, busy, sorting, acts),\n                _ => sort_pill(ui, find, page),\n            }\n            find_field(ui, find, sel, page, tracks);\n        });', '        find_field(ui, find, sel, page, tracks);')
s = change(s, '                    let target = if is_album { Target::Album(id.to_owned()) } else { Target::Playlist(id.to_owned()) };\n                    play_pill', '''                    let target = if is_album { Target::Album(id.to_owned()) } else { Target::Playlist(id.to_owned()) };
                    let has_sort=!find.holding(page)&&(!c.sorts.is_empty()||!sort_options(page).is_empty());
                    if mobile {
                        let save=app.logged_in&&!matches!(id,"LM"|"SE")&&(if is_album{c.save_id.is_some()}else{!c.owned});
                        let n=3+2*usize::from(!tracks.is_empty())+usize::from(save)+usize::from(run.is_some()||downloaded||!tracks.is_empty())+usize::from(has_sort);
                        widgets::compact_begin(ui,n);
                    }
                    play_pill''')
# End of the more menu, before the row closes.
s = change(s, '                    });\n                });\n                if beside {\n                    find_tools(ui, find, selection, page, tracks, &c.sorts, busy, sorting, acts, true);', '''                    });
                    if mobile {
                        if has_sort {
                            match page{
                                Page::Playlist(id) if !c.sorts.is_empty()=>saved_sort_pill(ui,find,page,id,&c.sorts,busy,sorting,acts),
                                _=>sort_pill(ui,find,page),
                            }
                        }
                        widgets::compact_end(ui);
                    }
                });
                if beside {
                    find_tools(ui, find, selection, page, tracks, &c.sorts, busy, sorting, acts, true);''')
s = change(s, 'let beside = full >= BUTTONS_W + tools_w;', 'let beside = !mobile && full >= BUTTONS_W + tools_w;')
s = change(s, '        Page::Library(LibTab::Downloads) => (crate::tr!("ui-newest-first"), true),', '        Page::Library(LibTab::Downloads) => (crate::tr!("ui-newest-first"), true),\n        Page::Library(LibTab::Top100) => ("Más escuchadas",false),')
s = change(s, '        Page::Library(LibTab::Downloads) => app.downloads.as_deref().map(|d| (d, false)),', '        Page::Library(LibTab::Downloads) => app.downloads.as_deref().map(|d| (d, false)),\n        Page::Library(LibTab::Top100) => Some((app.mobile_stats.top.as_slice(),false)),')
s = change(s, 'if !app.logged_in && tab != LibTab::Downloads {', 'if !app.logged_in && !matches!(tab,LibTab::Downloads|LibTab::Top100) {')
s = change(s, 'LibTab::Songs | LibTab::Saved | LibTab::History | LibTab::Uploads | LibTab::Downloads => unreachable!(),', 'LibTab::Songs | LibTab::Saved | LibTab::History | LibTab::Uploads | LibTab::Downloads | LibTab::Top100 => unreachable!(),')
s = change(s, '                    LibTab::Downloads=>(icon::DOWNLOAD,t.label()),', '                    LibTab::Downloads=>(icon::DOWNLOAD,t.label()),\n                    LibTab::Top100=>(icon::HISTORY,t.label()),')
s = change(s, '    match tab {\n        LibTab::History => {', '''    match tab {
        LibTab::Top100 => {
            ui.label(RichText::new("Mis Top 100").font(theme::bold(22.0)).color(theme::text()));
            ui.label(format!("{} canciones · Clasificación local",app.mobile_stats.top.len()));
            let songs=app.mobile_stats.top.clone();
            if songs.is_empty(){ui.label("Escucha una canción durante 20 segundos para comenzar.");return;}
            mha_list_tools(ui,&mut app.find,&mut app.selection,&app.page,&songs,&mut app.actions);
            ui.add_space(8.0);
            list(ui,&rows,&app.liked,&songs,true,|i,_|Some(i+1),ListCtx{sel:&mut app.selection,find:&app.find,drag:&mut app.row_drag,movable:false,page:&app.page,own:false},&mut app.actions);
        }
        LibTab::History => {''')
# The history row has an expression closure (no braces), unlike the other
# library rows. Accept exactly one of the known layout variants.
history_rows = [
    '            ui.horizontal(|ui| find_box_right(ui, &mut app.find, &mut app.selection, &app.page, h));',
    '            ui.horizontal_wrapped(|ui| find_box_right(ui, &mut app.find, &mut app.selection, &app.page, h));',
]
history_matches = [row for row in history_rows if s.count(row) == 1]
if len(history_matches) != 1:
    raise RuntimeError("Unexpected history row: expected one layout variant")
history_row = history_matches[0]
s = change(s, history_row, '            if cfg!(target_os="android"){mha_list_tools(ui,&mut app.find,&mut app.selection,&app.page,h,&mut app.actions);}else{' + history_row.strip() + '}')
# Existing library rows are still available to desktop. On Android use one
# compact row and a full-width find field for downloads, liked and saved songs.
a=s.index('        LibTab::Downloads => {\n            let Some(songs)')
b=s.index('            // Side by side',a)
old=s[a:b]
start=old.index('            ui.horizontal_wrapped(')
s=s[:a]+old[:start]+'''            if cfg!(target_os="android"){
                mha_list_tools(ui,&mut app.find,&mut app.selection,&app.page,songs,&mut app.actions);
            }else{
'''+old[start:]+'''            }
'''+s[b:]
a=s.index('            if !liked.is_empty() {',s.index('        LibTab::Songs | LibTab::Saved => {'))
b=s.index('            list(ui, &rows, &app.liked, liked,',a)
old=s[a:b]
s=s[:a]+'''            if cfg!(target_os="android"){
                mha_list_tools(ui,&mut app.find,&mut app.selection,&app.page,liked,&mut app.actions);
            }else{
'''+old+'''            }
'''+s[b:]
a=s.index('        LibTab::Uploads => {',s.index('fn library(app:'))
b=s.index('            ui.add_space(6.0);',a)
old=s[a:b]; start=old.index('            ui.horizontal_wrapped(')
s=s[:a]+old[:start]+'''            if cfg!(target_os="android"){
                if let Some(up)=&app.uploads{
                    mha_list_tools(ui,&mut app.find,&mut app.selection,&app.page,up,&mut app.actions);
                }
            }else{
'''+old[start:]+'''            }
'''+s[b:]
# Remove desktop-only categories in both navigation and search.
s = change(s, '            for &tab in tabs {\n                let selected', '            for &tab in tabs {\n                if mha_desktop_setting(tab){continue;}\n                let selected')
s = change(s, '                for tab in SettingsTab::ALL {\n                    FILTER', '                for tab in SettingsTab::ALL {\n                    if mha_desktop_setting(tab){continue;}\n                    FILTER')
s = change(s, 'fn settings_tab(app: &mut App, ui: &mut Ui, tab: SettingsTab) {\n', 'fn settings_tab(app: &mut App, ui: &mut Ui, tab: SettingsTab) {\n    if mha_desktop_setting(tab){return;}\n')
s = change(s, '            settings_window(app, ui);', '            if !cfg!(target_os="android"){settings_window(app, ui);}')
s = change(s, '            settings_updates(app, ui);', '            if !cfg!(target_os="android"){settings_updates(app, ui);}')
s = change(s, '        let folder = crate::downloads::folder().display().to_string();\n        setting_row(ui, tr!("settings-download-folder"), Some(&folder), |ui| {', '''        #[cfg(target_os="android")]
        mha_download_settings(app,ui);
        #[cfg(not(target_os="android"))]
        {
        let folder = crate::downloads::folder().display().to_string();
        setting_row(ui, tr!("settings-download-folder"), Some(&folder), |ui| {''')
s = change(s, '        });\n        divider(ui);\n        setting_row(ui, tr!("settings-download-liked"),', '        });\n        }\n        divider(ui);\n        setting_row(ui, tr!("settings-download-liked"),')
s = change(s, 'setting_row(ui, tr!("settings-folder-per-list"), Some(tr!("settings-folder-per-list-desc")), |ui| {', 'setting_row(ui, if cfg!(target_os="android"){"Carpetas por artista y álbum"}else{tr!("settings-folder-per-list")}, Some(if cfg!(target_os="android"){"Artista / Álbum / Canción (nuevas descargas)"}else{tr!("settings-folder-per-list-desc")}), |ui| {')
pages.write_text(s+MHA_LIST_TOOLS+MHA_SETTINGS)

# Scrollable player: artwork, actions, animated transport and the original
# queue are in the same vertical scroll area. Lyrics keep a fixed transport.
shell = root / "src/ui/shell.rs"
s = shell.read_text()
s = change(s, 'fn mobile_full_transport(app: &mut App, ui: &mut Ui) {','pub(super) fn mobile_full_transport(app: &mut App, ui: &mut Ui) {')
a=s.index('pub fn queue_list(')
b=s.index('\n}',a)+2
part=s[a:b]
part=change(part,'    area.show(ui, |ui| {','    let mut draw = |ui: &mut Ui| {')
part=change(part,'    });\n    ui.data_mut(|d| d.insert_temp(egui::Id::unique("in-queue"), false));','    };\n    if salt=="android-player-scroll" { draw(ui); } else { area.show(ui,draw); }\n    ui.data_mut(|d| d.insert_temp(egui::Id::unique("in-queue"), false));')
s=s[:a]+part+s[b:]
shell.write_text(s)
np = root / "src/ui/nowplaying.rs"
s = np.read_text()
s = change(s,'            if t >= 1.0 {\n                super::bar_swipe::swipe(app, ctx, rect, "now-playing", Some(sheet_id));','            if t >= 1.0 && !cfg!(target_os="android") {\n                super::bar_swipe::swipe(app, ctx, rect, "now-playing", Some(sheet_id));')
# Map former queue-tab requests to the new position below the transport.
s = change(s, '        let head = Rect::from_min_size(area.min, vec2(area.width(), 88.0));', '''        if app.np_tab==NpTab::UpNext{
            app.np_tab=NpTab::Art;
            ui.data_mut(|d|d.insert_temp(egui::Id::unique("mha-scroll-queue"),true));
        }
        let head = Rect::from_min_size(area.min, vec2(area.width(), 88.0));''')
a=s.index('            for (tab, label) in [(NpTab::Art, if crate::i18n::current()')
b=s.index('                if ui.selectable_label',a)
s=s[:a]+'''            for (tab, label) in [(NpTab::Art, if crate::i18n::current().starts_with("es") {"Reproductor"}else{"Player"}),(NpTab::Lyrics,crate::tr!("settings-lyrics"))] {
'''+s[b:]
s = change(s, '                _=>app.np_tab=NpTab::UpNext,', '                _=>{app.np_tab=NpTab::Art;ui.data_mut(|d|d.insert_temp(egui::Id::unique("mha-scroll-queue"),true));},')
s = change(s, '        let side=(w-42.0).min(content.height()-162.0).max(48.0).min(w);\n        child.vertical_centered(|ui|{', '''        let side=(w*0.72).min(250.0).max(48.0).min(w);
        egui::ScrollArea::vertical().id_salt("mha-player-scroll").auto_shrink(false).show(&mut child,|child|{
        child.vertical_centered(|ui|{''')
s = change(s, '            ui.add_space(((content.height()-side-150.0)*0.35).clamp(0.0,32.0));', '            ui.add_space(6.0);')
s = change(s, '        mobile_song_actions(app,&mut child,track);\n        return;', '''        mobile_song_actions(app,child,track);
        child.add_space(4.0);
        let (transport,_)=child.allocate_exact_size(vec2(child.available_width(),113.0),Sense::hover());
        let mut bar=child.new_child(egui::UiBuilder::new().max_rect(transport));
        bar.set_clip_rect(transport.intersect(child.clip_rect()));
        super::shell::mobile_full_transport(app,&mut bar);
        child.add_space(12.0);
        child.separator();
        child.add_space(6.0);
        let title=child.label(egui::RichText::new(crate::tr!("ui-up-next")).font(theme::bold(20.0)).color(theme::text()));
        let jump=child.data(|d|d.get_temp::<bool>(egui::Id::unique("mha-scroll-queue"))).unwrap_or(false);
        if jump{title.scroll_to_me(Some(egui::Align::Min));child.data_mut(|d|d.insert_temp(egui::Id::unique("mha-scroll-queue"),false));}
        super::shell::queue_list(app,child,"android-player-scroll");
        child.add_space(20.0);
        });
        return;''')
# Only use the desktop fallback on tiny or landscape windows where the fixed
# transport is still present; the normal portrait path is entirely scrollable.
s = change(s, '    if content.height()<120.0 || (content.width()>content.height()*1.65 && app.np_tab==NpTab::Art){', '    if !app.mobile_inline_player() && (content.height()<120.0 || (content.width()>content.height()*1.65 && app.np_tab==NpTab::Art)){')
np.write_text(s)
