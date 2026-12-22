from pathlib import Path
import sys
root=Path(sys.argv[1])
def change(s,b,a):
    if s.count(b)!=1:raise RuntimeError("Unexpected source: "+b[:100])
    return s.replace(b,a,1)
def edit13(path,fn):
    p=root/path
    p.write_text(fn(p.read_text()))
# Music Mha 0.5.14: upload selected collections via the existing PlayDrive PIN.
edit13("Cargo.toml",lambda s:change(s,'\nversion = "0.5.13"\n','\nversion = "0.5.14"\n'))
def drive_pages14(s):
    s=change(s,'let w=(ui.available_width()-ui.spacing().item_spacing.x)/2.;','let w=(ui.available_width()-2.*ui.spacing().item_spacing.x)/3.;')
    s=change(s,'            let lan=action(ui,"Compartir por WiFi",true);','''            let lan=action(ui,"WiFi",true);
            let drive=ui.add_sized([w,42.],egui::Button::new("Subir a Drive")).clicked();''')
    s=change(s,'            if zip||lan{','            if zip||lan||drive{')
    s=change(s,'                else{super::mha_lan::batch_send(groups);}','''                else if drive{if !crate::downloads::batch_drive(groups){app.toast("Hay otra transferencia en curso");return}app.toast("Preparando carga a Drive");}
                else{super::mha_lan::batch_send(groups);}''')
    return s
edit13("src/ui/pages.rs",drive_pages14)
edit13("src/downloads.rs",lambda s:s+r'''
#[cfg(target_os="android")]
pub fn batch_drive(groups:Vec<crate::mha_library::Playlist>)->bool{
    if !mha_zip_acquire(){return false}
    let base=crate::data_dir();
    let _=std::fs::write(base.join("mha-drive-status.txt"),"Preparando colecciones para Drive…");
    std::thread::spawn(move||{
        let result=(||->anyhow::Result<()>{
            let stage=base.join("mha-drive-staging");std::fs::create_dir_all(&stage)?;
            let mut output=Vec::new();
            for (i,p) in groups.iter().enumerate(){
                let items=zip_at(&p.id,&p.title,&p.tracks,stage.join(i.to_string()))?;
                output.push(serde_json::json!({"title":mha_zip_component(&p.title,"Colección"),"items":items}));
            }
            let v=serde_json::json!({"groups":output});
            std::fs::write(base.join("mha-drive-request.tmp"),v.to_string())?;
            std::fs::rename(base.join("mha-drive-request.tmp"),base.join("mha-drive-request.json"))?;
            std::fs::write(base.join("mha-zip-active"),b"1")?;
            std::fs::write(base.join("mha-drive-go"),b"1")?;
            Ok(())
        })();
        if let Err(e)=result{let _=std::fs::write(base.join("mha-drive-status.txt"),format!("Drive: {e}"));}
        MHA_ZIP_ACTIVE.store(false,std::sync::atomic::Ordering::Release);
    });true
}
''')
def drive_settings14(s):
    anchor='    for (key,label) in [("player","Auto · Abrir el reproductor")'
    return change(s,anchor,'''    ui.separator();ui.strong("Subir colecciones a Google Drive");
    let b=crate::data_dir();
    let mut mobile=b.join("mha-drive-mobile").exists();
    if ui.checkbox(&mut mobile,"Permitir datos móviles al subir a Drive").changed(){
        if mobile{let _=std::fs::write(b.join("mha-drive-mobile"),b"1");}
        else{let _=std::fs::remove_file(b.join("mha-drive-mobile"));}
    }
    if let Ok(status)=std::fs::read_to_string(b.join("mha-drive-status.txt")){ui.label(status);}
    if !b.join("mha-drive-request.json").is_file()&&b.join("mha-drive-auth.json").is_file()&&ui.button("Desvincular Google Drive").clicked(){let _=std::fs::remove_file(b.join("mha-drive-auth.json"));}
    if b.join("mha-drive-request.json").is_file(){
      ui.horizontal_wrapped(|ui|{
        if ui.button("Reanudar carga Drive").clicked(){let _=std::fs::write(b.join("mha-drive-go"),b"1");}
        if ui.button("Pausar carga Drive").clicked(){let _=std::fs::write(b.join("mha-drive-cancel"),b"1");}
      });
    }
''' + anchor)
edit13("src/ui/mha_native.rs",drive_settings14)
def drive_activity14(s):
    s=change(s,'        mhaZipPoll();','        mhaZipPoll();\n        mhaDrivePoll();')
    s=change(s,"import org.json.JSONObject;","import org.json.JSONObject;\nimport org.json.JSONArray;") if "import org.json.JSONArray;" not in s and "import org.json.*;" not in s else s
    at=s.rfind('\n}')
    assert at>0
    return s[:at]+DRIVE_JAVA14+s[at:]

