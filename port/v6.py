from pathlib import Path
import sys
root=Path(sys.argv[1])
def edit(name,fn):
 p=root/name
 s=p.read_text()
 t=fn(s)
 assert t!=s,name
 p.write_text(t)
edit("Cargo.toml",lambda s:s.replace('version = "0.5.15"','version = "0.6.0"',1))
edit('mha-native/repackage.py',lambda s:s.replace('tree.write(work/', 'm.set(a("versionName"),"0.6.0")\nm.set(a("versionCode"),str(max(600,int(m.get(a("versionCode"),"0"))+1)))\ntree.write(work/'))
edit('src/main.rs',lambda s:s+'\n#[cfg(target_os="android")] mod catalog60;\n')
(root/'src/catalog60.rs').write_text(r'''
use crate::model::Track;
use std::{sync::{Arc,Mutex},collections::HashMap};
use rusqlite::{Connection,params};
type Stamp=(u64,usize);
type Tracks=Arc<Vec<Track>>;
static DATA:Mutex<Option<(Stamp,Tracks,bool)>>=Mutex::new(None);
static BUILD:Mutex<()>=Mutex::new(());
fn open()->rusqlite::Result<Connection>{Connection::open(crate::data_dir().join("catalog60.sqlite"))}
fn update(items:&mut [Track])->anyhow::Result<()>{
 let mut db=open()?;
 db.execute_batch("PRAGMA journal_mode=WAL;CREATE TABLE IF NOT EXISTS song(id TEXT PRIMARY KEY,added INTEGER,body TEXT);CREATE INDEX IF NOT EXISTS by_date ON song(added DESC);CREATE VIRTUAL TABLE IF NOT EXISTS lookup USING fts5(body,tokenize='unicode61 remove_diacritics 2');")?;
 let tx=db.transaction()?;
 let mut dates=HashMap::new();
 {
 let mut stmt=tx.prepare("SELECT id,added FROM song")?;
 for row in stmt.query_map([],|r|Ok((r.get::<_,String>(0)?,r.get::<_,i64>(1)?)))?{let(k,v)=row?;dates.insert(k,v);}
 }
 let mut missing=dates.keys().cloned().collect::<std::collections::HashSet<_>>();
 {
 let mut put=tx.prepare_cached("INSERT INTO song(id,added,body) VALUES(?,?,?) ON CONFLICT(id) DO UPDATE SET body=excluded.body WHERE body<>excluded.body")?;
 let mut index=tx.prepare_cached("INSERT OR REPLACE INTO lookup(rowid,body) SELECT rowid,body FROM song WHERE id=?")?;
 for (n,t) in items.iter().enumerate(){
 missing.remove(&t.id);
 let date=*dates.entry(t.id.clone()).or_insert_with(||crate::downloads::path(&t.id).and_then(|p|p.metadata().ok()?.modified().ok()).and_then(|d|d.duration_since(std::time::UNIX_EPOCH).ok()).map(|d|d.as_millis() as i64).unwrap_or(n as i64));
 let body=format!("{} {} {}",t.title,t.artist_line(),t.album.as_ref().map(|a|a.name.as_str()).unwrap_or(""));
 if put.execute(params![&t.id,date,body])?>0{index.execute([&t.id])?;}
 }
 }
 for k in missing{tx.execute("DELETE FROM lookup WHERE rowid=(SELECT rowid FROM song WHERE id=?)",[&k])?;tx.execute("DELETE FROM song WHERE id=?",[&k])?;}
 tx.commit()?;
 items.sort_unstable_by(|a,b|dates[&b.id].cmp(&dates[&a.id]).then_with(||a.id.cmp(&b.id)));
 Ok(())
}
pub fn load()->Tracks{
 let _lock=BUILD.lock().unwrap();
 let stamp=(crate::downloads::looks(),crate::downloads::saves());
 if let Some((s,v,_))=&*DATA.lock().unwrap(){if *s==stamp{return v.clone()}}
 let mut items=crate::downloads::mha_indexed();
 let ok=update(&mut items).map_err(|e|log::warn!("catalog: {e}")).is_ok();
 let v=Arc::new(items);*DATA.lock().unwrap()=Some((stamp,v.clone(),ok));v
}
pub fn current()->Option<Tracks>{DATA.lock().unwrap().as_ref().map(|x|x.1.clone())}
pub fn find(q:&str,items:&Tracks)->Vec<usize>{
 let search=||->anyhow::Result<Vec<usize>>{
 anyhow::ensure!(DATA.lock().unwrap().as_ref().is_some_and(|x|x.2&&Arc::ptr_eq(&x.1,items)));
 let expr=q.split_whitespace().map(|x|format!("\"{}\"*",x.replace('"',"\"\""))).collect::<Vec<_>>().join(" AND ");
 let db=open()?;let mut stmt=db.prepare("SELECT song.id FROM lookup JOIN song ON song.rowid=lookup.rowid WHERE lookup MATCH ?")?;
 let ids=stmt.query_map([expr],|r|r.get::<_,String>(0))?.collect::<Result<std::collections::HashSet<_>,_>>()?;
 Ok(items.iter().enumerate().filter(|(_,t)|ids.contains(&t.id)).map(|(i,_)|i).collect())
 };
 search().unwrap_or_else(|_|items.iter().enumerate().filter(|(_,t)|{let s=format!("{} {} {}",t.title,t.artist_line(),t.album.as_ref().map(|a|a.name.as_str()).unwrap_or("")).to_lowercase();q.split_whitespace().all(|w|s.contains(w))}).map(|(i,_)|i).collect())
}
'''.replace('anyhow::ensure!(DATA.lock().unwrap().as_ref().is_some_and(|x|x.2&&Arc::ptr_eq(&x.1,items)));','anyhow::ensure!(DATA.lock().unwrap().as_ref().is_some_and(|x|x.2&&Arc::ptr_eq(&x.1,items)));'))
def pages(s):
 s=s.replace('std::sync::Arc::new(crate::downloads::mha_indexed())','crate::catalog60::load()')
 a=s.index('    type SearchIndex=',s.index('fn mha_local_search('));b=s.index('    ui.heading(format!("Canciones',a)
 s=s[:a]+'''    type Hits=std::sync::Arc<Vec<usize>>;
    let cache=egui::Id::new(("local-search-60",&query,std::sync::Arc::as_ptr(&tracks) as usize));
    if tracks.is_empty(){ui.label("Sin canciones locales disponibles");return}
    let hits=match ui.ctx().data(|d|d.get_temp::<Option<Hits>>(cache)){
        Some(Some(h))=>h,
        Some(None)=>{ui.spinner();return},
        None=>{
            let c=ui.ctx().clone();let v=tracks.clone();let q=query.clone();
            c.data_mut(|d|d.insert_temp(cache,None::<Hits>));
            std::thread::spawn(move||{let h=crate::catalog60::find(&q,&v);c.data_mut(|d|d.insert_temp(cache,Some(std::sync::Arc::new(h))));c.request_repaint();});
            ui.spinner();return
        }
    };
'''+s[b:]
 a=s.index('    let query=',s.index('fn mha_download_grid('));b=s.index('    ui.label(format!',a)
 s=s[:a]+'''    let tracks=mha_tracks_cached(ui.ctx());
'''+s[b:]
 s=s.replace('let t=tracks[i];','let t=&tracks[i];').replace('tracks.iter().map(|t|(*t).clone()).collect(),i','tracks.as_ref().clone(),i')
 s=s.replace('if tracks.is_empty()&&crate::downloads::looks()>0','if tracks.is_empty()&&crate::catalog60::current().is_none()')
 s=s.replace('let mut feed=Vec::new();','let mut feed=Vec::new();',1)
 a=s.index('            let mut mixes=Vec::new();',s.index('fn mha_home('))
 s=s[:a]+'''            let picks=mha_sample(tracks.len(),12,seed.rotate_left(19)^stamp.5).into_iter().map(|i|local(tracks[i].clone())).collect();
            feed.push(MhaHomeShelf::Songs("new-picks-60","Selección para ti",picks));
'''+s[a:]
 s=s.replace('    super::mha_native::mha_car_quality_settings(ui,app);','    settings_section(ui,"Video local",None,None,|ui|super::mha_native::mha_car_quality_settings(ui,app));').replace('    super::mha_native::mha_lyrics_screen_settings(ui);','    settings_section(ui,"Pantalla y letras",None,None,|ui|super::mha_native::mha_lyrics_screen_settings(ui));').replace('            mha_download_settings(app,ui);','            settings_section(ui,"Almacenamiento y descargas",None,None,|ui|mha_download_settings(app,ui));')
 return s
