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
s=s.replace("StradaOS-${variant.versionName}.apk","Mha-CarOS-${variant.versionName}.apk")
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
        row(c,"Cambiar aplicación de inicio","Elige otro inicio antes de detener o quitar CarOS",null,()->mhaSystem("android.settings.HOME_SETTINGS",false));
        row(c,"Forzar detención de CarOS","Confirma Forzar detención en Android",null,()->mhaSystem(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,true));
        row(c,"Desinstalar CarOS","Android pedirá confirmación. Music Mha se conserva.",null,()->mhaSystem(Intent.ACTION_UNINSTALL_PACKAGE,true));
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

# Mha CarOS 0.3: background media connection, offline-first Mexico map and scheduled commute.
s=read('Main.java')
s=rep(s,'        if (mediaWatcher != null) mediaWatcher.start();','''        if (mediaWatcher != null) mediaWatcher.start();
        mhaMusicStartup();''')
s=rep(s,'            lastFixAny = lastFix;','''            lastFixAny = lastFix;
            mhaOfflineMapTick(l);
            mhaCommuteTick(l);''')
# Force the integrated navigation search to stay accessible even on existing installs.
s=rep(s,'        migrateOrSetup();','''        migrateOrSetup();
        prefs.edit().putString("nav_app","internal").putBoolean("map_live",true).apply();''')
s=rep(s,'        row.addView(mhaBrand);','        row.addView(mhaBrand);') if '        row.addView(mhaBrand);' in s else s
# Independently display GPS speed in the launcher top row, no map or network dependency.
s=rep(s,'row.addView(mhaBrand);','''row.addView(mhaBrand);
        mhaHomeSpeed=tv("— km/h",16,TEXT,true);mhaHomeSpeed.setPadding((int)(12*s),0,0,0);row.addView(mhaHomeSpeed);mhaUpdateSpeed();''')
s=rep(s,'    private void mhaUpdateSpeed(){','''    private void mhaUpdateSpeed(){
        boolean valid=lastOk&&lastFix>0&&SystemClock.elapsedRealtime()-lastFix<6000;
        if(mhaHomeSpeed!=null)mhaHomeSpeed.setText(valid?Math.round(lastKmh)+" km/h":"— km/h");''')
# Preserve good speed readings independently of whether the coordinate smoother accepts a fix.
s=rep(s,'                if(fix==null)return;','''                if(fix==null){
                    if(l.hasSpeed()&&l.getSpeed()>=0&&l.hasAccuracy()&&l.getAccuracy()<=65){
                        lastFix=now;lastFixAny=now;setGps(true,l.getSpeed()*3.6f);
                    }
                    return;
                }''')
s=rep(s,'        row(c,"Abrir Music Mha","Reproductor independiente",null,()->openMusicApp());','''        toggle(c,"Reanudar música al arrancar","Conecta con la sesión de Music Mha sin abrir su pantalla",prefs.getBoolean("mha_auto_music",true),i->{
            prefs.edit().putBoolean("mha_auto_music",i==1).apply();mhaResetMusic();if(i==1)mhaMusicStartup();showSettings(C_MUSIC);
        });
        row(c,"Probar reanudación",mhaStatus,null,()->{mhaResetMusic();mhaHome(false);mhaMusicStartup();});
        row(c,"Abrir Music Mha","Solo si deseas abrir el reproductor o iniciar su motor",null,()->openMusicApp());''')
