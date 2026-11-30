//! First native Android UI integration of the upstream model.
mod locale {
    pub struct Locale { pub hl: &'static str }
    pub const ENGLISH: Locale = Locale { hl: "en" };
}
#[allow(dead_code)]
mod model;
use model::Track;
#[cfg(target_os = "android")]
#[unsafe(no_mangle)]
fn android_main(app: winit::platform::android::activity::AndroidApp) {
    android_logger::init_once(android_logger::Config::default().with_max_level(log::LevelFilter::Info));
    let options = eframe::NativeOptions { android_app: Some(app), renderer: eframe::Renderer::Glow, ..Default::default() };
    if let Err(e) = eframe::run_native("YTM Rust", options, Box::new(|cc| {
        cc.egui_ctx.set_visuals(egui::Visuals::dark());
        Ok(Box::new(Mobile::new()))
    })) { log::error!("YTM Android: {e}"); }
}
struct Mobile { page: usize, query: String, tracks: Vec<Track>, selected: Option<usize> }
impl Mobile {
    fn new() -> Self {
        let tracks = ["Pista de prueba 1", "Pista de prueba 2", "Pista de prueba 3"].into_iter().enumerate().map(|(i, title)| Track {
            id: format!("demo-{i}"), title: title.into(), artists: vec![model::Link { name: "Datos ficticios".into(), id: None }], duration: Some(180), ..Default::default()
        }).collect();
        Self { page: 0, query: String::new(), tracks, selected: None }
    }
}
impl eframe::App for Mobile {
    fn ui(&mut self, ui: &mut egui::Ui, _frame: &mut eframe::Frame) {
        egui::Panel::top("header").show(ui, |ui| {
            ui.add_space(32.0);
            ui.heading("YTM Rust / Android");
            ui.label("Prototipo nativo · sin reproducción ni conexión");
            ui.add_space(8.0);
        });
        egui::Panel::bottom("nav").show(ui, |ui| {
            if let Some(i) = self.selected { ui.label(format!("Seleccionada: {} (sin audio)", self.tracks[i].title)); }
            ui.horizontal_wrapped(|ui| {
                for (i, label) in ["Inicio", "Buscar", "Biblioteca"].iter().enumerate() {
                    if ui.add_sized([90., 44.], egui::Button::new(*label).selected(self.page == i)).clicked() { self.page = i; }
                }
            });
            ui.add_space(20.0);
        });
        egui::CentralPanel::default().show(ui, |ui| {
            if self.page == 1 { ui.text_edit_singleline(&mut self.query); }
            ui.heading(match self.page { 0 => "Inicio", 1 => "Buscar en datos de prueba", _ => "Biblioteca de prueba" });
            egui::ScrollArea::vertical().show(ui, |ui| {
                for (i, t) in self.tracks.iter().enumerate() {
                    if self.page == 1 && !format!("{} {}", t.title, t.artist_line()).to_lowercase().contains(&self.query.to_lowercase()) { continue; }
                    if ui.add_sized([ui.available_width(), 54.], egui::Button::new(format!("{}\n{}", t.title, t.artist_line()))).clicked() { self.selected = Some(i); }
                }
            });
        });
    }
}