DRIVE_JAVA14='    private static final String MHA_BROKER="https://playdrive-sync.vercel.app/api/playdrive";\n    private static final String MHA_GDRIVE="https://www.googleapis.com/drive/v3/files";\n    private static final String MHA_GUPLOAD="https://www.googleapis.com/upload/drive/v3/files";\n    private static final String MHA_FOLDER="application/vnd.google-apps.folder";\n    private static volatile boolean mhaDriveRunning=false;\n    private String mhaDriveAccess="";\n    private void mhaDriveStatus(String s){try{MhaMediaService.atomic(file("mha-drive-status.txt"),s);}catch(Exception ignored){}}\n    private void mhaDriveCheck()throws Exception{\n        if(file("mha-drive-cancel").exists())throw new IOException("Carga cancelada; puedes reanudar.");\n        if(!file("mha-drive-mobile").exists()){\n            android.net.ConnectivityManager cm=(android.net.ConnectivityManager)getSystemService(Context.CONNECTIVITY_SERVICE);\n            android.net.NetworkCapabilities nc=cm.getNetworkCapabilities(cm.getActiveNetwork());\n            if(nc==null||!nc.hasTransport(android.net.NetworkCapabilities.TRANSPORT_WIFI))throw new IOException("Esperando Wi-Fi. Reanuda cuando estés conectado.");\n        }\n    }\n    private java.net.HttpURLConnection mhaConn(String url,String method,String token)throws Exception{\n        java.net.URL u=new java.net.URL(url);\n        if(!u.getProtocol().equals("https")||!(u.getHost().equals("playdrive-sync.vercel.app")||u.getHost().equals("www.googleapis.com")))throw new IOException("Destino no permitido");\n        java.net.HttpURLConnection c=(java.net.HttpURLConnection)u.openConnection();\n        c.setRequestMethod(method);c.setConnectTimeout(20000);c.setReadTimeout(90000);c.setInstanceFollowRedirects(false);\n        if(!token.isEmpty())c.setRequestProperty("Authorization","Bearer "+token);\n        return c;\n    }\n    private String mhaReadResponse(java.net.HttpURLConnection c)throws Exception{\n        int code=c.getResponseCode();if(code<200||code>=300)throw new IOException("HTTP "+code);\n        try(InputStream in=c.getInputStream(); ByteArrayOutputStream b=new ByteArrayOutputStream()){\n            byte[] buf=new byte[16384];int n;while((n=in.read(buf))>0){b.write(buf,0,n);if(b.size()>8*1024*1024)throw new IOException("Respuesta excesiva");}\n            return b.toString("UTF-8");\n        }finally{c.disconnect();}\n    }\n    private JSONObject mhaRequest(String url,String method,JSONObject body,String token)throws Exception{\n        java.net.HttpURLConnection c=mhaConn(url,method,token);\n        try{if(body!=null){byte[] b=body.toString().getBytes("UTF-8");c.setDoOutput(true);c.setRequestProperty("Content-Type","application/json; charset=utf-8");c.setFixedLengthStreamingMode(b.length);try(OutputStream out=c.getOutputStream()){out.write(b);}}return new JSONObject(mhaReadResponse(c));}finally{c.disconnect();}\n    }\n    private String mhaEnc(String s)throws Exception{return java.net.URLEncoder.encode(s,"UTF-8");}\n    private String mhaQuote(String s){return "\'"+s.replace("\\\\","\\\\\\\\").replace("\'","\\\\\'")+"\'";}\n    private javax.crypto.SecretKey mhaDriveKey()throws Exception{\n        java.security.KeyStore ks=java.security.KeyStore.getInstance("AndroidKeyStore");ks.load(null);String alias="mha-drive-token";\n        if(!ks.containsAlias(alias)){javax.crypto.KeyGenerator gen=javax.crypto.KeyGenerator.getInstance("AES","AndroidKeyStore");\n            gen.init(new android.security.keystore.KeyGenParameterSpec.Builder(alias,android.security.keystore.KeyProperties.PURPOSE_ENCRYPT|android.security.keystore.KeyProperties.PURPOSE_DECRYPT).setBlockModes(android.security.keystore.KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(android.security.keystore.KeyProperties.ENCRYPTION_PADDING_NONE).build());gen.generateKey();}\n        return (javax.crypto.SecretKey)ks.getKey(alias,null);\n    }\n    private void mhaStoreToken(String value)throws Exception{\n        javax.crypto.Cipher c=javax.crypto.Cipher.getInstance("AES/GCM/NoPadding");c.init(javax.crypto.Cipher.ENCRYPT_MODE,mhaDriveKey());\n        JSONObject j=new JSONObject().put("iv",android.util.Base64.encodeToString(c.getIV(),android.util.Base64.NO_WRAP)).put("data",android.util.Base64.encodeToString(c.doFinal(value.getBytes("UTF-8")),android.util.Base64.NO_WRAP));\n        MhaMediaService.atomic(file("mha-drive-auth.json"),j.toString());\n    }\n    private String mhaLoadToken()throws Exception{\n        JSONObject j=MhaMediaService.read(file("mha-drive-auth.json"));if(j==null)return "";\n        javax.crypto.Cipher c=javax.crypto.Cipher.getInstance("AES/GCM/NoPadding");c.init(javax.crypto.Cipher.DECRYPT_MODE,mhaDriveKey(),new javax.crypto.spec.GCMParameterSpec(128,android.util.Base64.decode(j.getString("iv"),android.util.Base64.DEFAULT)));\n        return new String(c.doFinal(android.util.Base64.decode(j.getString("data"),android.util.Base64.DEFAULT)),"UTF-8");\n    }\n    private void mhaDriveToken()throws Exception{\n        String refresh="";try{refresh=mhaLoadToken();}catch(Exception ignored){}\n        if(!refresh.isEmpty()){try{JSONObject j=mhaRequest(MHA_BROKER+"/token","POST",new JSONObject().put("refresh_token",refresh),"");mhaDriveAccess=j.getString("access_token");return;}catch(Exception e){if(!"HTTP 401".equals(e.getMessage()))throw e;}}\n        String device=java.util.UUID.randomUUID().toString();JSONObject p=mhaRequest(MHA_BROKER+"/pair/start","POST",new JSONObject().put("device_id",device).put("device_name","Music Mha Android"),"");\n        String pin=p.getString("pin"), secret=p.getString("pair_token");\n        if(!pin.matches("[0-9]{6}"))throw new IOException("PIN inválido");\n        mhaDriveStatus("Drive · PIN "+pin+" · autoriza en tu navegador");\n        handler.post(()->{new android.app.AlertDialog.Builder(this).setTitle("Vincular Google Drive").setMessage("Código: "+pin+"\\nAutoriza en tu navegador normal. No se solicitan contraseñas en Music Mha.").setPositiveButton("Abrir navegador",(d,w)->{startActivity(new Intent(Intent.ACTION_VIEW,android.net.Uri.parse("https://playdrive-sync.vercel.app/playdrive?pin="+pin)));}).setNegativeButton("Cancelar",(d,w)->{try{MhaMediaService.atomic(file("mha-drive-cancel"),"1");}catch(Exception ignored){}}).show();});\n        long end=System.currentTimeMillis()+600000;while(System.currentTimeMillis()<end){mhaDriveCheck();Thread.sleep(2500);\n            JSONObject j=mhaRequest(MHA_BROKER+"/pair/status?pin="+pin+"&device_id="+mhaEnc(device)+"&pair_token="+mhaEnc(secret),"GET",null,"");\n            if("authorized".equals(j.optString("status"))){String r=j.getString("refresh_token");mhaStoreToken(r);mhaDriveAccess=j.getString("access_token");return;}\n            if("error".equals(j.optString("status"))||"expired".equals(j.optString("status")))throw new IOException("Vinculación expirada");\n        }throw new IOException("Vinculación expirada");\n    }\n    private JSONArray mhaList(String query)throws Exception{\n        JSONArray all=new JSONArray();String next="";\n        do{JSONObject j=mhaRequest(MHA_GDRIVE+"?q="+mhaEnc("trashed=false and ("+query+")")+"&fields="+mhaEnc("nextPageToken,incompleteSearch,files(id,name,size,md5Checksum,mimeType,appProperties)")+"&pageSize=1000"+(next.isEmpty()?"":"&pageToken="+mhaEnc(next)),"GET",null,mhaDriveAccess);\n            if(j.optBoolean("incompleteSearch"))throw new IOException("Drive devolvió búsqueda incompleta");JSONArray a=j.getJSONArray("files");for(int i=0;i<a.length();i++)all.put(a.getJSONObject(i));next=j.optString("nextPageToken");\n        }while(!next.isEmpty());return all;\n    }\n    private String mhaRoot()throws Exception{\n        JSONArray roots=mhaList("\'root\' in parents and name=\'Music Mha - Respaldo\' and mimeType="+mhaQuote(MHA_FOLDER));\n        if(roots.length()!=1)throw new IOException("Debe existir una sola carpeta Music Mha - Respaldo en Mi unidad");return roots.getJSONObject(0).getString("id");\n    }\n    private String mhaCreateFolder(String parent,String name,JSONObject props)throws Exception{\n        JSONObject j=new JSONObject().put("name",name).put("mimeType",MHA_FOLDER).put("parents",new JSONArray().put(parent));if(props!=null)j.put("appProperties",props);\n        return mhaRequest(MHA_GDRIVE+"?fields=id","POST",j,mhaDriveAccess).getString("id");\n    }\n    private String mhaEnsureFolder(String parent,String name)throws Exception{\n        JSONArray a=mhaList(mhaQuote(parent)+" in parents and name="+mhaQuote(name)+" and mimeType="+mhaQuote(MHA_FOLDER));\n        if(a.length()>1)throw new IOException("Hay carpetas duplicadas en la carga");\n        return a.length()==1?a.getJSONObject(0).getString("id"):mhaCreateFolder(parent,name,null);\n    }\n    private String mhaDigest(File f,String algorithm)throws Exception{\n        java.security.MessageDigest md=java.security.MessageDigest.getInstance(algorithm);try(InputStream in=new FileInputStream(f)){byte[] b=new byte[65536];int n;while((n=in.read(b))>0){mhaDriveCheck();md.update(b,0,n);}}\n        StringBuilder s=new StringBuilder();for(byte b:md.digest())s.append(String.format(java.util.Locale.ROOT,"%02x",b&255));return s.toString();\n    }\n    private void mhaUploadFile(String parent,String name,File f)throws Exception{\n        if(!f.isFile()||f.length()<=0)throw new IOException("Archivo ya no disponible: "+name);\n        mhaDriveCheck();String md5=mhaDigest(f,"MD5");\n        JSONArray a=mhaList(mhaQuote(parent)+" in parents and name="+mhaQuote(name));\n        for(int i=0;i<a.length();i++){JSONObject old=a.getJSONObject(i);if(md5.equals(old.optString("md5Checksum"))&&Long.toString(f.length()).equals(old.optString("size")))return;}\n        if(a.length()>0)throw new IOException("Archivo diferente con mismo nombre: "+name);\n        JSONObject meta=new JSONObject().put("name",name).put("parents",new JSONArray().put(parent));\n        java.net.HttpURLConnection init=mhaConn(MHA_GUPLOAD+"?uploadType=resumable&fields=id,size,md5Checksum","POST",mhaDriveAccess);\n        String session;try{byte[] b=meta.toString().getBytes("UTF-8");init.setDoOutput(true);init.setRequestProperty("Content-Type","application/json; charset=UTF-8");init.setRequestProperty("X-Upload-Content-Type","application/octet-stream");init.setRequestProperty("X-Upload-Content-Length",Long.toString(f.length()));init.setFixedLengthStreamingMode(b.length);try(OutputStream out=init.getOutputStream()){out.write(b);}if(init.getResponseCode()!=200)throw new IOException("No se pudo iniciar carga: "+init.getResponseCode());session=init.getHeaderField("Location");}finally{init.disconnect();}\n        if(session==null)throw new IOException("Drive no devolvió sesión de carga");\n        try(RandomAccessFile in=new RandomAccessFile(f,"r")){long offset=0,total=f.length();byte[] buf=new byte[4*1024*1024];while(offset<total){mhaDriveCheck();int len=(int)Math.min(buf.length,total-offset);in.seek(offset);in.readFully(buf,0,len);\n            java.net.HttpURLConnection c=mhaConn(session,"PUT","");try{c.setDoOutput(true);c.setRequestProperty("Content-Type","application/octet-stream");c.setRequestProperty("Content-Range","bytes "+offset+"-"+(offset+len-1)+"/"+total);c.setFixedLengthStreamingMode(len);try(OutputStream out=c.getOutputStream()){out.write(buf,0,len);}int code=c.getResponseCode();if(code==308){String range=c.getHeaderField("Range");long confirmed=range==null?0:Long.parseLong(range.substring(range.lastIndexOf(\'-\')+1))+1;if(confirmed<=offset||confirmed>offset+len)throw new IOException("Drive no confirmó el bloque");offset=confirmed;}else if(code==200||code==201){JSONObject done=new JSONObject(mhaReadResponse(c));if(!md5.equals(done.optString("md5Checksum"))||!Long.toString(total).equals(done.optString("size")))throw new IOException("Verificación de archivo fallida");offset=total;}else throw new IOException("Carga interrumpida · HTTP "+code);}finally{c.disconnect();}\n        }}\n    }\n    private void mhaDriveRun(JSONObject job)throws Exception{\n        mhaDriveCheck();mhaDriveToken();String root=mhaRoot();JSONArray groups=job.getJSONArray("groups");\n        for(int i=0;i<groups.length();i++){JSONObject group=groups.getJSONObject(i);JSONArray items=group.getJSONArray("items");File manifest=null;for(int k=0;k<items.length();k++){JSONObject e=items.getJSONObject(k);if(e.getString("name").equals("coleccion.json"))manifest=new File(e.getString("path"));}\n            if(manifest==null)throw new IOException("No hay manifiesto de colección");String key=mhaDigest(manifest,"SHA-256");String finalName=group.getString("title")+" · "+key.substring(0,10);String stageName=".mha-upload-"+key.substring(0,24);\n            JSONArray found=mhaList(mhaQuote(root)+" in parents and mimeType="+mhaQuote(MHA_FOLDER)+" and appProperties has { key=\'mhaBatch\' and value="+mhaQuote(key)+" }");\n            if(found.length()>1)throw new IOException("Carga duplicada; revisa Drive");JSONObject old=found.optJSONObject(0);if(old!=null&&finalName.equals(old.optString("name")))continue;\n            if(old!=null&&!stageName.equals(old.optString("name")))throw new IOException("La carpeta de carga cambió de nombre");\n            String dest=old!=null?old.getString("id"):mhaCreateFolder(root,stageName,new JSONObject().put("mhaBatch",key));\n            java.util.Map<String,String> folders=new java.util.HashMap<>();folders.put("",dest);\n            for(int pass=0;pass<2;pass++)for(int k=0;k<items.length();k++){JSONObject e=items.getJSONObject(k);String path=e.getString("name");boolean isManifest=path.equals("coleccion.json");if(isManifest!=(pass==1))continue;\n                String[] parts=path.split("/");String parent=dest,prefix="";for(int z=0;z<parts.length-1;z++){String part=parts[z];if(part.isEmpty()||part.equals(".")||part.equals(".."))throw new IOException("Ruta de colección inválida");prefix+=part+"/";String folder=folders.get(prefix);if(folder==null){folder=mhaEnsureFolder(parent,part);folders.put(prefix,folder);}parent=folder;}\n                String name=parts[parts.length-1];if(name.isEmpty()||name.equals(".")||name.equals(".."))throw new IOException("Nombre inválido");mhaDriveStatus("Drive · colección "+(i+1)+"/"+groups.length()+" · archivo "+(k+1)+"/"+items.length());mhaUploadFile(parent,name,new File(e.getString("path")));\n            }\n            mhaDriveCheck();mhaRequest(MHA_GDRIVE+"/"+mhaEnc(dest)+"?fields=id,name","PATCH",new JSONObject().put("name",finalName),mhaDriveAccess);\n        }\n    }\n    private void mhaDrivePoll(){\n        if(mhaDriveRunning||!file("mha-drive-request.json").isFile()||!file("mha-drive-go").exists())return;\n        file("mha-drive-go").delete();file("mha-drive-cancel").delete();mhaDriveRunning=true;\n        new Thread(()->{try{JSONObject job=MhaMediaService.read(file("mha-drive-request.json"));if(job==null)throw new IOException("Solicitud inválida");mhaDriveRun(job);mhaDriveStatus("Drive · carga completada. Actualiza JSON desde el dispositivo principal.");file("mha-drive-request.json").delete();file("mha-zip-active").delete();}catch(Exception e){mhaDriveStatus("Drive · "+(e.getMessage()==null?"Carga interrumpida":e.getMessage().replaceAll("https?://[^ ]+","[URL]"))+" · Reanudar en Ajustes");}finally{mhaDriveAccess="";mhaDriveRunning=false;}},"mha-drive-upload").start();\n    }\n'
edit13("mha-native/MhaActivity.java",drive_activity14)