s=rep(s,'        row(off,"Caché automática","Hasta 256 MB de áreas visualizadas",null,null);','''        row(off,"Caché automática","Hasta 256 MB de áreas visualizadas",null,null);
        toggle(off,"Descargar México automáticamente","Mapa de ~686 MB; solo Wi-Fi sin medición, conserva el mapa local",prefs.getBoolean("mha_auto_map",false),i->{prefs.edit().putBoolean("mha_auto_map",i==1).apply();mhaMapAttempt=0;showSettings(C_MAP);});
        LinearLayout nav=section(body,"Navegación y viajes habituales");
        row(nav,"Buscar lugar y navegar","Ruta integrada, instrucciones y llegada estimada",null,()->{mhaHome(true);openNavSearch();});
        row(nav,"Trabajo",mhaDestText("work"),null,()->mhaEditDest("work","Trabajo"));
        row(nav,"Casa",mhaDestText("home"),null,()->mhaEditDest("home","Casa"));
        toggle(nav,"Evitar casetas","Preferir caminos libres",prefs.getBoolean("nav_avoid_tolls",false),i->prefs.edit().putBoolean("nav_avoid_tolls",i==1).apply());
        toggle(nav,"Revisar tráfico cada 3 min","Cambiar si se estiman más de 5 min de ahorro · requiere TomTom",prefs.getBoolean("mha_recheck",true),i->prefs.edit().putBoolean("mha_recheck",i==1).apply());
        toggle(nav,"Viajes automáticos","Solo al recibir GPS reciente y si no hay otra ruta activa",prefs.getBoolean("mha_commute",false),i->{prefs.edit().putBoolean("mha_commute",i==1).apply();showSettings(C_MAP);});
        toggle(nav,"Solo lunes a viernes","Desactívalo para incluir sábado y domingo",prefs.getBoolean("mha_commute_weekdays",true),i->{prefs.edit().putBoolean("mha_commute_weekdays",i==1).apply();showSettings(C_MAP);});
        row(nav,"Ida al trabajo",mhaWindowText("work"),null,()->mhaTime("work",true));
        row(nav,"Regreso a casa",mhaWindowText("home"),null,()->mhaTime("home",true));
        toggle(nav,"Voz de navegación","Indicaciones habladas",prefs.getBoolean("nav_voice",true),i->{prefs.edit().putBoolean("nav_voice",i==1).apply();showSettings(C_MAP);});
        toggle(nav,"Tráfico e incidentes en vivo","Necesita internet y clave TomTom; sin red usa ETA aproximada",prefs.getBoolean("map_traffic",false),i->{prefs.edit().putBoolean("map_traffic",i==1).putBoolean("nav_incidents",i==1).apply();LiveMapView.clearTrafficCache();if(liveMap!=null)liveMap.invalidate();showSettings(C_MAP);});
        row(nav,"Clave API TomTom","Opcional; se guarda solo en este dispositivo",prefs.getString("tomtom_key","").trim().isEmpty()?"Sin clave":"Configurada",edit("tomtom_key","Clave API TomTom",""));''')
