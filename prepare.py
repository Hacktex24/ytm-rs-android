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
s=rep(s,"versionName '2.47.1'","versionName '0.1.0'")
s=rep(s,"versionCode 85","versionCode 1")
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
s=method(s,'private void catAbout(LinearLayout body)','''        LinearLayout c=section(body,"Mha CarOS 0.1.0");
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
