package com.mha.converter;
import android.app.*;
import android.content.*;
import android.net.Uri;
import android.os.*;
import org.json.*;
import java.io.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.zip.*;

public class ConvertService extends Service {
    static volatile boolean running=false,paused=false;
    static final String CHANNEL="conversions";
    Engine engine; ExecutorService executor; PowerManager.WakeLock wake;
    volatile boolean canceled; int total,done,errors; String last="";
    File work; JSONObject job; Uri root,filesRoot; ZipOutputStream zip;
    Set<String> names=new HashSet<>(); ArrayList<String> playlist=new ArrayList<>(); JSONArray failures=new JSONArray();
    static File jobFile(Context c){return new File(Store.root(c),"job.json");}
    static File statusFile(Context c){return new File(Store.root(c),"status.json");}
    @Override public IBinder onBind(Intent i){return null;}
    @Override public void onCreate(){super.onCreate();engine=new Engine(this);executor=Executors.newSingleThreadExecutor();NotificationManager nm=getSystemService(NotificationManager.class);nm.createNotificationChannel(new NotificationChannel(CHANNEL,"Conversiones de audio",NotificationManager.IMPORTANCE_LOW));}
    Notification notification(String line,int p,int t){
        PendingIntent open=PendingIntent.getActivity(this,1,new Intent(this,MainActivity.class),PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT);
        PendingIntent cancel=PendingIntent.getService(this,2,new Intent(this,ConvertService.class).setAction("cancel"),PendingIntent.FLAG_IMMUTABLE);
        PendingIntent pause=PendingIntent.getService(this,3,new Intent(this,ConvertService.class).setAction("pause"),PendingIntent.FLAG_IMMUTABLE);
        return new Notification.Builder(this,CHANNEL).setContentTitle("Music MHA Converter").setContentText(line).setSmallIcon(android.R.drawable.stat_sys_download).setContentIntent(open).setOnlyAlertOnce(true).setOngoing(running).setProgress(t,p,t==0).addAction(new Notification.Action.Builder(null,paused?"Reanudar":"Pausar",pause).build()).addAction(new Notification.Action.Builder(null,"Cancelar",cancel).build()).build();
    }
    void status(String s,boolean active){last=s;try{Store.write(statusFile(this),new JSONObject().put("message",s).put("done",done).put("total",total).put("errors",errors).put("active",active).put("paused",paused).toString());}catch(Exception ignored){}getSystemService(NotificationManager.class).notify(7,notification(s,done,total));}
    @Override public int onStartCommand(Intent intent,int flags,int id){
        String action=intent==null?"":intent.getAction();
        if("cancel".equals(action)){canceled=true;paused=false;engine.cancel();return START_NOT_STICKY;}
        if("pause".equals(action)){paused=!paused;status(paused?"Pausa después de la pista actual":"Reanudando",running);return START_NOT_STICKY;}
        if(running)return START_NOT_STICKY;
        running=true;canceled=false;paused=false;
        startForeground(7,notification("Preparando archivos",0,0));
        wake=getSystemService(PowerManager.class).newWakeLock(PowerManager.PARTIAL_WAKE_LOCK,"mha:convert");wake.acquire(6*60*60*1000L);
        executor.submit(this::execute);return START_NOT_STICKY;
    }
    void waitIfPaused()throws Exception{while(paused&&!canceled)Thread.sleep(200);if(canceled)throw new InterruptedIOException("Cancelado");}
    int count(JSONArray imports)throws Exception{int n=0;for(int i=0;i<imports.length();i++){JSONObject x=imports.getJSONObject(i);File f=new File(Store.root(this),x.getString("file"));if(Store.ext(x.getString("name")).equals("zip")){try(ZipFile z=new ZipFile(f)){Enumeration<? extends ZipEntry> e=z.entries();while(e.hasMoreElements()){ZipEntry en=e.nextElement();if(!en.isDirectory()&&Store.AUDIO.contains(Store.ext(en.getName())))n++;if(n>100000)throw new IOException("Más de 100 000 pistas");}}catch(ZipException ex){failures.put(x.getString("name")+": ZIP inválido");errors++;}}else n++;}return n;}
    void execute(){
        try{
            job=new JSONObject(Store.read(jobFile(this)));
            JSONArray imports=job.getJSONArray("imports");root=Store.treeDoc(Uri.parse(job.getString("destination")));
            work=new File(getCacheDir(),"conversion");Store.remove(work);work.mkdirs();
            total=count(imports);if(total==0)throw new IOException("No hay pistas de audio compatibles");
            String mode=job.optString("mode","Archivos");boolean archive=!mode.equals("Archivos");
            File packageFile=new File(work,"output.zip");
            filesRoot=root;
            if(!mode.equals("ZIP")){
                String session="MHA "+new java.text.SimpleDateFormat("yyyyMMdd-HHmmss",Locale.ROOT).format(new Date())+"-"+UUID.randomUUID().toString().substring(0,6);
                filesRoot=Store.childDir(this,root,session);
            }
            if(archive){zip=new ZipOutputStream(new BufferedOutputStream(new FileOutputStream(packageFile)));zip.setLevel(0);}
            for(int i=0;i<imports.length();i++){
                waitIfPaused();JSONObject x=imports.getJSONObject(i);File f=new File(Store.root(this),x.getString("file"));String name=x.getString("name");
                if("zip".equals(Store.ext(name)))processZip(f,name);else track(f,name,x.optString("group",""),null,null);
            }
            waitIfPaused();
            File pl=new File(work,"playlist.m3u8");
            StringBuilder m=new StringBuilder("#EXTM3U\n");for(String p:playlist)m.append(p).append('\n');Store.write(pl,m.toString());if(!playlist.isEmpty())publish(pl,"Playlist MHA.m3u8","audio/x-mpegurl");
            if(failures.length()>0){File report=new File(work,"errors.json");Store.write(report,failures.toString(2));publish(report,"Errores.json","application/json");}
            if(zip!=null){zip.close();zip=null;Store.writeDoc(this,root,"Music MHA - "+new java.text.SimpleDateFormat("yyyyMMdd-HHmmss",Locale.ROOT).format(new Date())+".zip","application/zip",packageFile);}
            running=false;status("Finalizado · "+Math.max(0,done-errors)+" correctas · "+errors+" errores",false);
            if(errors==0){jobFile(this).delete();Store.clear(this);}
        }catch(Exception e){running=false;status(canceled?"Cancelado · entradas conservadas":"Interrumpido · "+e.getMessage(),false);}
        finally{if(zip!=null)try{zip.close();}catch(Exception ignored){}zip=null;if(work!=null)Store.remove(work);
            if(wake!=null&&wake.isHeld())wake.release();stopForeground(STOP_FOREGROUND_DETACH);stopSelf();}
    }
    void processZip(File f,String name)throws Exception{
        try(ZipFile z=new ZipFile(f)){
            Enumeration<? extends ZipEntry> en=z.entries();
            // Read one track at a time. Archive entry names are never used to construct local filesystem paths.
            while(en.hasMoreElements()){
                waitIfPaused();ZipEntry e=en.nextElement();if(e.isDirectory()||!Store.AUDIO.contains(Store.ext(e.getName())))continue;
                File local=new File(work,"track."+Store.ext(e.getName()));
                try{
                    if(e.getSize()>work.getUsableSpace()-32L*1024*1024)throw new IOException("Espacio insuficiente");
                    try(InputStream in=z.getInputStream(e);OutputStream out=new FileOutputStream(local)){Store.copy(in,out);}
                    track(local,Store.leaf(e.getName()),Store.stem(name),z,e);
                }catch(Exception ex){if(canceled)throw ex;done++;errors++;failures.put(e.getName()+": "+ex.getMessage());}
                finally{local.delete();}
            }
        }catch(ZipException e){status("ZIP inválido: "+name,true);}
    }
    void track(File in,String name,String group,ZipFile sourceZip,ZipEntry original)throws Exception{
        waitIfPaused();status("Convirtiendo "+name,true);
        File out=null,art=new File(work,"cover.jpg");art.delete();
        try{
            JSONObject probe=engine.probe(in);JSONObject tags=Engine.tags(probe);if(Engine.audio(probe).length()==0)throw new IOException("Sin pista de audio");
            String fmt=job.getString("format"), ext=Engine.ext(fmt);boolean preserve=job.optBoolean("metadata",true);
            String file=Store.safe(Store.stem(name))+"."+ext,rel="";
            switch(job.optString("organization","Por origen")){
                case "Artista / Álbum":rel=Store.safe(tags.optString("artist","Artista desconocido"))+"/"+Store.safe(tags.optString("album","Álbum desconocido"))+"/";break;
                case "Artista":rel=Store.safe(tags.optString("artist","Artista desconocido"))+"/";break;
                case "Por origen":if(!group.isEmpty())rel=Store.safe(group)+"/";if(original!=null){String path=Store.pathSafe(original.getName());int p=path.lastIndexOf('/');if(p>=0)rel+=path.substring(0,p+1);}break;
            }
            String path=unique(rel+file);out=new File(work,"converted."+ext);
            engine.convert(in,out,fmt,job.optInt("quality",320),preserve,job.optBoolean("cover",true),job.optBoolean("smart",true),probe,art);
            publish(out,path,Engine.mime(fmt));playlist.add(path);
            if(job.optBoolean("sidecars",true)){
                if(preserve){File meta=new File(work,"meta.json");Store.write(meta,new JSONObject().put("source",name).put("tags",tags).put("audio",Engine.audio(probe)).toString(2));publish(meta,path+".json","application/json");meta.delete();}
                if(art.isFile()&&!Arrays.asList("MP3","M4A (AAC)","ALAC","FLAC").contains(fmt))publish(art,Store.stem(path)+".cover.jpg","image/jpeg");
                if(sourceZip!=null&&original!=null){
                    String base=Store.stem(original.getName());
                    for(String suff:new String[]{".lrc",".txt",".json"}){ZipEntry side=sourceZip.getEntry(base+suff);if(side!=null&&!side.isDirectory()&&side.getSize()<=16*1024*1024){
                        File sf=new File(work,"side"+suff);try(InputStream a=sourceZip.getInputStream(side);OutputStream b=new FileOutputStream(sf)){Store.copy(a,b);}publish(sf,Store.stem(path)+(suff.equals(".json")?".source.json":suff),suff.equals(".json")?"application/json":"text/plain");sf.delete();}
                    }
                }
            }
        }catch(Exception e){if(canceled)throw e;errors++;failures.put(name+": "+e.getMessage());}
        finally{if(out!=null)out.delete();art.delete();}
        done++;status("Procesadas "+done+" de "+total,true);
    }
    String unique(String path){String candidate=path;int i=2;while(!names.add(candidate.toLowerCase(Locale.ROOT)))candidate=Store.stem(path)+" ("+(i++)+")."+Store.ext(path);return candidate;}
    void publish(File f,String path,String mime)throws IOException{
        String mode=job.optString("mode","Archivos");path=Store.pathSafe(path);
        if(!mode.equals("ZIP")){String[] parts=path.split("/");Uri dir=filesRoot;for(int i=0;i<parts.length-1;i++)dir=Store.childDir(this,dir,parts[i]);Store.writeDoc(this,dir,parts[parts.length-1],mime,f);}
        if(zip!=null){zip.putNextEntry(new ZipEntry(path));try(InputStream in=new FileInputStream(f)){Store.copy(in,zip);}zip.closeEntry();}
    }
    @Override public void onDestroy(){if(running){canceled=true;engine.cancel();}if(executor!=null)executor.shutdownNow();if(wake!=null&&wake.isHeld())wake.release();super.onDestroy();}
    @Override public void onTimeout(int id,int type){canceled=true;engine.cancel();stopSelf();}
}