s=s[:s.rfind('}')]+r'''
    private TextView mhaHomeSpeed;
    private boolean mhaMusicTried,mhaMusicPolling;
    private long mhaMusicDeadline,mhaMapAttempt,mhaCommuteAttempt;
    private boolean mhaCommutePending;
    private boolean mhaLaunched;
    private long mhaNextPlay;
    private String mhaStatus="En espera";
    private void mhaResetMusic(){
        h.removeCallbacks(mhaMusicProbe);
        mhaMusicTried=mhaMusicPolling=mhaLaunched=false;
        mhaMusicDeadline=mhaNextPlay=0;
        mhaStatus="En espera";
    }
    private void mhaMusicStartup(){
        if(mhaMusicTried||mhaMusicPolling||!prefs.getBoolean("mha_auto_music",true))return;
        mhaMusicPolling=true;
        if(mhaMusicDeadline==0)mhaMusicDeadline=SystemClock.elapsedRealtime()+30000;
        mhaStatus="Buscando sesión de Music Mha";
        h.postDelayed(mhaMusicProbe,700);
    }
    private void mhaFinishMusic(String msg){
        mhaMusicPolling=false;mhaMusicTried=true;mhaStatus=msg;
    }
    private final Runnable mhaMusicProbe=new Runnable(){public void run(){
        if(!resumed||isFinishing()||!prefs.getBoolean("mha_auto_music",true)){mhaMusicPolling=false;return;}
        long now=SystemClock.elapsedRealtime();
        if(mediaWatcher!=null&&!mediaWatcher.hasSession())mediaWatcher.start();
        int state=mediaWatcher==null?0:mediaWatcher.mhaState(now>=mhaNextPlay&&now<mhaMusicDeadline);
        if(state==2){mhaFinishMusic("Reproducción confirmada");return;}
        if(state==0&&now>=mhaNextPlay)mhaNextPlay=now+3500;
        if(now>=mhaMusicDeadline){
            mhaFinishMusic(!Modern.notificationAccess(Main.this)?"Activa acceso a notificaciones":!mhaIsHome()?"Selecciona CarOS como Inicio":"Sin reproducción confirmada. Verifica la última canción en Music Mha.");
            return;
        }
        h.postDelayed(this,1200);
        if(state==1||mhaLaunched||mhaMusicDeadline-now>24000||!hasWindowFocus()||settingsView!=null||drawer!=null||mhaPanel!=null||!mhaIsHome())return;
        mhaLaunched=true;
        for(String pkg:new String[]{"com.hacktex.ytmrs.port","com.hacktex.ytmrs.port.debug"}){
            try{
                Intent i=new Intent("com.hacktex.ytmrs.port.CAR_RESUME");
                i.setClassName(pkg,"com.hacktex.ytmrs.port.MhaActivity");
                i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK|Intent.FLAG_ACTIVITY_SINGLE_TOP|Intent.FLAG_ACTIVITY_NO_ANIMATION);
                startActivity(i);return;
            }catch(Exception ignored){}
        }
        h.removeCallbacks(this);mhaFinishMusic("Instala Music Mha compatible");
    }};
    private boolean mhaUnmeteredWifi(){
        try{
            android.net.ConnectivityManager cm=(android.net.ConnectivityManager)getSystemService(CONNECTIVITY_SERVICE);
            android.net.NetworkCapabilities nc=cm.getNetworkCapabilities(cm.getActiveNetwork());
            return nc!=null&&nc.hasTransport(android.net.NetworkCapabilities.TRANSPORT_WIFI)
                &&nc.hasCapability(android.net.NetworkCapabilities.NET_CAPABILITY_NOT_METERED)
                &&nc.hasCapability(android.net.NetworkCapabilities.NET_CAPABILITY_VALIDATED);
        }catch(Exception e){return false;}
    }
    private void mhaOfflineMapTick(Location l){
        if(!prefs.getBoolean("mha_auto_map",false)||MapDownload.running||prefs.getBoolean("map_dl_user_paused",false))return;
        if(!prefs.getString("map_file","").isEmpty()&&LiveMapView.fileMap!=null)return;
        if(l.getLatitude()<14||l.getLatitude()>33||l.getLongitude()<-119||l.getLongitude()>-86)return;
        long now=SystemClock.elapsedRealtime();
        if(mhaMapAttempt!=0&&now-mhaMapAttempt<300000)return;
        mhaMapAttempt=now;
        try{
            android.net.ConnectivityManager cm=(android.net.ConnectivityManager)getSystemService(CONNECTIVITY_SERVICE);
            android.net.NetworkCapabilities nc=cm.getNetworkCapabilities(cm.getActiveNetwork());
            if(nc==null||!nc.hasTransport(android.net.NetworkCapabilities.TRANSPORT_WIFI)
                ||!nc.hasCapability(android.net.NetworkCapabilities.NET_CAPABILITY_NOT_METERED)
                ||!nc.hasCapability(android.net.NetworkCapabilities.NET_CAPABILITY_VALIDATED))return;
            if(MapDownload.paused(this)){MapDownload.resume(this);return;}
            if(getFilesDir().getUsableSpace()<1500L*1024*1024)return;
            MapDownload.start(this,"north-america/mexico.map","México");
        }catch(Exception ex){android.util.Log.w("MhaCarOS","Auto map",ex);}
    }
    private String mhaMinute(int m){return String.format(Locale.US,"%02d:%02d",m/60,m%60);}
    private String mhaWindowText(String key){
        int a=prefs.getInt("mha_"+key+"_start",-1),b=prefs.getInt("mha_"+key+"_end",-1);
        return a<0||b<0?"Sin horario":mhaMinute(a)+" – "+mhaMinute(b);
    }
    private void mhaTime(final String key,final boolean start){
        String pref="mha_"+key+(start?"_start":"_end");int value=prefs.getInt(pref,-1);
        java.util.Calendar c=java.util.Calendar.getInstance();if(value<0)value=c.get(java.util.Calendar.HOUR_OF_DAY)*60+c.get(java.util.Calendar.MINUTE);
        new android.app.TimePickerDialog(this,(v,hour,minute)->{
            prefs.edit().putInt(pref,hour*60+minute).apply();
            if(start)mhaTime(key,false);else showSettings(C_MAP);
        },value/60,value%60,true).show();
    }
    private void mhaCommuteTick(Location l){
        if(!resumed||!prefs.getBoolean("mha_commute",false)||Nav.active!=null||mhaCommutePending||!pendingStops.isEmpty())return;
        if(l.hasAccuracy()&&l.getAccuracy()>65)return;
        long now=SystemClock.elapsedRealtime();
        if(mhaCommuteAttempt!=0&&now-mhaCommuteAttempt<60000)return;
        java.util.Calendar c=java.util.Calendar.getInstance();
        int minute=c.get(java.util.Calendar.HOUR_OF_DAY)*60+c.get(java.util.Calendar.MINUTE);
        for(String key:new String[]{"work","home"}){
            int a=prefs.getInt("mha_"+key+"_start",-1),b=prefs.getInt("mha_"+key+"_end",-1);
            if(a<0||b<0||a==b)continue;
            boolean within=a<b?minute>=a&&minute<b:minute>=a||minute<b;
            if(!within)continue;
            java.util.Calendar tripDay=(java.util.Calendar)c.clone();
            if(a>b&&minute<b)tripDay.add(java.util.Calendar.DATE,-1);
            int day=tripDay.get(java.util.Calendar.DAY_OF_WEEK);
            if(prefs.getBoolean("mha_commute_weekdays",true)&&(day==java.util.Calendar.SATURDAY||day==java.util.Calendar.SUNDAY))continue;
            String date=new SimpleDateFormat("yyyy-MM-dd",Locale.US).format(tripDay.getTime());
            if(date.equals(prefs.getString("mha_trip_done_"+key,"")))continue;
            Nav.Place dest=Nav.savedPlace(this,"nav_"+key);if(dest==null)continue;
            float[] d=new float[1];Location.distanceBetween(l.getLatitude(),l.getLongitude(),dest.lat,dest.lon,d);
            if(d[0]<350){prefs.edit().putString("mha_trip_done_"+key,date).apply();continue;}
            final String k=key;
            mhaCommutePending=true;mhaCommuteAttempt=now;
            java.util.List<Nav.Place> stops=new java.util.ArrayList<>();stops.add(dest);
            Nav.fetchRoutes(this,l.getLatitude(),l.getLongitude(),stops,false,(routes,error)->{
                mhaCommutePending=false;
                if(isFinishing()||!resumed||Nav.active!=null||!pendingStops.isEmpty()||!prefs.getBoolean("mha_commute",false))return;
                if(routes==null||routes.isEmpty())return;
                prefs.edit().putString("mha_trip_done_"+k,date).apply();
                mhaHome(true);activateChosenRoute(routes.get(0));
            });
            break;
        }
    }
'''+'\n}\n'
# Correct the map search visibility even when the map is expanded.
save('Main.java',s)
s=read('MediaWatcher.java')
s=s[:s.rfind('}')]+'''
    int mhaState(boolean send){
        try{
            MediaController m=current;
            if(m==null||!("com.hacktex.ytmrs.port".equals(m.getPackageName())||"com.hacktex.ytmrs.port.debug".equals(m.getPackageName())))return 0;
            PlaybackState st=m.getPlaybackState();
            if(st==null)return 0;
            int state=st.getState();
            if(state==PlaybackState.STATE_PLAYING)return 2;
            if(state==PlaybackState.STATE_BUFFERING||state==PlaybackState.STATE_CONNECTING)return 1;
            if(send&&(st.getActions()&PlaybackState.ACTION_PLAY)!=0)m.getTransportControls().play();
        }catch(Exception ignored){}
        return 0;
    }
}\n'''
save('MediaWatcher.java',s)
s=read('Net.java')
s=rep(s,'"routing.openstreetmap.de"','"routing.openstreetmap.de","api.tomtom.com"')
save('Net.java',s)
# Regional download must never downgrade HTTPS. Keep connection redirects disabled.
s=read('MapDownload.java')
s=method(s,'private static byte[] fetch(String rel) throws Exception','        return Net.get("https://" + BASE + rel, 15000);')
save('MapDownload.java',s)
p=root/'app/build.gradle';s=p.read_text();s=rep(s,"versionName '0.2.0'","versionName '0.3.0'");s=rep(s,"versionCode 2","versionCode 3");p.write_text(s)