edit13("mha-native/repackage.py",lambda s:s.split('\nm.set("package","com.hacktex.ytmrs.port.preview13")',1)[0]+"\n")

# Android library and Drive revision
edit13("Cargo.toml",lambda s:s.replace('version = "0.5.14"','version = "0.5.15"',1))
def service15(s):
    s=s.replace('        file("mha-drive-go").delete();','''        if(file("mha-offline").exists())return;
        try{startForegroundService(new Intent(this,DriveService.class));}
        catch(Exception ex){mhaDriveStatus("Abre la aplicación para subir a Drive");return;}
        file("mha-drive-go").delete();''')
    s=s.replace('if(file("mha-drive-cancel").exists())','if(file("mha-offline").exists()||file("mha-drive-cancel").exists())')
    s=s.replace('mhaUploadFile(parent,name,new File','driveStep=k;driveCount=items.length();mhaUploadFile(parent,name,new File')
    return s[:s.rfind('}')]+r'''
    static volatile int driveStep,driveCount;
    public static class DriveService extends android.app.Service {
        final Handler h=new Handler(Looper.getMainLooper());
        public IBinder onBind(Intent i){return null;}
        private Notification notice(String text,boolean active){
            return new Notification.Builder(this,"mha_drive")
                .setSmallIcon(android.R.drawable.stat_sys_upload)
                .setContentTitle("Music Mha · Google Drive").setContentText(text)
                .setStyle(new Notification.BigTextStyle().bigText(text))
                .setOnlyAlertOnce(true).setOngoing(active).setProgress(active?driveCount:0,active?driveStep:0,active&&driveCount==0)
                .setContentIntent(PendingIntent.getActivity(this,7155,new Intent(this,MhaActivity.class).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP),PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT)).build();
        }
        final Runnable update=new Runnable(){public void run(){
            String status="Preparando carga";
            try{status=new String(Files.readAllBytes(new File(getFilesDir(),"mha-drive-status.txt").toPath()),"UTF-8");}catch(Exception ignored){}
            boolean active=mhaDriveRunning;
            getSystemService(NotificationManager.class).notify(7155,notice(status,active));
            if(active)h.postDelayed(this,1200);else{stopForeground(STOP_FOREGROUND_DETACH);stopSelf();}
        }};
        public int onStartCommand(Intent i,int flags,int id){
            getSystemService(NotificationManager.class).createNotificationChannel(new NotificationChannel("mha_drive","Subidas a Drive",NotificationManager.IMPORTANCE_LOW));
            startForeground(7155,notice("Preparando carga",true));h.removeCallbacks(update);h.post(update);return START_NOT_STICKY;
        }
        public void onDestroy(){h.removeCallbacks(update);super.onDestroy();}
        public void onTimeout(int id,int type){try{new File(getFilesDir(),"mha-drive-cancel").createNewFile();}catch(Exception ignored){}stopSelf();}
    }
}
'''
edit13("mha-native/MhaActivity.java",service15)
edit13("mha-native/repackage.py",lambda s:s.replace('tree.write(work/', '''ET.SubElement(app,"service",{a("name"):"com.hacktex.ytmrs.port.MhaActivity$DriveService",a("exported"):"false",a("foregroundServiceType"):"dataSync"})
tree.write(work/'''))
edit13("src/proxy.rs",lambda s:s.replace('pub async fn mha_online()->bool{','pub async fn mha_online()->bool{if local_only(){return false}')+'''
pub static LOCAL_ONLY:std::sync::LazyLock<std::sync::atomic::AtomicBool>=std::sync::LazyLock::new(||std::sync::atomic::AtomicBool::new(crate::data_dir().join("mha-offline").exists()));
pub fn local_only()->bool{LOCAL_ONLY.load(std::sync::atomic::Ordering::Acquire)}
''')
edit13("src/ui/mod.rs",lambda s:s.replace('fn mha_local_search_scope(&self)->bool{','fn mha_local_search_scope(&self)->bool{crate::proxy::local_only()||'))
edit13("src/ui/palette.rs",lambda s:'\n'.join(l for l in s.split('\n') if 'Command::Go(Page::Transfer)' not in l))
def pages15(s):
    s=s.replace('super::transfer::settings_section(app, ui);','super::mha_native::drive_settings(ui);')
    s=s.replace('    super::mha_native::mha_layout_settings(ui);','    settings_section(ui,"Interfaz y automóvil",None,None,|ui|super::mha_native::mha_layout_settings(ui));')
    s=s.replace('            settings_language(app, ui);','''            settings_section(ui,"Conectividad",None,None,|ui|{
                let mut on=crate::proxy::local_only();
                setting_row(ui,"Modo sin conexión",Some("Usar tu biblioteca local"),|ui|{toggle(ui,&mut on,"Modo sin conexión");});
                if on!=crate::proxy::local_only(){
                    let p=crate::data_dir().join("mha-offline");
                    if on{let _=std::fs::write(p,b"1");}else{let _=std::fs::remove_file(p);}
                    crate::proxy::LOCAL_ONLY.store(on,std::sync::atomic::Ordering::Release);
                    app.offline=on;
                }
            });
            settings_language(app, ui);''')
    s=s.replace('fn explore(app: &mut App, ui: &mut Ui, now: f64) {','fn explore(app: &mut App, ui: &mut Ui, now: f64) {if crate::proxy::local_only(){mha_home(app,ui,now);return}')
    a=s.index('    let mut lists=',s.index('fn mha_local_search('));b=s.index('    ui.heading(format!("Canciones',a);c=s.index('\n}',b)
    s=s[:a]+s[b:c]+'\n'+s[a:b]+s[c:]
    s=s.replace('    let v=std::sync::Arc::new(crate::downloads::mha_indexed());\n    ctx.data_mut(|d|d.insert_temp(id,(stamp,v.clone())));v','''    static BUSY:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(false);
    if !BUSY.swap(true,std::sync::atomic::Ordering::AcqRel){
        let c=ctx.clone();
        std::thread::spawn(move||{
            let v=std::sync::Arc::new(crate::downloads::mha_indexed());
            c.data_mut(|d|d.insert_temp(id,(stamp,v)));
            BUSY.store(false,std::sync::atomic::Ordering::Release);c.request_repaint();
        });
    }
    ctx.data(|d|d.get_temp::<((u64,usize),Tracks)>(id)).map(|(_,v)|v).unwrap_or_default()''')
    s=s.replace('let id=egui::Id::new("mha-home-feed-v2");','let id=egui::Id::new(("mha-home-feed-v2",app.page==Page::Explore));').replace('let seed_id=egui::Id::new("mha-home-seed");','let seed_id=egui::Id::new(("mha-home-seed",app.page==Page::Explore));')
    s=s.replace('page_title(ui,"Inicio");','page_title(ui,if app.page==Page::Explore{"Explorar sin conexión"}else{"Inicio"});')
    s=s.replace('if tracks.is_empty(){ui.label("Descarga música desde Explorar','if tracks.is_empty()&&crate::downloads::looks()>0{ui.spinner();return}\n    if tracks.is_empty(){ui.label("Descarga música desde Explorar')
    s=s.replace('let tracks:Vec<_>=all.iter().filter','let tracks:Vec<_>=all.iter().filter')
    return s
