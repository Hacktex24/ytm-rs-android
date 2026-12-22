from pathlib import Path
import sys
root=Path(sys.argv[1])
def edit(name,fn):
 p=root/name;s=p.read_text();t=fn(s);assert t!=s,name;p.write_text(t)
edit("Cargo.toml",lambda s:s.replace('version = "0.6.0"','version = "0.6.1"',1))
# The native player receives a source only once, the clock/geometry at a low rate.
def surface(s):
 a=s.index('fn surface60(')
 return s[:a]+r'''fn surface60(app:&mut App,ui:&Ui,t:&crate::model::Track,r:Rect,fill:bool)->bool{
 let ctx=ui.ctx();
 if app.window_hidden||app.dialog.is_some()||r.width()<2.||r.height()<2.||!ui.clip_rect().contains_rect(r.shrink(2.)){return false}
 let quality=if super::mha_native::mha_car(){super::mha_native::mha_car_quality()}else{app.video_quality};
 let dir=crate::data_dir();
 let state=egui::Id::new("video61-source");
 let request=egui::Id::new("video61-request");
 let local=crate::video::mha_local_stream(&t.id);
 let token=format!("{}:{}:{}",t.id,quality,if local.is_some(){"local"}else{"online"});
 if std::fs::read_to_string(dir.join("surface-failed")).ok().as_deref()==Some(token.as_str()){return false}
 let stream=if let Some(s)=local{Some(s)}else{
    if crate::proxy::local_only(){return false}
    let cached=ctx.data(|d|d.get_temp::<(String,u32,crate::innertube::VideoStream)>(state)).filter(|(id,q,_)|id==&t.id&&*q==quality);
    if let Some((_,_,s))=cached{Some(s)}else{
        let pending=ctx.data(|d|d.get_temp::<(String,u32,std::time::Instant)>(request));
        if let Some((_,_,at))=pending.filter(|(id,q,_)|id==&t.id&&*q==quality){
            if at.elapsed().as_secs()>18{let _=std::fs::write(dir.join("surface-failed"),&token);return false}
        }else{
            ctx.data_mut(|d|d.insert_temp(request,(t.id.clone(),quality,std::time::Instant::now())));
            app.backend.request(crate::backend::Req::VideoStream{video_id:t.id.clone(),max_height:quality});
        }
        ctx.request_repaint_after(Duration::from_millis(200));
        return true
    }
 };
 let stream=stream.unwrap();
 let key=egui::Id::new("video61-clock");
 let k=ctx.pixels_per_point();
 let ms=app.audio.status.position_smooth().as_millis() as u64;
 let dur=app.audio.status.duration().map(|d|d.as_millis() as u64).unwrap_or(0);
 let playing=app.playing();
 let sig=(token.clone(),r,playing,fill);
 let prev=ctx.data(|d|d.get_temp::<((String,Rect,bool,bool),std::time::Instant)>(key));
 if prev.as_ref().is_none_or(|(old,at)|old!=&sig||at.elapsed().as_millis()>=450){
    let payload=serde_json::json!({"token":token,"file":stream.url,"x":r.left()*k,"y":r.top()*k,"w":r.width()*k,"h":r.height()*k,"play":playing,"ms":ms,"duration":dur,"fill":fill,"car":super::mha_native::mha_car()});
    let tmp=dir.join("surface.tmp");
    if std::fs::write(&tmp,payload.to_string()).is_err()||std::fs::rename(tmp,dir.join("surface.json")).is_err(){return false}
    ctx.data_mut(|d|d.insert_temp(key,(sig,std::time::Instant::now())));
 }
 app.video=None;app.video_frame=None;
 ctx.request_repaint_after(Duration::from_millis(200));
 true
}
'''
edit("src/ui/nowplaying.rs",surface)
def responses(s):
 a='''            Resp::VideoStream { video_id, max_height, stream } => {
'''
 return s.replace(a,a+'''                #[cfg(target_os="android")]
                {
                    let key=egui::Id::new("video61-request");
                    let pending=ctx.data(|d|d.get_temp::<(String,u32,std::time::Instant)>(key));
                    let token=format!("{}:{}:online",video_id,max_height);
                    if pending.is_some_and(|(id,q,_)|id==video_id&&q==max_height)
                        && std::fs::read_to_string(crate::data_dir().join("surface-failed")).ok().as_deref()!=Some(token.as_str()) {
                        if let Some(s)=stream {
                            ctx.data_mut(|d|d.insert_temp(egui::Id::new("video61-source"),(video_id,max_height,s)));
                        }else{let _=std::fs::write(crate::data_dir().join("surface-failed"),token);}
                        ctx.request_repaint();
                        return;
                    }
                }
''')
edit("src/ui/responses.rs",responses)
# Keep the cover behind the transparent texture until the first frame.
edit("src/ui/nowplaying.rs",lambda s:s.replace('    if !native{\n    if frame.is_none(){','''    if native{let side=area.height().min(area.width())*0.58;widgets::paint_cover(ui,Rect::from_center_size(area.center(),Vec2::splat(side)),&video.thumbs,4.0,1.0);}
    if !native{
    if frame.is_none(){''').replace('let enabled=i!=3||available;','let enabled=i!=3||available||saved;'))