# Keep the integrated map and compact dashboard.
s=read('Main.java')
s=s.replace('Mha CarOS 0.2.0','Mha CarOS 0.5.0').replace('Mapa y clima','Navegación')
s=rep(s,'            mhaOfflineMapTick(l);\n            mhaCommuteTick(l);','            mhaOfflineMapTick(l);\n            mhaLastGps=new Location(l);\n            mhaCommuteTick(l);')
s=rep(s,'        mhaMusicStartup();','        mhaMusicStartup();\n        mhaClockTick();')
s=rep(s,'            updatePlayIcon();\n            updateStatusIcons();','            updatePlayIcon();\n            updateStatusIcons();\n            mhaClockTick();\n            if(mhaLastGps!=null){mhaCommuteTick(mhaLastGps);mhaTrafficTick(mhaLastGps);}')
s=rep(s,'        mapY = rowY = 64;\n        mapH = cardH;','        mapY = rowY = 8;\n        cardH = dockTop - 16;\n        mapH = cardH;')
s=rep(s,'            buildTop();\n            buildCarCard();','''            int beforeTop=board.getChildCount();
            buildTop();
            for(int i=beforeTop;i<board.getChildCount();i++)board.getChildAt(i).setVisibility(View.GONE);
            buildCarCard();''')
