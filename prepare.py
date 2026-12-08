import sys,re,base64
from pathlib import Path
root=Path(sys.argv[1]); here=Path(__file__).parent
j=root/'app/src/main/java/com/stradaos/launcher'
def read(name): return (j/name).read_text()
def save(name,s): (j/name).write_text(s)
def rep(s,a,b):
    if a not in s: raise RuntimeError('Missing anchor: '+a[:100])
    return s.replace(a,b,1)
def method(s,signature,body):
    start=s.index(signature)
    opening=s.index('{',start)
    # Skip comments and Java quoted literals when finding the matching brace.
    token=re.compile(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|[{}]')
    depth=0
    for m in token.finditer(s,opening):
        if m.group()=='{': depth+=1
        elif m.group()=='}':
            depth-=1
            if depth==0: return s[:opening+1]+'\n'+body+'\n    '+s[m.start():]
    raise RuntimeError('Unclosed method '+signature)

# App identity remains entirely separate from Music Mha and StradaOS.
p=root/'app/build.gradle'; s=p.read_text()
s=rep(s,"applicationId 'com.stradaos.launcher'","applicationId 'com.hacktex.mh car'.replace(' ','')") if False else rep(s,"applicationId 'com.stradaos.launcher'","applicationId 'com.hacktex.mhacar'")
s=rep(s,"versionName '2.47.1'","versionName '0.2.0'")
s=rep(s,"versionCode 85","versionCode 2")
s=s.replace("appLabel: 'StradaOS'","appLabel: 'Mha CarOS'").replace("'StradaOS Prueba'","'Mha CarOS Prueba'")
s=s.replace('StradaOS-\${variant.versionName}.apk','Mha-CarOS-\${variant.versionName}.apk')
p.write_text(s)
p=root/'app/src/main/AndroidManifest.xml';s=p.read_text()
s=s.replace('android:usesCleartextTraffic="true"','android:usesCleartextTraffic="false"').replace('android:largeHeap="true"','android:largeHeap="false"')
for perm in ['REQUEST_INSTALL_PACKAGES','REQUEST_DELETE_PACKAGES','CHANGE_WIFI_MULTICAST_STATE','KILL_BACKGROUND_PROCESSES','SYSTEM_ALERT_WINDOW']:
    s=re.sub(r'\s*<uses-permission android:name="android.permission.'+perm+r'"\s*/>', '', s)
s=re.sub(r'\s*<service android:name="com.stradaos.launcher.NotifArt"[\s\S]*?</service>','',s)
s=rep(s,'<uses-permission android:name="android.permission.INTERNET"/>','<uses-permission android:name="android.permission.INTERNET"/>\n    <uses-permission android:name="android.permission.CALL_PHONE"/>\n    <uses-permission android:name="android.permission.READ_CONTACTS"/>')
s=rep(s,'<application android:label=', '<application android:allowBackup="false" android:label=')
p.write_text(s)

s=read('Main.java')
s=rep(s,'        migrateOrSetup();', '''        migrateOrSetup();
        if(!prefs.getBoolean("mha_initial",false)){
            prefs.edit().putBoolean("mha_initial",true).putBoolean("setup_done",true)
                .putString("car_name","Ford Fiesta 2019").putInt("accent",0xFF168CFF)
                .putString("layout_mode","horizontal").putString("dock_mode","compact")
                .putInt("font_size",2).putBoolean("show_car",false).putBoolean("show_player",true)
                .putBoolean("weather_on",true).putBoolean("map_live",true)
                .putString("nav_app","internal").putInt("map_provider",6).apply();
        }
        prefs.edit().putBoolean("auto_update",false).putBoolean("cover_online",false)
            .putBoolean("link_on",false).putBoolean("obd_on",false).remove("ai_key").remove("ai_url")
            .putBoolean("nav_tls_compat",false).apply();''')
s=rep(s,'        root.removeAllViews();','        mhaClose();\n        root.removeAllViews();')
s=rep(s,'        showCar = prefs.getBoolean("show_car", true);','        showCar = false;')
s=rep(s,'        sideDock = "side".equals(dm);','        sideDock = false;')
s=rep(s,'        compactDock = "compact".equals(dm);','        compactDock = true;')
s=rep(s,'        noDock = "none".equals(dm);','        noDock = false;')
s=method(s,'private boolean premiumActive()','        return false;')
s=method(s,'private void buildDock()','        mhaDock();')
s=method(s,'private boolean phoneOn()','        return false;')
s=method(s,'private void syncLink()','        LinkServer.stop();')
s=method(s,'private void openPhonePanel()','        mhaPhone(false);')
s=method(s,'private void openVehiclePanel()','        mhaVehicle();')
s=method(s,'private boolean obdOn()','        return false; // Bluetooth/USB OBD extension not enabled in initial build')
s=method(s,'private Bitmap onlineCover()','        return null;')
s=method(s,'private void testCovers()','        toast("Las carátulas vienen de Music Mha.");')
s=method(s,'private void openMusicApp()','''        if(launchPkg("com.hacktex.ytmrs.port")) return;
        if(launchPkg("com.hacktex.ytmrs.port.debug")) return;
        toast("Instala Music Mha.");''')
s=rep(s,'    private void showTrack(NowPlaying.Track t) {','    private void showTrack(NowPlaying.Track t) {\n        if(!"ms".equals(t.origin))return;')
s=rep(s,'    private void showSpeed() {','    private void showSpeed() {\n        mhaUpdateSpeed();')
s=rep(s,'setGps(true, l.hasSpeed() ? l.getSpeed() * 3.6f : 0);','setGps(l.hasSpeed(), l.hasSpeed() ? l.getSpeed() * 3.6f : 0);')
s=rep(s,'    public void onBackPressed() {','    public void onBackPressed() {\n        if(mhaPanel!=null){mhaClose();return;}')
s=rep(s,'        if (e.getAction() == MotionEvent.ACTION_DOWN) idleReset();','''        if(e.getActionMasked()==MotionEvent.ACTION_DOWN) mhaStartX=e.getX();
        if(e.getActionMasked()==MotionEvent.ACTION_UP && mhaPanel==null && settingsView==null && drawer==null
            && mhaStartX>root.getWidth()*0.88f && mhaStartX-e.getX()>root.getWidth()*0.16f){
            MotionEvent cancel=MotionEvent.obtain(e);cancel.setAction(MotionEvent.ACTION_CANCEL);
            super.dispatchTouchEvent(cancel);cancel.recycle();mhaVehicle();return true;
        }
        if (e.getAction() == MotionEvent.ACTION_DOWN) idleReset();''')
s=rep(s,'        super.onActivityResult(req, res, data);','''        super.onActivityResult(req, res, data);
        if(req==MHA_ZIP){if(res==RESULT_OK&&data!=null&&data.getData()!=null)mhaImport(data.getData());return;}''')
s=rep(s,'    public void onRequestPermissionsResult(int req, String[] perms, int[] res) {','''    public void onRequestPermissionsResult(int req, String[] perms, int[] res) {
        if(req==MHA_CONTACTS){if(res.length>0&&res[0]==PackageManager.PERMISSION_GRANTED)mhaPhone(true);return;}
        if(req==MHA_CALL){if(res.length>0&&res[0]==PackageManager.PERMISSION_GRANTED)mhaCall(mhaPendingCall);return;}''')
s=method(s,'private void checkUpdates(final boolean manual)','        if(manual)toast("Actualización manual externa; sin conexiones de actualización.");')
s=method(s,'private void autoChecks()','''        if(!hasWindowFocus()||settingsView!=null||drawer!=null)return;
        if(!homeAsked&&prefs.getBoolean("setup_done",false)&&!prefs.getBoolean("home_never",false)&&askDefaultHome(null))return;
        if(oilAlert())return;maintAlert();''')
s=method(s,'private void catAbout(LinearLayout body)','''        LinearLayout c=section(body,"Mha CarOS 0.2.0");
        row(c,"Basado en StradaOS 2.47.1","GPL-3.0 · lordnordic-debug",null,null);
        row(c,"Mapas","© colaboradores de OpenStreetMap; Mapsforge",null,null);
        row(c,"Clima","Open-Meteo · datos aproximados de ubicación",null,null);
        row(c,"Privacidad","Sin actualizaciones automáticas, IA o carátulas externas. Solo servicios autorizados HTTPS.",null,null);''')
s=method(s,'private void catMusic(LinearLayout body)','''        LinearLayout c=section(body,"Music Mha");
        row(c,"Acceso a sesión multimedia","Permiso de notificaciones requerido por Android para leer la sesión",Modern.notificationAccess(this)?"Activo":"Inactivo",()->{
            try{startActivity(new Intent("android.settings.ACTION_NOTIFICATION_LISTENER_SETTINGS"));}catch(Exception e){notifAccessAdb();}
        });
        row(c,"Abrir Music Mha","Reproductor independiente",null,()->openMusicApp());''')
s=method(s,'private void catConnection(LinearLayout body)','''        LinearLayout c=section(body,"Conectividad local");
        row(c,"Teléfono y contactos","Utiliza la telefonía y agenda disponibles en Android",null,()->mhaPhone(false));
        row(c,"Bluetooth","Ajustes de Android",null,()->{try{startActivity(new Intent(Settings.ACTION_BLUETOOTH_SETTINGS));}catch(Exception e){toast("No disponible");}});''')
s=method(s,'private void catStyle(LinearLayout body)','''        LinearLayout c=section(body,"Mha CarOS");
        row(c,"Tema base","Sin compras, licencias remotas ni temas de pago",null,null);
        row(c,"Vista del vehículo","Ford Fiesta sedán · rotación táctil",null,()->mhaVehicle());''')
s=method(s,'private void catVehicle(LinearLayout body)','''        LinearLayout c=section(body,"Ford Fiesta 2019");
        row(c,"Vista 360°","Desliza en el borde derecho del inicio",null,()->mhaVehicle());
        row(c,"Velocidad","GPS · se muestra solo con lectura reciente",null,null);
        row(c,"Presión de neumáticos","35 PSI como referencia; no se mide sin TPMS",null,null);''')
# Add vehicle entry on top bar (always available) via first clock region is not assumed; edge gesture + settings entry.
# Route existing internal Settings shortcut into Mha settings, not system settings.
s=rep(s,'else if ("settings".equals(id)) openSlot(4);','else if ("settings".equals(id)) showSettings(C_HOME);')
s=s[:s.rfind('}')]+(here/'mha_main_fragment.java').read_text()+'\n}\n'
save('Main.java',s)

s=read('MediaWatcher.java')
s=rep(s,'    private void pick(List<MediaController> list) {','''    private void pick(List<MediaController> list) {
        List<MediaController> only=new ArrayList<MediaController>();
        if(list!=null)for(MediaController mc:list)if(mc.getPackageName().equals("com.hacktex.ytmrs.port")||mc.getPackageName().equals("com.hacktex.ytmrs.port.debug"))only.add(mc);
        list=only;''')
save('MediaWatcher.java',s)
# Central direct HTTP boundary. System trust store, exact HTTPS host allowlist and no redirects.
s=read('Net.java')
s=s.replace('(HttpURLConnection) new URL(url).openConnection()','mhaOpen(url)')
# Remove legacy alternate TLS override for this Android 11 target.
s=s.replace('if (c instanceof HttpsURLConnection && factory != null) ((HttpsURLConnection) c).setSSLSocketFactory(factory);','')
s=s.replace('if (c instanceof HttpsURLConnection && f != null) ((HttpsURLConnection) c).setSSLSocketFactory(f);','')
s=s.replace('StradaOS (Android head unit launcher; offline maps)','MhaCarOS/0.1 (Android navigation)').replace('StradaOS/2.1 (Android head unit launcher)','MhaCarOS/0.1 (Android navigation)')
s=s[:s.rfind('}')]+'''
    private static HttpURLConnection mhaOpen(String raw) throws Exception {
        URL u=new URL(raw);String host=u.getHost().toLowerCase(java.util.Locale.US);
        java.util.Set<String> allowed=new java.util.HashSet<String>(java.util.Arrays.asList(
            "tile.openstreetmap.org","api.open-meteo.com","download.mapsforge.org",
            "photon.komoot.io","nominatim.openstreetmap.org","router.project-osrm.org","routing.openstreetmap.de"));
        if(!"https".equals(u.getProtocol())||!allowed.contains(host)||u.getUserInfo()!=null||(u.getPort()!=-1&&u.getPort()!=443))
            throw new java.io.IOException("Mha CarOS: destino de red bloqueado");
        HttpURLConnection c=(HttpURLConnection)u.openConnection();c.setInstanceFollowRedirects(false);return c;
    }
}
'''
save('Net.java',s)
s=read('Nav.java')
s=method(s,'static byte[] navGet(Context c, String url, int timeoutMs) throws Exception','        return Net.get(url,timeoutMs);')
# Disable alternate direct connection path even if called later.
s=method(s,'private static byte[] httpGetWithFactory(String url, int timeoutMs, SSLSocketFactory f) throws Exception','        return Net.get(url,timeoutMs);')
save('Nav.java',s)
s=read('Weather.java')
s=method(s,'static String city(Context c, double lat, double lon)','        String city=c.getSharedPreferences("launcher",0).getString("weather_city","");return city.isEmpty()?"":city;')
s=rep(s,'coord(lat, plain), coord(lon, plain)','coord(lat, true), coord(lon, true)')
save('Weather.java',s)
s=read('LiveMapView.java')
s=rep(s,'new File(c.getCacheDir(), "tiles_v3")','new File(c.getFilesDir(), "mha_tiles_v1")')
s=rep(s,'static int provider = 1;','static int provider = 6;')
# Keep regular viewed-tile caching; disable speculative prefetch.
s=method(s,'private void prefetch(OfflineMap fm, double fx, double fy, int lv, float cx, float cy, float w, float h, boolean rot)','        // No speculative downloads.')
s=s.replace('60L * 1024 * 1024','256L * 1024 * 1024').replace('45L * 1024 * 1024','220L * 1024 * 1024')
s=rep(s,'                                os.close();\n                                netErrors = 0;','                                os.close();\n                                trimDisk();\n                                netErrors = 0;')
save('LiveMapView.java',s)
s=read('DtcInfo.java');s=method(s,'static boolean aiReady(Context c)','        return false;');save('DtcInfo.java',s)
# Built-in reference preview; higher fidelity 16-angle set can be imported from local ZIP.
a=root/'app/src/main/assets/mha';a.mkdir(parents=True,exist_ok=True)
(a/'fiesta_preview.webp').write_bytes(base64.b64decode((here/'preview.b64').read_text()))
print('Mha CarOS overlay prepared')

# Mha 0.2: owned native UI and bundled frames.
s=read('Main.java')
s=rep(s,'        prefs.edit().putBoolean("auto_update",false).putBoolean("cover_online",false)', '''        prefs.edit().putString("center_card","map").putString("conn_buttons","none").putString("layout_mode","horizontal")
            .putBoolean("idle_on",false).putBoolean("map_gauge",false).putBoolean("show_car",false)
            .putBoolean("auto_update",false).putBoolean("cover_online",false)''')
s=rep(s,'        showPlayer = prefs.getBoolean("show_player", true);','        showPlayer = !mhaMapExpanded;')
s=rep(s,'        carSpeed = prefs.getBoolean("car_speed", true);','        carSpeed = false;')
s=rep(s,'        playerLeft = "left".equals(prefs.getString("player_side", "right"));','        playerLeft = false;')
s=rep(s,'        audW = showCar ? 248 : 300;','        audW = 350;')
s=rep(s,'        oilHome = carSpeed && prefs.getBoolean("oil_home", true);','        oilHome = false;')
s=rep(s,'        String cm = prefs.getString("conn_buttons", "both");','        String cm = "none";')
s=rep(s,'        boolean wx = nBtn < 2 && prefs.getBoolean("weather_on", true) && !(premium && !mapOnly);','        boolean wx = false;')
s=rep(s,'        right.addView(weatherBox);','        // Weather is below the music card.')
s=rep(s,'        row.addView(dateTv);','        row.addView(dateTv);\n        TextView mhaBrand=tv("Mha CarOS",18,TEXT,true);mhaBrand.setPadding((int)(16*s),0,0,0);row.addView(mhaBrand);')
s=s.replace('mhaStartX>root.getWidth()*0.88f','mhaStartX>root.getWidth()*0.63f')
s=method(s,'private void buildAudioCard()','        mhaAudio();')
s=method(s,'private void showSettings0(int cat)','        mhaSettingsPage(cat);')
s=method(s,'private void openSettings()','        showSettings(C_HOME);')
s=rep(s,'        glp.topMargin = (int) (76 * s);','        glp.topMargin = (int) (60 * s);\n        glp.bottomMargin=mhaDockHeight();')
s=rep(s,'        root.addView(drawer, new FrameLayout.LayoutParams(-1, -1));','        root.addView(drawer, new FrameLayout.LayoutParams(-1, -1));\n        mhaOverlayDock(drawer);mhaTintAll(root);')
s=s.replace('grid.setNumColumns(vertical ? 4 : 6);','grid.setNumColumns(4);')
s=rep(s,'    private void renderTrack() {','    private void renderTrack() {\n        mhaUpdatePalette();')
s=rep(s,'    private void updateProgress() {','    private void updateProgress() {\n        if(mhaProgress!=null)mhaProgress.setProgress(durMs>0&&posKnown?(int)Math.max(0,Math.min(1000,currentPos()*1000.0/durMs)):0);')
s=rep(s,'    private void showWeather() {','    private void showWeather() {\n        mhaShowWeather();')
s=s.replace('sourceTv.setText(curSource != null ? I18n.t(curSource).toUpperCase(I18n.loc) : "");','sourceTv.setText("Music Mha");')
s=s.replace('sourceTv.setText("");','sourceTv.setText("Music Mha");')
s=rep(s,'            if (!validLoc(l)) return;   // 0,0 sin señal (#37): cuenta como «sin GPS»\n            lastFix = SystemClock.elapsedRealtime();','''            if(!validLoc(l))return;
            long now=SystemClock.elapsedRealtime();
            if(l.getElapsedRealtimeNanos()>0&&now-l.getElapsedRealtimeNanos()/1000000L>8000)return;
            if(prefs.getBoolean("mha_gps_filter",true)){
                MhaGpsFilter.Fix fix=mhaGps.apply(l.getLatitude(),l.getLongitude(),l.hasAccuracy()?l.getAccuracy():35,
                    l.hasSpeed()?l.getSpeed()*3.6f:Float.NaN,l.hasBearing()?l.getBearing():Float.NaN,now);
                if(fix==null)return;
                Location filtered=new Location(l);filtered.setLatitude(fix.lat);filtered.setLongitude(fix.lon);
                if(Float.isNaN(fix.kmh))filtered.removeSpeed();else filtered.setSpeed(fix.kmh/3.6f);
                if(Float.isNaN(fix.bearing))filtered.removeBearing();else filtered.setBearing(fix.bearing);
                l=filtered;
            }
            lastFix=now;''')
s=rep(s,'if (lastFix == 0 && validLoc(l)) feedMap(l);','if (lastFix == 0 && !mhaGps.hasFix() && validLoc(l)) feedMap(l);')
s=rep(s,'        if (!ok && speedTv != null) lastFix = 0;','        // Missing speed does not invalidate a coordinate.')
s=rep(s,'            if (lastFix > 0 && SystemClock.elapsedRealtime() - lastFix > 6000) setGps(false, 0);','            if(lastFix>0&&SystemClock.elapsedRealtime()-lastFix>6000){lastFix=0;setGps(false,0);updateMapTag();}')
s=rep(s,'public void onProviderDisabled(String p) { setGps(false, 0); }','public void onProviderDisabled(String p) { lastFix=0;setGps(false,0);updateMapTag(); }')
s=method(s,'private void catLook(LinearLayout body)','''        LinearLayout c=section(body,"Tema Mha");
        toggle(c,"Colores de la canción","Usa la portada local de Music Mha",prefs.getBoolean("mha_dynamic",true),i->{
            prefs.edit().putBoolean("mha_dynamic",i==1).apply();mhaPaletteBitmap=null;
            if(i==0){if(mhaPaletteAnim!=null)mhaPaletteAnim.cancel();mhaAccent=0xff168cff;mhaApplyPalette();}
            else mhaUpdatePalette();showSettings(C_LOOK);
        });
        row(c,"Diseño","6.5 pulgadas · menú fijo · alto contraste",null,null);
        row(c,"Animación del vehículo","16 imágenes locales, sin motor 3D",null,()->mhaVehicle());''')
s=method(s,'private void catMapWeather(LinearLayout body)','''        LinearLayout c=section(body,"GPS y mapa");
        toggle(c,"Estabilizar GPS","Ancla la posición cuando estás detenido",prefs.getBoolean("mha_gps_filter",true),i->{prefs.edit().putBoolean("mha_gps_filter",i==1).apply();showSettings(C_MAP);});
        toggle(c,"Norte arriba","Desactivado = sigue la dirección en movimiento",!prefs.getBoolean("map_heading",false),i->{prefs.edit().putBoolean("map_heading",i==0).apply();LiveMapView.headingUp=i==0;if(liveMap!=null)liveMap.invalidate();showSettings(C_MAP);});
        row(c,"Diagnóstico GPS","Permisos y señal",null,()->fixGps());
        LinearLayout off=section(body,"Mapas sin internet");
        row(off,"Descargar mapa regional","Mapa vectorial Mapsforge",MapDownload.status(this),()->{if(MapDownload.running||MapDownload.paused(this))downloadOptions();else chooseMapToDownload("");});
        row(off,"Abrir mapa .map","Seleccionar mapa local",null,()->pickMapFile());
        row(off,"Administrar mapa local","Quitar o borrar mapa descargado",null,()->mapFileOptions());
        row(off,"Caché automática","Hasta 256 MB de áreas visualizadas",null,null);
        LinearLayout w=section(body,"Clima");
        toggle(w,"Mostrar clima","Datos aproximados de Open-Meteo",prefs.getBoolean("weather_on",true),i->{prefs.edit().putBoolean("weather_on",i==1).apply();refreshWeatherNow();showSettings(C_MAP);});
        row(w,"Actualizar clima","Requiere internet",null,()->refreshWeatherNow());''')
s=method(s,'private void catSystem(LinearLayout body)','''        LinearLayout c=section(body,"Sistema");
        row(c,"Permisos de Mha CarOS","Ubicación, teléfono y contactos según necesidad",null,()->{
            try{startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,Uri.parse("package:"+getPackageName())));}catch(Exception e){toast("No disponible");}
        });
        row(c,"Ajustes de Android","Wi-Fi, SIM, launcher predeterminado",null,()->openSystemSettings());
        row(c,"Regresar al inicio","Sin cerrar Mha CarOS",null,()->mhaHome(false));''')
def brand(m):
    v=m.group()
    if any(x in v.lower() for x in ('http','github','com.stradaos','basado en stradaos','stradaos link','stradadiag')):return v
    return v.replace('StradaOS','Mha CarOS').replace('STRADAOS','MHA CAROS')
s=re.sub(r'"(?:\\.|[^"\\])*"',brand,s)
save('Main.java',s)
s=read('PlayerArt.java')
s=rep(s,'    public void setProgress(float p) {','    void setMhaAccent(int c){prog.setColor(c);knob.setColor(c);invalidate();}\n    public void setProgress(float p) {')
save('PlayerArt.java',s)
p=root/'app/build.gradle';s=p.read_text().replace("'StradaOS Play Prueba'","'Mha CarOS'").replace("'Mha CarOS Prueba'","'Mha CarOS'").replace('StradaOS-Play-', 'Mha-CarOS-Play-').replace('StradaOS-','Mha-CarOS-');p.write_text(s)
p=root/'app/src/main/AndroidManifest.xml';s=p.read_text().replace('android:label="StradaOS · música"','android:label="Mha CarOS · música"');p.write_text(s)
for p in (root/'app/src/main/res').glob('values*/strings.xml'):
    p.write_text(p.read_text().replace('StradaOS','Mha CarOS'))
import struct,zlib
def png(w,h):
    def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    pix=bytearray()
    for y in range(h):
        pix.append(0)
        for x in range(w):
            X,Y=x/w,y/h
            def d(l):
                a,b,c,e=l;v=(c-a,e-b);k=max(0,min(1,((X-a)*v[0]+(Y-b)*v[1])/(v[0]**2+v[1]**2)))
                return ((X-a-k*v[0])**2+(Y-b-k*v[1])**2)**.5
            pix.extend((79,179,255,255) if min(map(d,[(.23,.73,.23,.28),(.23,.28,.50,.58),(.50,.58,.77,.28),(.77,.28,.77,.73)]))<.055 else (11,21,34,255))
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(pix,9))+chunk(b'IEND',b'')
assets=root/'app/src/main/assets'
(assets/'logo.png').write_bytes(png(128,128))
for icon in (root/'app/src/main/res').glob('drawable*/ic_launcher.*'):
    if icon.suffix=='.png':icon.write_bytes(png(128,128))
    elif icon.suffix=='.xml':icon.write_text('<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="48dp" android:height="48dp" android:viewportWidth="48" android:viewportHeight="48"><path android:fillColor="#0B1522" android:pathData="M0,0H48V48H0Z"/><path android:strokeColor="#4FB3FF" android:strokeWidth="4" android:strokeLineCap="round" android:strokeLineJoin="round" android:fillColor="#00000000" android:pathData="M11,35V13L24,28L37,13V35"/></vector>')
for i,line in enumerate((here/'fiesta_frames.b64').read_text().splitlines()):
    data=base64.b64decode(line,validate=True);assert data[:4]==b'RIFF' and data[8:12]==b'WEBP'
    (assets/'mha'/('fiesta_%02d.webp'%i)).write_bytes(data)
assert len(list((assets/'mha').glob('fiesta_[0-9][0-9].webp')))==16
(j/'MhaGpsFilter.java').write_text((here/'MhaGpsFilter.java').read_text())
print('Mha CarOS 0.2 overlay prepared')