edit('src/ui/pages.rs',pages)
edit('src/ui/mha_local.rs',lambda s:s.replace('let mut all=crate::downloads::mha_indexed();all.sort_unstable_by(|a,b|a.id.cmp(&b.id));','let all=crate::catalog60::current()?;'))
edit('src/ui/mha_native.rs',lambda s:s.replace('if ui.checkbox(&mut value,label).changed(){','let prior=value;super::pages::setting_row(ui,label,None,|ui|{super::pages::toggle(ui,&mut value,label);});if value!=prior{').replace('if ui.checkbox(&mut mobile,"Permitir datos móviles al subir a Drive").changed(){','let was=mobile;super::pages::setting_row(ui,"Subir con datos móviles",None,|ui|{super::pages::toggle(ui,&mut mobile,"Datos móviles");});if mobile!=was{'))
edit('src/mha_library.rs',lambda s:s.replace('for t in crate::downloads::mha_indexed(){','let catalog=crate::catalog60::load();let mut ranks=std::collections::HashMap::new();for (rank,t) in catalog.iter().enumerate(){').replace('let p=groups.entry(id.clone())','ranks.entry(id.clone()).or_insert(rank);let p=groups.entry(id.clone())').replace('out.sort_by_key(|p|p.title.to_lowercase());out','out.sort_by_key(|p|ranks.get(&p.id).copied().unwrap_or(usize::MAX));out'))
def video(s):
 s=s.replace('if let Some(tex)=video_frame(app,ui.ctx(),v){egui::Image::from_texture(&tex).corner_radius(12.0)', 'if surface60(app,ui,v,art,false){}else if let Some(tex)=video_frame(app,ui.ctx(),v){egui::Image::from_texture(&tex).corner_radius(12.0)')
 s=s.replace('    let frame=video_frame(app,ui.ctx(),video);','''    let showing=fresh||!app.playing()||app.seek_drag.is_some()||now-ui.ctx().data(|d|d.get_temp::<f64>(touched)).unwrap_or(now)<4.0;
    let vp=if showing{Rect::from_min_max(area.min+vec2(0.,(area.height()*0.19).clamp(38.,58.)),area.max-vec2(0.,(area.height()*0.29).clamp(66.,105.)))}else{area};
    let native=surface60(app,ui,video,vp,fit_fill);
    let frame=if native{None}else{video_frame(app,ui.ctx(),video)};
    if !native{''').replace('    let last=ui.ctx().data(|d|d.get_temp::<f64>(touched))','    }\n    let last=ui.ctx().data(|d|d.get_temp::<f64>(touched))').replace('let show=fresh||app.video_frame.is_none()','let show=fresh||(!native&&app.video_frame.is_none())')
 return s+r'''
#[cfg(target_os="android")]
fn surface60(app:&mut App,ui:&Ui,t:&crate::model::Track,r:Rect,fill:bool)->bool{
 let ctx=ui.ctx();let key=egui::Id::new("mha-surface60");
 let now=std::time::Instant::now();
 if let Some((id,at,ok))=ctx.data(|d|d.get_temp::<(String,std::time::Instant,bool)>(key)){
   if id==t.id&&at.elapsed().as_millis()<180{return ok}
 }
 let dir=crate::data_dir();
 let ok=(||->Option<()>{
    if r.width()<2.||r.height()<2.||!ui.clip_rect().contains_rect(r.shrink(2.)){return None}
    let stream=crate::video::mha_local_stream(&t.id)?;
    let path=stream.url.strip_prefix("mha-local-video:")?;
    if std::fs::read_to_string(dir.join("surface-failed")).ok().as_deref()==Some(path){return None}
    let k=ctx.pixels_per_point();
    let payload=serde_json::json!({"file":path,"x":r.left()*k,"y":r.top()*k,"w":r.width()*k,"h":r.height()*k,"play":app.playing(),"ms":app.audio.status.position_smooth().as_millis() as u64,"fill":fill});
    let tmp=dir.join("surface.tmp");std::fs::write(&tmp,payload.to_string()).ok()?;std::fs::rename(tmp,dir.join("surface.json")).ok()?;
    Some(())
 })().is_some();
 if ok{app.video=None;app.video_frame=None;ctx.request_repaint_after(std::time::Duration::from_millis(190));}
 ctx.data_mut(|d|d.insert_temp(key,(t.id.clone(),now,ok)));ok
}
'''
edit('src/ui/nowplaying.rs',video)
def java(s):
 s=s.replace('        mhaDrivePoll();','        mhaDrivePoll();surfaceTick();').replace('void onPause(){setLyricsScreen','void onPause(){surfaceClear();setLyricsScreen').replace('super.onCreate(state);','super.onCreate(state);file("surface-failed").delete();file("surface.json").delete();')
 return s[:s.rfind('}')]+r'''
    private android.view.TextureView screen60;
    private android.media.MediaPlayer player60;
    private String path60="";
    private boolean ready60;
    private long seek60;
    private void surfaceClear(){
        ready60=false;path60="";
        if(player60!=null){player60.release();player60=null;}
        if(screen60!=null){android.view.ViewParent p=screen60.getParent();if(p instanceof android.view.ViewGroup)((android.view.ViewGroup)p).removeView(screen60);screen60=null;}
    }
    private void surfaceFail(){
        try{MhaMediaService.atomic(file("surface-failed"),path60);}catch(Exception ignored){}
        surfaceClear();
    }
    private void surfaceTick(){
        File f=file("surface.json");
        if(!visible||!f.isFile()||Math.abs(System.currentTimeMillis()-f.lastModified())>850){if(screen60!=null)surfaceClear();return;}
        try{
            JSONObject j=MhaMediaService.read(f);if(j==null)return;
            String path=j.getString("file");
            if(!path.matches("/.+/[a-f0-9]{64}[.]mp4")||!new File(path).isFile()){path60=path;surfaceFail();return;}
            if(!path.equals(path60)){
                surfaceClear();path60=path;
                screen60=new android.view.TextureView(this);
                screen60.setClickable(false);screen60.setFocusable(false);
                screen60.setSurfaceTextureListener(new android.view.TextureView.SurfaceTextureListener(){
                    public void onSurfaceTextureAvailable(android.graphics.SurfaceTexture tex,int w,int h){
                        try{
                            android.media.MediaPlayer p=new android.media.MediaPlayer();player60=p;
                            android.view.Surface out=new android.view.Surface(tex);p.setSurface(out);out.release();p.setVolume(0f,0f);
                            p.setOnErrorListener((m,a,b)->{if(m==player60)surfaceFail();return true;});
                            p.setOnPreparedListener(m->{if(m==player60){ready60=true;seek60=0;surfaceTick();}});
                            p.setDataSource(path);p.prepareAsync();
                        }catch(Exception ex){surfaceFail();}
                    }
                    public boolean onSurfaceTextureDestroyed(android.graphics.SurfaceTexture t){return true;}
                    public void onSurfaceTextureUpdated(android.graphics.SurfaceTexture t){}
                    public void onSurfaceTextureSizeChanged(android.graphics.SurfaceTexture t,int w,int h){}
                });
                addContentView(screen60,new android.widget.FrameLayout.LayoutParams(1,1));
            }
            int w=Math.max(1,j.getInt("w")),h=Math.max(1,j.getInt("h"));
            android.view.ViewGroup.LayoutParams lp=screen60.getLayoutParams();
            if(lp.width!=w||lp.height!=h){lp.width=w;lp.height=h;screen60.setLayoutParams(lp);}
            screen60.setX(j.getInt("x"));screen60.setY(j.getInt("y"));
            if(!ready60)return;
            android.media.MediaPlayer p=player60;
            int vw=p.getVideoWidth(),vh=p.getVideoHeight();
            if(vw>0&&vh>0){
                float sx=(float)w/vw,sy=(float)h/vh,scale=j.optBoolean("fill")?Math.max(sx,sy):Math.min(sx,sy);
                android.graphics.Matrix mx=new android.graphics.Matrix();mx.setScale(scale/sx,scale/sy,w/2f,h/2f);screen60.setTransform(mx);
            }
            int ms=j.optInt("ms");long clock=android.os.SystemClock.elapsedRealtime();
            if(ms>=p.getDuration()&&p.getDuration()>0){if(p.isPlaying())p.pause();return;}
            if(Math.abs(p.getCurrentPosition()-ms)>320&&clock-seek60>950){seek60=clock;p.seekTo(ms,android.media.MediaPlayer.SEEK_CLOSEST);}
            if(j.optBoolean("play")&&!p.isPlaying())p.start();else if(!j.optBoolean("play")&&p.isPlaying())p.pause();
        }catch(Exception e){surfaceFail();}
    }
}
'''
edit('mha-native/MhaActivity.java',java)
def queue(s):
 s=s.replace('pub struct Queue {','pub struct Queue {\n    lazy60:Option<(std::sync::Arc<Vec<Track>>,Vec<usize>,usize)>,').replace('Self { tracks: Vec::new(),','Self { lazy60:None,tracks: Vec::new(),')
 for name in ['replace','adopt','replace_shuffled','clear']:
    a=s.index('{',s.index('pub fn '+name+'('))+1;s=s[:a]+'self.lazy60=None;'+s[a:]
 return s+'''
impl Queue{
 pub(super) fn defer60(&mut self,items:std::sync::Arc<Vec<Track>>,order:Vec<usize>,end:usize){
    self.lazy60=Some((items,order,end));
 }
 pub(super) fn refill60(&mut self){
    if self.tracks.len()>self.index.unwrap_or(0)+24{return}
    let Some((all,order,pos))=self.lazy60.as_mut()else{return};
    let end=(*pos+96).min(order.len());
    for i in &order[*pos..end]{
      if let Some(t)=all.get(*i){if !self.hide_explicit||!t.explicit{self.tracks.push(t.clone());}}
    }
    *pos=end;if end>=order.len(){self.lazy60=None;}
 }
}
'''
edit('src/ui/queue.rs',queue)
edit('src/ui/mod.rs',lambda s:s.replace('        pace::frame(ctx);','        self.queue.refill60();\n        pace::frame(ctx);'))
def deferred(s):
 s=s.replace('if response.clicked(){app.actions.push(Action::Play(tracks.as_ref().clone(),i));}','if response.clicked(){queue60(app,tracks.clone(),(0..tracks.len()).collect(),i);}')
 s=s.replace('if response.clicked(){app.actions.push(Action::Play(hits.iter().filter_map(|i|tracks.get(*i).cloned()).collect(),i));}','if response.clicked(){queue60(app,tracks.clone(),hits.as_ref().clone(),i);}')
 return s+'''
fn queue60(app:&mut App,items:std::sync::Arc<Vec<crate::model::Track>>,order:Vec<usize>,at:usize){
    let lazy=order.len()>512&&!app.queue.shuffled()&&!app.jam.guest()&&!app.hide_explicit;
    let end=if lazy{(at+96).min(order.len())}else{order.len()};
    let begin=if lazy{at.saturating_sub(32)}else{0};
    let batch=order[begin..end].iter().map(|i|items[*i].clone()).collect();
    app.play_list(batch,at-begin);
    if end<order.len(){app.queue.defer60(items,order,end);}
}
'''
edit('src/ui/pages.rs',deferred)
edit('src/backend.rs',lambda s:s.replace('let (source, s) = self.resolve(video_id, Want::Play).await?;', 'anyhow::ensure!(!crate::proxy::local_only(),"Canción no disponible sin conexión");let (source, s) = self.resolve(video_id, Want::Play).await?;').replace('async fn song_version(&self, listed: &str, song_of: Option<&Track>, wait: std::time::Duration) -> Option<Track> {','async fn song_version(&self, listed: &str, song_of: Option<&Track>, wait: std::time::Duration) -> Option<Track> {if crate::proxy::local_only(){return song_of.cloned()}').replace('if mha_pair_paused()||mha_purge_busy()||crate::downloads::scanning()', 'if crate::proxy::local_only()||mha_pair_paused()||mha_purge_busy()||crate::downloads::scanning()'))
def sync(s):
 s=s.replace('pub fn mha_backup_now(){','pub fn mha_backup_now(){if reader60(){return}').replace('pub fn scan_existing(){','pub fn scan_existing(){if reader60(){refresh60(true);return}')
 s=s.replace('pub fn mha_prepare_backup(){','pub fn mha_prepare_backup(){if reader60(){refresh60(false);return}')
 s=s.replace('let Some(bytes)=std::fs::read(&path).ok().filter(|b|serde_json::from_slice::<serde_json::Value>(b).is_ok()).or_else(||crate::mha_portable::read_snapshot(root))else{return};','let Some(bytes)=std::fs::read(&path).ok().or_else(||crate::mha_portable::read_snapshot(root))else{return};')
 s=s.replace('if !mha_audio_valid(&e.path){continue}\n            if st.index.get(&id).is_some_and(|x|mha_audio_valid(&x.path)){continue}', '''if reader60(){
                if !e.path.starts_with(root)||e.path.components().any(|c|matches!(c,std::path::Component::ParentDir)){continue}
                if st.index.get(&id).is_some_and(|x|x.path==e.path&&x.duration_ms==e.duration_ms){continue}
            }else{
                if !mha_audio_valid(&e.path){continue}
                if st.index.get(&id).is_some_and(|x|mha_audio_valid(&x.path)){continue}
            }''')
 return s+'''
pub static READER60:std::sync::LazyLock<std::sync::atomic::AtomicBool>=std::sync::LazyLock::new(||std::sync::atomic::AtomicBool::new(crate::data_dir().join("reader60").exists()));
pub fn reader60()->bool{READER60.load(std::sync::atomic::Ordering::Acquire)}
pub fn refresh60(force:bool){
 static BUSY:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(false);
 if BUSY.swap(true,std::sync::atomic::Ordering::AcqRel){return}
 std::thread::spawn(move||{
    let root=folder();let stamp=crate::data_dir().join("reader60-stamp");
    let file=mha_backup_path(&root);
    if let Ok(info)=file.metadata(){
        let sig=format!("{}|{}|{:?}",root.display(),info.len(),info.modified());
        let old=std::fs::read_to_string(&stamp).unwrap_or_default();
        let day=crate::unix_secs() as u64/86400;
        if force||(!old.starts_with(&format!("{day}|"))&&!old.ends_with(&format!("|{sig}"))){
            mha_restore_backup(&root);
            if folder()==root&&reader60(){write_index();LOOKS.fetch_add(1,std::sync::atomic::Ordering::Relaxed);
            let _=std::fs::write(stamp,format!("{day}|{sig}"));
            *MHA_SCAN_RESULT.lock().unwrap()=Some("Lectura del catálogo maestro finalizada".into());}
        }
    }else{*MHA_SCAN_RESULT.lock().unwrap()=Some("No se encontró .music-mha-library.json".into());}
    BUSY.store(false,std::sync::atomic::Ordering::Release);
 });
}
'''
edit('src/downloads.rs',sync)
edit('src/ui/pages.rs',lambda s:s.replace('    ui.label("Carpeta de descargas");','''    let mut reader=crate::downloads::reader60();
    setting_row(ui,"Dispositivo secundario",Some("Leer el catálogo portátil sin escanear ni reemplazar el respaldo"),|ui|{toggle(ui,&mut reader,"Solo lectura del catálogo");});
    if reader!=crate::downloads::reader60(){
        let p=base.join("reader60");if reader{let _=std::fs::write(p,b"1");}else{let _=std::fs::remove_file(p);}
        crate::downloads::READER60.store(reader,std::sync::atomic::Ordering::Release);
        if reader{crate::downloads::refresh60(true);}else{crate::downloads::mha_prepare_backup();}
    }
    if reader&&ui.button("Leer catálogo ahora").clicked(){crate::downloads::refresh60(true);}
    ui.label("Carpeta de descargas");'''))