s=rep(s,'        if(mhaHomeSpeed!=null)mhaHomeSpeed.setText(valid?Math.round(lastKmh)+" km/h":"— km/h");','        // No speed indicator on the home dashboard.')
s=rep(s,'        mhaHomeSpeed=tv("— km/h",16,TEXT,true);mhaHomeSpeed.setPadding((int)(12*s),0,0,0);row.addView(mhaHomeSpeed);mhaUpdateSpeed();','        // Header is hidden; the GPS gauge remains in the vehicle page.')
# Access the existing Fiesta screen by holding Inicio; retain the existing swipe.
s=rep(s,'v.setOnClickListener(x->acts[idx].run());','v.setOnClickListener(x->acts[idx].run());if(idx==0)v.setOnLongClickListener(x->{mhaVehicle();return true;});')
s=rep(s,'sourceTv=tv("Music Mha",17,Color.WHITE,true);sourceTv.setGravity(Gravity.CENTER);place(card,sourceTv,10,8,W-20,28);','''sourceTv=tv("Music Mha",16,Color.WHITE,true);sourceTv.setGravity(Gravity.START|Gravity.CENTER_VERTICAL);place(card,sourceTv,12,4,W*.58f,30);
        mhaClockView=tv("--:--",17,Color.WHITE,true);mhaClockView.setGravity(Gravity.END|Gravity.CENTER_VERTICAL);place(card,mhaClockView,W*.59f,4,W*.37f,30);mhaClockTick();''')
s=rep(s,'float A=Math.min(W*.58f,H*.32f);','float A=Math.min(W*.68f,H*.43f);')
s=rep(s,'float by=H-143,bs=58,ps=70,gap=14,L=(W-bs*2-ps-gap*2)/2;','float by=H-85,bs=58,ps=70,gap=14,L=(W-bs*2-ps-gap*2)/2;')
s=rep(s,'        place(card,mhaWeatherText,9,H-62,W-88,51);mhaWeatherText.setOnClickListener(v->showWeatherDetail());','        // No weather tile on the compact dashboard.')
s=rep(s,'        TextView car=tv("Auto ›",16,Color.WHITE,true);car.setGravity(Gravity.CENTER);car.setBackground(round(0xff192635,8));place(card,car,W-75,H-62,66,51);car.setOnClickListener(v->mhaVehicle());','        // Vehicle page stays available via swipe and long press on Inicio.')
s=method(s,'private void updateClock()','        mhaClockTick();')
s=method(s,'private void mhaCommuteTick(Location l)','''        if(!resumed||!hasWindowFocus()||settingsView!=null||drawer!=null||mhaPanel!=null||!prefs.getBoolean("mha_commute",false))return;
        if(Nav.active!=null||mhaCommutePending||!pendingStops.isEmpty())return;
        if(l==null||!validLoc(l)||!l.hasAccuracy()||l.getAccuracy()>65)return;
        long now=SystemClock.elapsedRealtime();
        if(l.getElapsedRealtimeNanos()<=0||now-l.getElapsedRealtimeNanos()/1000000L>15000)return;
        if(mhaCommuteAttempt!=0&&now-mhaCommuteAttempt<60000)return;
        long wall=mhaInternetTime();if(wall<=0)wall=l.getTime();if(wall<1700000000000L)return;
        java.util.Calendar c=java.util.Calendar.getInstance(java.util.TimeZone.getTimeZone("America/Mexico_City"));c.setTimeInMillis(wall);
        int minute=c.get(java.util.Calendar.HOUR_OF_DAY)*60+c.get(java.util.Calendar.MINUTE);
        String chosen=null,date=null;double[] target=null;
        for(String key:new String[]{"work","home"}){
            int a=prefs.getInt("mha_"+key+"_start",-1),b=prefs.getInt("mha_"+key+"_end",-1);
            if(a<0||b<0||a==b)continue;
            boolean within=a<b?minute>=a&&minute<b:minute>=a||minute<b;if(!within)continue;
            java.util.Calendar tripDay=(java.util.Calendar)c.clone();if(a>b&&minute<b)tripDay.add(java.util.Calendar.DATE,-1);
            int day=tripDay.get(java.util.Calendar.DAY_OF_WEEK);
            if(prefs.getBoolean("mha_commute_weekdays",true)&&(day==java.util.Calendar.SATURDAY||day==java.util.Calendar.SUNDAY))continue;
            java.text.SimpleDateFormat fmt=new java.text.SimpleDateFormat("yyyy-MM-dd",java.util.Locale.US);fmt.setTimeZone(c.getTimeZone());
            String d=fmt.format(tripDay.getTime());if(d.equals(prefs.getString("mha_trip_done_"+key,"")))continue;
            double[] p=mhaDest(key);if(p==null)continue;
            if(chosen!=null)return; // overlapping configured windows: never guess
            chosen=key;date=d;target=p;
        }
        if(chosen==null)return;
        float[] dist=new float[1];Location.distanceBetween(l.getLatitude(),l.getLongitude(),target[0],target[1],dist);
        if(dist[0]<250){prefs.edit().putString("mha_trip_done_"+chosen,date).apply();return;}
        mhaCommuteAttempt=now;
        final String keyDone=chosen,dayDone=date;
        Nav.Place dest=Nav.pointPlace(target[0],target[1]);
        dest.name="work".equals(chosen)?"Trabajo":"Casa";
        mhaCommutePending=true;
        Nav.fetchRoutes(this,l.getLatitude(),l.getLongitude(),java.util.Collections.singletonList(dest),true,(routes,error)->{
            mhaCommutePending=false;
            if(isFinishing()||isDestroyed()||!resumed||!hasWindowFocus()||settingsView!=null||Nav.active!=null||!pendingStops.isEmpty()||!prefs.getBoolean("mha_commute",false))return;
            if(routes==null||routes.isEmpty()){toast("Sin ruta disponible. Revisa la red y el mapa local.");return;}
            prefs.edit().putString("mha_trip_done_"+keyDone,dayDone).apply();
            activateChosenRoute(routes.get(0));
        });''')
