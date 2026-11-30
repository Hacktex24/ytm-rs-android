//! Android interface and local favorites, using upstream Track.
mod locale { pub struct Locale {pub hl: &'static str} pub const ENGLISH:Locale=Locale{hl:"en"}; }
#[allow(dead_code)] mod model;
mod search;
use model::Track;
use std::{path::PathBuf,sync::mpsc};
#[cfg(target_os="android")]
#[unsafe(no_mangle)]
fn android_main(app:winit::platform::android::activity::AndroidApp){
    android_logger::init_once(android_logger::Config::default().with_max_level(log::LevelFilter::Info));
    let storage=app.internal_data_path().map(|p|p.join("favorites.json"));
    let options=eframe::NativeOptions{android_app:Some(app),renderer:eframe::Renderer::Glow,..Default::default()};
    if let Err(e)=eframe::run_native("YTM Rust",options,Box::new(move|cc|{
        let mut style=(*cc.egui_ctx.global_style()).clone();
        style.visuals=egui::Visuals::dark();
        style.visuals.selection.bg_fill=egui::Color32::from_rgb(180,32,60);
        style.spacing.item_spacing=egui::vec2(8.,8.);
        cc.egui_ctx.set_global_style(style);
        Ok(Box::new(Mobile::new(storage.clone())))
    })){log::error!("YTM Android: {e}")}
}
type SearchResult=Result<Vec<Track>,String>;
struct Mobile{page:usize,query:String,results:Vec<Track>,favorites:Vec<Track>,selected:Option<Track>,storage:Option<PathBuf>,rx:Option<mpsc::Receiver<SearchResult>>,status:String}
impl Mobile{
    fn new(storage:Option<PathBuf>)->Self{
        let favorites=storage.as_ref().and_then(|p|std::fs::read(p).ok()).and_then(|b|serde_json::from_slice(&b).ok()).unwrap_or_default();
        Self{page:0,query:String::new(),results:Vec::new(),favorites,selected:None,storage,rx:None,status:String::new()}
    }
    fn toggle(&mut self,t:&Track){
        if self.favorites.iter().any(|x|x.id==t.id){self.favorites.retain(|x|x.id!=t.id)}else{self.favorites.push(t.clone())}
        if let Some(p)=&self.storage{
            let result=(||->std::io::Result<()>{
                let bytes=serde_json::to_vec(&self.favorites).map_err(std::io::Error::other)?;
                let tmp=p.with_extension("tmp");std::fs::write(&tmp,bytes)?;std::fs::rename(tmp,p)
            })();
            if let Err(e)=result{self.status=format!("No se guardaron favoritos: {e}")}
        }
    }
    fn begin(&mut self,ctx:egui::Context){
        let q=self.query.trim().to_owned();if q.is_empty()||self.rx.is_some(){return}
        let(tx,rx)=mpsc::channel();self.rx=Some(rx);self.results.clear();self.status="Buscando en YouTube Music…".into();
        std::thread::spawn(move||{let _=tx.send(search::search(&q));ctx.request_repaint();});
    }
}
impl eframe::App for Mobile{
    fn ui(&mut self,ui:&mut egui::Ui,_frame:&mut eframe::Frame){
        let pending=self.rx.as_ref().map(|rx|rx.try_recv());
        match pending{
            Some(Ok(r))=>{self.rx=None;match r{Ok(v)=>{self.status=if v.is_empty(){"Sin resultados disponibles".into()}else{format!("{} resultados",v.len())};self.results=v},Err(e)=>self.status=e}},
            Some(Err(mpsc::TryRecvError::Disconnected))=>{self.rx=None;self.status="La búsqueda terminó inesperadamente".into()},
            _=>{}
        }
        egui::Panel::top("header").show(ui,|ui|{ui.add_space(28.);ui.horizontal(|ui|{ui.colored_label(egui::Color32::from_rgb(238,55,78),egui::RichText::new("▶").size(24.));ui.heading("YTM Rust");});ui.label("Android · v0.2 experimental");});
        egui::Panel::bottom("nav").show(ui,|ui|{
            if let Some(t)=self.selected.clone(){
                ui.strong(&t.title);ui.label(t.artist_line());
                ui.horizontal_wrapped(|ui|{
                    if ui.button("Abrir en YouTube Music ↗").clicked(){ui.ctx().open_url(egui::OpenUrl::new_tab(format!("https://music.youtube.com/watch?v={}",t.id)))}
                    let liked=self.favorites.iter().any(|x|x.id==t.id);
                    if ui.button(if liked{"Quitar favorito"}else{"Guardar favorito"}).clicked(){self.toggle(&t)}
                });
            }
            ui.separator();
            ui.horizontal(|ui|{let w=((ui.available_width()-16.)/3.).max(60.);for(i,label)in["Inicio","Buscar","Biblioteca"].iter().enumerate(){if ui.add_sized([w,44.],egui::Button::new(*label).selected(self.page==i)).clicked(){self.page=i}}});
            ui.add_space(16.);
        });
        egui::CentralPanel::default().show(ui,|ui|{
            if self.page==0{
                ui.heading("Tu música");ui.label("Explora canciones y guarda tus favoritas en este dispositivo.");
                if ui.add_sized([ui.available_width(),48.],egui::Button::new("Buscar canciones")).clicked(){self.page=1}
                ui.label("La reproducción interna y el inicio de sesión aún no están integrados. Los enlaces abren YouTube Music.");
            }
            if self.page==1{
                ui.heading("Buscar");
                let field=ui.add(egui::TextEdit::singleline(&mut self.query).hint_text("Canción o artista").desired_width(ui.available_width()));
                let enter=field.lost_focus()&&ui.input(|i|i.key_pressed(egui::Key::Enter));
                if ui.add_enabled(self.rx.is_none()&&!self.query.trim().is_empty(),egui::Button::new("Buscar en línea")).clicked()||enter{self.begin(ui.ctx().clone());}
                if self.rx.is_some(){ui.spinner();ui.ctx().request_repaint_after(std::time::Duration::from_millis(200));}
            }
            if self.page==2{ui.heading("Favoritos locales");if self.favorites.is_empty(){ui.label("Todavía no tienes favoritos.");}}
            if !self.status.is_empty()&&self.page!=0{ui.label(&self.status);}
            let rows=if self.page==1{self.results.clone()}else{self.favorites.clone()};
            egui::ScrollArea::vertical().show(ui,|ui|{
                for t in rows{
                    let liked=self.favorites.iter().any(|x|x.id==t.id);
                    ui.horizontal(|ui|{
                        let w=(ui.available_width()-52.).max(80.);
                        if ui.add_sized([w,52.],egui::Button::new(format!("{}\n{}",t.title,t.artist_line()))).clicked(){self.selected=Some(t.clone())}
                        if ui.add_sized([44.,48.],egui::Button::new(if liked{"♥"}else{"♡"})).clicked(){self.toggle(&t)}
                    });
                }
            });
        });
    }
}