edit("src/ui/mha_native.rs",lambda s:s.replace("Videos offline: MediaCodec si el dispositivo admite salida compatible; OpenH264 como respaldo. Los archivos existentes conservan su resolución.","Video: Media3 con búfer adaptativo y decodificación nativa. OpenH264 como respaldo. Los archivos existentes conservan su resolución."))
# The existing Activity delegates video to a small native controller.
edit("mha-native/MhaActivity.java",lambda s:s[:s.index('    private android.view.TextureView screen60;')]+'''    private MhaVideo61 video61;
    private void surfaceClear(){if(video61!=null)video61.close();}
    private void surfaceTick(){if(video61==null)video61=new MhaVideo61(this);video61.tick(visible);}
}
''')
(root/"mha-native/MhaVideo61.java").write_text(r'''
package com.hacktex.ytmrs.port;
import android.app.Activity;
import android.net.Uri;
import android.os.SystemClock;
import android.view.TextureView;
import android.view.ViewGroup;
import android.widget.FrameLayout;
import android.graphics.Matrix;
import java.io.File;
import org.json.JSONObject;
import androidx.media3.common.*;
import androidx.media3.common.util.UnstableApi;
import androidx.media3.exoplayer.*;
import androidx.media3.exoplayer.source.ProgressiveMediaSource;
import androidx.media3.datasource.DefaultDataSource;
import androidx.media3.datasource.DefaultHttpDataSource;

@UnstableApi
final class MhaVideo61 {
    final Activity activity;
    TextureView texture;
    ExoPlayer player;
    String token="",source="";
    long started,lastSeek,lastPacket,lastAudio;
    boolean rendered,previousPlaying,local;
    int lastW,lastH;
    MhaVideo61(Activity a){activity=a;}
    File file(String name){return new File(activity.getFilesDir(),name);}
    void close(){
        ExoPlayer old=player;player=null;
        if(old!=null){old.clearVideoTextureView(texture);old.release();}
        if(texture!=null){
            if(texture.getParent() instanceof ViewGroup)((ViewGroup)texture.getParent()).removeView(texture);
            texture=null;
        }
        token="";source="";rendered=false;lastPacket=0;lastAudio=0;lastSeek=0;lastW=0;lastH=0;
    }
    void failed(){
        try{MhaMediaService.atomic(file("surface-failed"),token);}catch(Exception ignored){}
        MhaMediaService.diag(activity,"video61_fallback");
        close();
    }
    void open(JSONObject j,String next,String url,long pos)throws Exception{
        close();token=next;source=url;local=url.startsWith("mha-local-video:");
        Uri uri;
        if(local){File path=new File(url.substring("mha-local-video:".length()));
            if(!path.isFile()||!path.getName().matches("[a-f0-9]{64}[.]mp4"))throw new java.io.IOException("invalid local video");
            uri=Uri.fromFile(path);
        }else{
            uri=Uri.parse(url);
            if(!"https".equals(uri.getScheme())||file("mha-offline").exists())throw new java.io.IOException("offline or invalid URL");
        }
        texture=new TextureView(activity);
        texture.setAlpha(0f);texture.setClickable(false);texture.setFocusable(false);
        activity.addContentView(texture,new FrameLayout.LayoutParams(1,1));
        texture.bringToFront();
        boolean car=j.optBoolean("car");
        int start=local?1000:(int)Math.max(2500,Math.min(15000,j.optLong("duration",90000)/10));
        int min=local?5000:car?45000:30000,max=local?10000:car?90000:60000;
        DefaultLoadControl control=new DefaultLoadControl.Builder()
          .setBufferDurationsMs(min,max,start,local?1500:5000)
          .setTargetBufferBytes(local?12*1024*1024:48*1024*1024)
          .setPrioritizeTimeOverSizeThresholds(false).build();
        DefaultRenderersFactory renderer=new DefaultRenderersFactory(activity).setEnableDecoderFallback(true);
        ExoPlayer p=new ExoPlayer.Builder(activity,renderer).setLoadControl(control).build();
        player=p;
        p.setTrackSelectionParameters(p.getTrackSelectionParameters().buildUpon().setTrackTypeDisabled(C.TRACK_TYPE_AUDIO,true).build());
        p.setVideoTextureView(texture);
        p.addListener(new Player.Listener(){
            @Override public void onRenderedFirstFrame(){if(player==p&&texture!=null){rendered=true;texture.setAlpha(1f);MhaMediaService.diag(activity,"video61_first_frame");}}
            @Override public void onPlayerError(PlaybackException error){if(player==p)failed();}
        });
        DefaultHttpDataSource.Factory http=new DefaultHttpDataSource.Factory().setConnectTimeoutMs(10000).setReadTimeoutMs(15000);
        DefaultDataSource.Factory data=new DefaultDataSource.Factory(activity,http);
        p.setMediaSource(new ProgressiveMediaSource.Factory(data).createMediaSource(MediaItem.fromUri(uri)),pos);
        p.prepare();started=SystemClock.elapsedRealtime();lastSeek=started;lastPacket=0;
    }
    void tick(boolean visible){
        File f=file("surface.json");
        long age=System.currentTimeMillis()-f.lastModified();
        if(!visible||!f.isFile()||age>1600||age< -1000){if(player!=null)close();return;}
        try{
            JSONObject j=MhaMediaService.read(f);if(j==null)return;
            String next=j.getString("token"),url=j.getString("file");
            if(!url.startsWith("mha-local-video:")&&file("mha-offline").exists()){close();return;}
            boolean playing=j.optBoolean("play");long stamp=f.lastModified(),clock=SystemClock.elapsedRealtime();
            long audio=j.optLong("ms"),ms=audio+(playing?Math.max(0,Math.min(age,1500)):0);
            if(player==null||!token.equals(next)||!source.equals(url)){open(j,next,url,ms);}
            if(player==null)return;
            int w=Math.max(1,j.getInt("w")),h=Math.max(1,j.getInt("h"));
            if(w!=lastW||h!=lastH){ViewGroup.LayoutParams lp=texture.getLayoutParams();lp.width=w;lp.height=h;texture.setLayoutParams(lp);lastW=w;lastH=h;}
            texture.setX(j.getInt("x"));texture.setY(j.getInt("y"));
            VideoSize size=player.getVideoSize();
            if(size.width>0&&size.height>0){
                float sx=(float)w/size.width,sy=(float)h/size.height,scale=j.optBoolean("fill")?Math.max(sx,sy):Math.min(sx,sy);
                Matrix mx=new Matrix();mx.setScale(scale/sx,scale/sy,w/2f,h/2f);texture.setTransform(mx);
            }
            if(!rendered&&clock-started>(local?12000:45000)){failed();return;}
            if(player.getPlaybackState()==Player.STATE_READY){
                boolean seek=lastPacket!=0&&stamp!=lastPacket&&Math.abs(audio-lastAudio-(previousPlaying?stamp-lastPacket:0))>1800;
                long drift=ms-player.getCurrentPosition();
                if(seek||(Math.abs(drift)>1800&&clock-lastSeek>6000)){
                    player.seekTo(Math.max(0,ms));lastSeek=clock;
                }else if(playing){
                    float speed=Math.abs(drift)<300?1f:drift>0?1.03f:0.97f;
                    if(Math.abs(player.getPlaybackParameters().speed-speed)>0.005f)player.setPlaybackSpeed(speed);
                }
            }
            if(player.getPlayWhenReady()!=playing)player.setPlayWhenReady(playing);
            if(stamp!=lastPacket){lastPacket=stamp;lastAudio=audio;previousPlaying=playing;}
        }catch(Exception e){failed();}
    }
}
''')
# Package with AGP so Media3 and its transitive resources, classes and manifest entries are included.
def packaging(s):
 s=s.replace('import os,sys,subprocess,zipfile,xml.etree.ElementTree as ET','import os,sys,subprocess,zipfile,shutil,xml.etree.ElementTree as ET')
 a=s.index('m.set(a("versionName")')
 return s[:a]+r'''m.set(a("versionName"),"0.6.1")
m.set(a("versionCode"),str(max(601,int(m.get(a("versionCode"),"0"))+2)))
app.set(a("hardwareAccelerated"),"true")
app.set(a("extractNativeLibs"),"true")
project=work/"gradle";main=project/"src"/"main"
main.mkdir(parents=True,exist_ok=True)
tree.write(main/"AndroidManifest.xml",encoding="utf-8",xml_declaration=True)
shutil.copytree(root/"android-res",main/"res",dirs_exist_ok=True)
shutil.copytree(root/"mha-native",main/"java",dirs_exist_ok=True,ignore=shutil.ignore_patterns("*.py"))
with zipfile.ZipFile(apk) as z:
    for e in z.infolist():
        if e.is_dir():continue
        if e.filename.startswith("lib/"): out=main/"jniLibs"/e.filename[4:]
        elif e.filename.startswith("assets/"):out=main/e.filename
        else:continue
        out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(z.read(e))
(project/"settings.gradle").write_text("pluginManagement { repositories { google(); mavenCentral(); gradlePluginPortal() } }\ndependencyResolutionManagement { repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS); repositories { google(); mavenCentral() } }\nrootProject.name='MusicMha'\n")
(project/"gradle.properties").write_text("android.useAndroidX=true\norg.gradle.jvmargs=-Xmx3g -Dfile.encoding=UTF-8\n")
(project/"build.gradle").write_text("""plugins { id 'com.android.application' version '8.7.3' }
android {
 namespace 'com.hacktex.ytmrs.port'
 compileSdk 35
 defaultConfig { applicationId 'com.hacktex.ytmrs.port'; minSdk 26; targetSdk 35; versionCode %s; versionName '0.6.1' }
 packaging { jniLibs { useLegacyPackaging = true; keepDebugSymbols += ['**/*.so'] } }
 compileOptions { sourceCompatibility JavaVersion.VERSION_1_8; targetCompatibility JavaVersion.VERSION_1_8 }
}
dependencies { implementation 'androidx.media3:media3-exoplayer:1.5.1' }
""" % m.get(a("versionCode")))
subprocess.run(["gradle","--no-daemon","assembleDebug"],cwd=project,check=True)
built=list((project/"build"/"outputs"/"apk"/"debug").glob("*.apk"))
assert len(built)==1,built
shutil.copy2(built[0],apk)
subprocess.run([str(tools/"apksigner"),"verify","--verbose",str(apk)],check=True)
with zipfile.ZipFile(apk) as z:
    assert "classes.dex" in z.namelist()
    assert any(n.startswith("lib/arm64-v8a/") and n.endswith(".so") for n in z.namelist())
'''
edit("mha-native/repackage.py",packaging)
# Recover a pair immediately even if an earlier network lookup was cached as unavailable.
edit("src/ui/playback.rs",lambda s:s.replace('''        if !self.music_videos.contains_key(&t.id) {''','''        #[cfg(target_os="android")]
        if !self.music_videos.get(&t.id).is_some_and(|v|v.is_some()) {
            if let Some(saved)=crate::video::mha_saved_pair(&t.id){
                let id=t.id.clone();
                self.music_videos.insert(id,Some(saved));
            }
        }
        if !self.music_videos.contains_key(&t.id) {''',1))
edit("src/ui/playback.rs",lambda s:s.replace('let t = self.current().filter(|t| !t.has_video() && !self.jam.active())?;', 'let t = self.current().filter(|t| !t.has_video() && !self.jam.active())?.clone();',1))