s=s[:s.rfind('}')]+r'''
    private TextView mhaClockView;
    private Location mhaLastGps;
    private volatile long mhaClockEpoch,mhaClockElapsed;
    private long mhaClockTry;
    private volatile boolean mhaClockBusy;
    private long mhaInternetTime(){
        long epoch=mhaClockEpoch,at=mhaClockElapsed;
        return epoch>0&&at>0?epoch+Math.max(0,SystemClock.elapsedRealtime()-at):0;
    }
    private void mhaClockTick(){
        long t=mhaInternetTime();
        if(mhaClockView!=null){
            java.text.SimpleDateFormat f=new java.text.SimpleDateFormat("HH:mm",java.util.Locale.US);
            f.setTimeZone(java.util.TimeZone.getTimeZone("America/Mexico_City"));
            mhaClockView.setText(t>0?f.format(new java.util.Date(t)):"--:--");
        }
        long now=SystemClock.elapsedRealtime();
        if(mhaClockBusy||(mhaClockTry!=0&&now-mhaClockTry<(t>0?30*60*1000L:60*1000L)))return;
        mhaClockTry=now;mhaClockBusy=true;
        new Thread(()->{
            try{
                // NTP from Google; no reliance on Android wall clock.
                java.net.InetAddress host=java.net.InetAddress.getByName("time.google.com");
                byte[] q=new byte[48];q[0]=0x23;byte[] nonce=new byte[8];new java.security.SecureRandom().nextBytes(nonce);System.arraycopy(nonce,0,q,40,8);
                try(java.net.DatagramSocket socket=new java.net.DatagramSocket()){
                    socket.connect(host,123);socket.setSoTimeout(5000);
                    long start=SystemClock.elapsedRealtime();socket.send(new java.net.DatagramPacket(q,q.length));
                    byte[] b=new byte[48];java.net.DatagramPacket p=new java.net.DatagramPacket(b,b.length);socket.receive(p);long end=SystemClock.elapsedRealtime();
                    if(p.getLength()<48||(b[0]&7)!=4||((b[0]&255)>>6)==3||(b[1]&255)<1||(b[1]&255)>15||end-start>5000)return;
                    for(int i=0;i<8;i++)if(b[24+i]!=nonce[i])return;
                    long sec=0,frac=0;for(int i=40;i<44;i++)sec=(sec<<8)|(b[i]&255L);for(int i=44;i<48;i++)frac=(frac<<8)|(b[i]&255L);
                    if(sec<2208988800L)sec+=4294967296L;
                    long epoch=(sec-2208988800L)*1000L+((frac*1000L)>>32)+(end-start)/2;
                    if(epoch<1704067200000L||epoch>4102444800000L)return;
                    mhaClockElapsed=end;mhaClockEpoch=epoch;
                }
            }catch(Exception e){android.util.Log.w("MhaCarOS","Internet clock unavailable",e);}
            finally{mhaClockBusy=false;h.post(()->{if(!isFinishing()&&mhaClockView!=null){long v=mhaInternetTime();if(v>0){java.text.SimpleDateFormat f=new java.text.SimpleDateFormat("HH:mm",java.util.Locale.US);f.setTimeZone(java.util.TimeZone.getTimeZone("America/Mexico_City"));mhaClockView.setText(f.format(new java.util.Date(v)));}}});}
        },"mha-ntp").start();
    }
    private boolean mhaIsHome(){
        try{
            android.content.pm.ResolveInfo r=getPackageManager().resolveActivity(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME),PackageManager.MATCH_DEFAULT_ONLY);
            return r!=null&&r.activityInfo!=null&&getPackageName().equals(r.activityInfo.packageName);
        }catch(Exception e){return false;}
    }
    private void mhaSystem(String action,boolean self){
        try{
            Intent i=new Intent(action);
            if(self)i.setData(Uri.parse("package:"+getPackageName()));
            startActivity(i);
        }catch(Exception e){
            if(Intent.ACTION_UNINSTALL_PACKAGE.equals(action))mhaSystem(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,true);
            else openSystemSettings();
        }
    }
    private long mhaTrafficAt;
    private Nav.Route mhaObserved;
    private boolean mhaRefreshing;
    private void mhaTrafficTick(Location l){
        Nav.Route r=Nav.active;
        long now=SystemClock.elapsedRealtime();
        if(r!=mhaObserved){mhaObserved=r;mhaTrafficAt=now;return;}
        if(r==null||!resumed||!hasWindowFocus()||settingsView!=null||mhaRefreshing||Nav.rerouting||!r.waypoints.isEmpty()||!pendingStops.isEmpty()
          ||now-mhaTrafficAt<180000||Nav.remDistM<800||!prefs.getBoolean("mha_recheck",true)||!prefs.getBoolean("map_traffic",false)
          ||prefs.getString("tomtom_key","").trim().isEmpty()||!l.hasAccuracy()||l.getAccuracy()>65||l.getElapsedRealtimeNanos()<=0
          ||now-l.getElapsedRealtimeNanos()/1000000L>15000)return;
        mhaTrafficAt=now;mhaRefreshing=true;
        Nav.Place end=Nav.pointPlace(r.destLat,r.destLon);end.name=r.destName;
        Nav.fetchRoutes(this,l.getLatitude(),l.getLongitude(),java.util.Collections.singletonList(end),true,(routes,err)->{
            mhaRefreshing=false;
            if(isFinishing()||isDestroyed()||!resumed||!hasWindowFocus()||settingsView!=null||Nav.active!=r||Nav.rerouting||!pendingStops.isEmpty()
              ||!prefs.getBoolean("mha_recheck",true)||!prefs.getBoolean("map_traffic",false)||routes==null||routes.isEmpty()||SystemClock.elapsedRealtime()-now>30000)return;
            Nav.Route best=routes.get(0);
            if(!"tomtom".equals(best.source)||best.totalDurS<=0)return;
            double gain=Nav.remDurS-best.totalDurS;
            if(gain>300){
                Nav.activate(this,best);updateNavHud();if(liveMap!=null)liveMap.invalidate();
                String msg="Ruta actualizada por tráfico. Ahorro estimado de "+Math.round(gain/60)+" minutos.";
                toast(msg);if(prefs.getBoolean("nav_voice",true))Nav.speakRaw(this,msg);
            }
        });
    }
    private double[] mhaParseDest(String raw){
        try{
            String[] v=raw.trim().split("\\s*,\\s*");if(v.length!=2)return null;
            double a=Double.parseDouble(v[0]),b=Double.parseDouble(v[1]);
            if(Double.isNaN(a)||Double.isNaN(b)||Math.abs(a)>90||Math.abs(b)>180||(a==0&&b==0))return null;
            return new double[]{a,b};
        }catch(Exception e){return null;}
    }
    private double[] mhaDest(String key){
        double[] d=mhaParseDest(prefs.getString("mha_dest_"+key,""));
        if(d!=null)return d;
        Nav.Place old=Nav.savedPlace(this,"nav_"+key);
        return old==null?null:mhaParseDest(old.lat+","+old.lon);
    }
    private String mhaDestText(String key){
        double[] p=mhaDest(key);return p==null?"Sin configurar":String.format(java.util.Locale.US,"%.5f, %.5f",p[0],p[1]);
    }
    private void mhaEditDest(String key,String title){
        android.widget.EditText input=new android.widget.EditText(this);input.setSingleLine(true);input.setHint("Latitud, longitud");
        double[] d=mhaDest(key);if(d!=null)input.setText(d[0]+", "+d[1]);
        android.app.AlertDialog dialog=new android.app.AlertDialog.Builder(this).setTitle(title).setMessage("Guarda la ubicación actual cuando estés ahí o introduce las coordenadas exactas.").setView(input)
            .setNegativeButton("Cancelar",null).setNeutralButton("Usar GPS actual",null).setPositiveButton("Guardar",null).create();
        dialog.setOnShowListener(v->{
            dialog.getButton(android.app.AlertDialog.BUTTON_NEUTRAL).setOnClickListener(x->{
                Location l=mhaLastGps;
                if(l==null||!l.hasAccuracy()||l.getAccuracy()>65||l.getElapsedRealtimeNanos()<=0||SystemClock.elapsedRealtime()-l.getElapsedRealtimeNanos()/1000000L>15000){toast("Espera una posición GPS reciente.");return;}
                input.setText(l.getLatitude()+", "+l.getLongitude());
            });
            dialog.getButton(android.app.AlertDialog.BUTTON_POSITIVE).setOnClickListener(x->{
                double[] pos=mhaParseDest(input.getText().toString());if(pos==null){input.setError("Coordenadas no válidas");return;}
                prefs.edit().putString("mha_dest_"+key,pos[0]+", "+pos[1]).remove("mha_trip_done_"+key).apply();dialog.dismiss();showSettings(C_MAP);
            });
        });dialog.show();
    }
'''+'\n}\n'
save('Main.java',s)
p=root/'app/src/main/AndroidManifest.xml';s=p.read_text()
s=rep(s,'    <application android:allowBackup=', '''    <queries>
        <package android:name="com.hacktex.ytmrs.port"/>
        <package android:name="com.hacktex.ytmrs.port.debug"/>
    </queries>
    <application android:resizeableActivity="true" android:allowBackup=''')