edit13("src/ui/pages.rs",pages15)
def native15(s):
    a=s.index('    ui.separator();ui.strong("Subir colecciones');b=s.index('    for (key,label)',a)
    block=s[a:b].replace('ui.separator();ui.strong("Subir colecciones a Google Drive");','')
    s=s[:a]+s[b:]+'''\npub(super) fn drive_settings(ui:&mut egui::Ui){
    super::pages::settings_section(ui,"Google Drive",None,None,|ui|{
'''+block+'''    });
}
'''
    return s.replace('if ctx.data(|d|d.get_temp::<Instant>(bid)).is_none_or','if ctx.data_mut(|d|d.get_temp_mut_or_insert_with::<Instant>(bid,||bn).elapsed())>Duration::from_secs(120) && ctx.data(|d|d.get_temp::<Instant>(bid)).is_none_or')
edit13("src/ui/mha_native.rs",native15)
edit13("src/ui/nowplaying.rs",lambda s:s.replace('if !car_video && app.look().background.video_backdrop','if !cfg!(target_os="android") && !car_video && app.look().background.video_backdrop').replace('if !car_video && app.ambient_light','if !cfg!(target_os="android") && !car_video && app.ambient_light'))
edit13("src/backend.rs",lambda s:s.replace('pub fn request(&self, req: Req) {','''pub fn request(&self, req: Req) {
        if crate::proxy::local_only() && matches!(&req,Req::Explore(_)|Req::Search(_)|Req::SearchIn{..}|Req::SearchMore{..}|Req::Suggest{..}|Req::Radio{..}|Req::Reachable|Req::Canvas(_)|Req::ArtistPicture{..}|Req::Account|Req::Channels|Req::ServerQueue|Req::SongRating{..}|Req::Comments{..}|Req::LyricsExtras{..}){return}''').replace('let found = async { innertube::video_stream','if crate::proxy::local_only(){return Ok(Some(Resp::VideoStream{video_id,max_height,stream:None}));}let found = async { innertube::video_stream').replace('Resp::MusicVideo { video: self.music_video','if crate::proxy::local_only(){return Ok(Some(Resp::MusicVideo{video:None,song:song.id}));}Resp::MusicVideo { video: self.music_video'))
edit13("src/proxy.rs",lambda s:s.replace('    match (s, s.resolve()) {','''    let b=b.proxy(reqwest::Proxy::custom(|_|if local_only(){Some("http://127.0.0.1:1")}else{None}));
    match (s, s.resolve()) {''',1))
edit13("src/ui/pages.rs",lambda s:s.replace('Page::Transfer => super::transfer::page(app, ui, now),','Page::Transfer => mha_home(app,ui,now),').replace('let mut cards=crate::mha_library::list_summaries();','let mut cards=crate::mha_library::list_summaries();cards.reverse();'))
edit13("src/ui/mha_native.rs",lambda s:s.replace('if ctx.data_mut(|d|d.get_temp_mut_or_insert_with::<Instant>(bid,||bn).elapsed())>Duration::from_secs(120) && ctx.data(|d|d.get_temp::<Instant>(bid)).is_none_or','if ctx.data(|d|d.get_temp::<Instant>(bid)).is_none(){ctx.data_mut(|d|d.insert_temp(bid,bn));}\n    if ctx.data(|d|d.get_temp::<Instant>(bid)).is_some_and'))