p.write_text(s)
p=root/'app/build.gradle';s=p.read_text();s=rep(s,"versionName '0.3.0'","versionName '0.5.0'");s=rep(s,"versionCode 3","versionCode 6");p.write_text(s)
s=read('Main.java')
s=rep(s,'        resumed = false;', '        resumed = false; h.removeCallbacks(mhaMusicProbe);mhaMusicPolling=false;')
s=rep(s,'            if (screenOffAt > 0 &&', '''            if(screenOffAt>0&&SystemClock.elapsedRealtime()-screenOffAt>60000){
                mhaResetMusic();if(resumed)mhaMusicStartup();
            }
            if (screenOffAt > 0 &&''')
s=s.replace('Mha CarOS 0.4.0','Mha CarOS 0.5.0')
save('Main.java',s)
s=read('Nav.java')
s=rep(s,'boolean offlineMode = !hasNetwork(app) || LiveMapView.isOffline();','boolean offlineMode = !hasNetwork(app) || (LiveMapView.isOffline() && !(useTraffic && ttKey.length()>0));')
s=rep(s,'                    for (Route rt : routes) {','''                    java.util.Collections.sort(routes,(a,b)->Double.compare(a.totalDurS>0?a.totalDurS:Double.MAX_VALUE,b.totalDurS>0?b.totalDurS:Double.MAX_VALUE));
                    for (Route rt : routes) {''')
save('Nav.java',s)
p=root/'app/src/main/AndroidManifest.xml'
p.write_text(rep(p.read_text(),'<queries>','<uses-permission android:name="android.permission.REQUEST_DELETE_PACKAGES"/>\n    <queries>'))
print('Mha CarOS 0.5.0 integrated dashboard prepared')


