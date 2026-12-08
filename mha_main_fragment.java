
    // Mha CarOS compact native pages; no web view, sockets, or network calls.
    private FrameLayout mhaPanel;
    private TextView mhaSpeed, mhaDial;
    private ImageView mhaCar;
    private int mhaAngle=2;
    private boolean mhaMapExpanded;
    private FrameLayout mhaPlayerPanel;
    private View mhaPlayButton;
    private android.widget.ProgressBar mhaProgress;
    private TextView mhaWeatherText;
    private int mhaAccent=0xff168cff;
    private Bitmap mhaPaletteBitmap;
    private android.animation.ValueAnimator mhaPaletteAnim,mhaSpin;
    private final MhaGpsFilter mhaGps=new MhaGpsFilter();
    private float mhaStartX, mhaCarX;
    private static final int MHA_ZIP=7710, MHA_CONTACTS=7711, MHA_CALL=7712;
    private String mhaNumber="", mhaPendingCall="";
    private final int MHA_BG=0xff08111e, MHA_CARD=0xff172738, MHA_BLUE=0xff168cff;
    private int mhaDp(float n){return Math.round(n*getResources().getDisplayMetrics().density);}
    private TextView mhaText(String value, float sp){
        TextView t=new TextView(this);t.setText(value);t.setTextColor(Color.WHITE);t.setTextSize(sp);t.setGravity(Gravity.CENTER);return t;
    }
    private LinearLayout mhaRow(boolean vertical){
        LinearLayout r=new LinearLayout(this);r.setOrientation(vertical?LinearLayout.VERTICAL:LinearLayout.HORIZONTAL);return r;
    }
    private void mhaWeight(LinearLayout parent,View child,float weight){
        boolean vert=parent.getOrientation()==LinearLayout.VERTICAL;
        parent.addView(child,new LinearLayout.LayoutParams(vert?-1:0,vert?0:-1,weight));
    }
    private TextView mhaButton(String title,Runnable click){
        TextView b=mhaText(title,16);b.setBackgroundColor(MHA_CARD);b.setPadding(mhaDp(3),mhaDp(3),mhaDp(3),mhaDp(3));
        b.setOnClickListener(v->click.run());return b;
    }

    private int mhaDockHeight(){return Math.max(mhaDp(48),Math.min(mhaDp(72),Math.round(root.getHeight()*.145f)));}
    private void mhaHome(boolean map){
        mhaClose();closeDrawer();if(settingsView!=null)closeSettings();
        if(mhaMapExpanded!=map){mhaMapExpanded=map;rebuild();}
    }
    private LinearLayout mhaBar(){
        LinearLayout bar=mhaRow(false);bar.setBackgroundColor(0xff101722);bar.setTag("mha_dock");
        String[] names={"Inicio","Música","Mapa","Teléfono","Apps","Ajustes"};
        String[] icons={"home","music_note","map","phone","apps","settings"};
        Runnable[] acts={()->mhaHome(false),()->{mhaHome(false);openMusicApp();},()->mhaHome(true),()->mhaPhone(false),
            ()->{mhaHome(false);openDrawer();},()->{mhaClose();closeDrawer();showSettings(C_HOME);}};
        for(int i=0;i<names.length;i++){
            final int idx=i;LinearLayout v=mhaRow(true);v.setGravity(Gravity.CENTER);
            ImageView im=new ImageView(this);im.setImageBitmap(asset("ic/"+icons[i]+".png"));im.setScaleType(ImageView.ScaleType.FIT_CENTER);
            int side=Math.max(mhaDp(22),Math.min(mhaDp(30),mhaDockHeight()/2));
            v.addView(im,new LinearLayout.LayoutParams(side,side));
            TextView t=mhaText(names[i],12);t.setSingleLine(true);v.addView(t,new LinearLayout.LayoutParams(-1,-2));
            View mark=new View(this);v.addView(mark,new LinearLayout.LayoutParams(-1,mhaDp(3)));
            v.setOnClickListener(x->acts[idx].run());v.setContentDescription(names[i]);mhaWeight(bar,v,1);
        }mhaTintDock(bar);return bar;
    }
    private void mhaTintDock(LinearLayout bar){
        int selected=settingsView!=null?5:drawer!=null?4:mhaPanel!=null&&mhaCar==null?3:mhaMapExpanded?2:0;
        for(int i=0;i<bar.getChildCount();i++){
            LinearLayout v=(LinearLayout)bar.getChildAt(i);int c=i==selected?mhaAccent:0xffe0e7ef;
            ((ImageView)v.getChildAt(0)).setColorFilter(c);((TextView)v.getChildAt(1)).setTextColor(c);
            v.getChildAt(2).setBackgroundColor(i==selected?c:Color.TRANSPARENT);
        }
    }
    private void mhaTintAll(View v){
        if(v==null)return;
        if("mha_dock".equals(v.getTag())&&v instanceof LinearLayout){mhaTintDock((LinearLayout)v);return;}
        if(v instanceof ViewGroup){ViewGroup g=(ViewGroup)v;for(int i=0;i<g.getChildCount();i++)mhaTintAll(g.getChildAt(i));}
    }
    private void mhaDock(){board.addView(mhaBar(),new FrameLayout.LayoutParams(-1,Math.max(mhaDp(48),Math.round((boardH-dockTop)*s)),Gravity.BOTTOM));}
    private void mhaOverlayDock(FrameLayout frame){frame.addView(mhaBar(),new FrameLayout.LayoutParams(-1,mhaDockHeight(),Gravity.BOTTOM));}
    private void mhaRotate(){
        if(mhaCar==null)return;if(lastOk&&lastKmh>=3){toast("Gira el coche cuando estés detenido");return;}
        if(mhaSpin!=null)mhaSpin.cancel();final int start=mhaAngle;
        mhaSpin=android.animation.ValueAnimator.ofInt(0,16);mhaSpin.setDuration(1400);
        mhaSpin.setInterpolator(new android.view.animation.LinearInterpolator());
        mhaSpin.addUpdateListener(x->{int n=(start+(Integer)x.getAnimatedValue())%16;if(n!=mhaAngle){mhaAngle=n;mhaShowAngle();}});
        mhaSpin.start();
    }
    private void mhaClose(){
        if(mhaPanel!=null){root.removeView(mhaPanel);mhaPanel=null;}
        if(mhaSpin!=null){mhaSpin.cancel();mhaSpin=null;}
        mhaSpeed=null;mhaCar=null;mhaDial=null;
        if(board!=null&&settingsView==null)board.setVisibility(View.VISIBLE);
    }
    private LinearLayout mhaPage(String title){
        mhaClose();closeDrawer();if(settingsView!=null)closeSettings();
        mhaPanel=new FrameLayout(this);mhaPanel.setBackgroundColor(MHA_BG);
        mhaPanel.setClickable(true);root.addView(mhaPanel,new FrameLayout.LayoutParams(-1,-1));if(board!=null)board.setVisibility(View.INVISIBLE);
        LinearLayout outer=mhaRow(true);mhaPanel.addView(outer,new FrameLayout.LayoutParams(-1,-1));
        LinearLayout top=mhaRow(false);outer.addView(top,new LinearLayout.LayoutParams(-1,mhaDp(42)));
        top.addView(mhaButton("‹",()->mhaClose()),new LinearLayout.LayoutParams(mhaDp(50),-1));
        TextView heading=mhaText(title,18);mhaWeight(top,heading,1);
        TextView clock=mhaText(new SimpleDateFormat("HH:mm",Locale.US).format(new Date()),16);
        top.addView(clock,new LinearLayout.LayoutParams(mhaDp(64),-1));
        LinearLayout body=mhaRow(false);mhaWeight(outer,body,1);
        outer.addView(mhaBar(),new LinearLayout.LayoutParams(-1,mhaDockHeight()));
        return body;
    }
    private void mhaUpdateSpeed(){
        if(mhaSpeed!=null){
            boolean fresh=lastOk&&lastFix>0&&SystemClock.elapsedRealtime()-lastFix<6000;
            mhaSpeed.setText(fresh?Math.round(lastKmh)+" km/h":"— km/h");if(fresh&&lastKmh>=3&&mhaSpin!=null)mhaSpin.cancel();
        }
    }
    private File mhaFrames(){return new File(getFilesDir(),"fiesta360");}
    private void mhaShowAngle(){
        if(mhaCar==null)return;
        File file=new File(mhaFrames(),String.format(Locale.US,"fiesta_%02d.webp",mhaAngle));
        Bitmap bmp=null;
        if(file.isFile())bmp=BitmapFactory.decodeFile(file.getAbsolutePath());
        if(bmp==null)try(InputStream in=getAssets().open(String.format(Locale.US,"mha/fiesta_%02d.webp",mhaAngle))){bmp=BitmapFactory.decodeStream(in);}catch(Exception ignored){}
        mhaCar.setImageBitmap(bmp);
    }
    private void mhaVehicle(){
        LinearLayout body=mhaPage("Ford Fiesta 2019 · Sedán");
        LinearLayout metrics=mhaRow(true);metrics.setPadding(mhaDp(8),0,mhaDp(8),0);mhaWeight(body,metrics,0.9f);
        mhaSpeed=mhaText("— km/h",32);mhaWeight(metrics,mhaSpeed,1);
        mhaWeight(metrics,mhaText("Velocidad GPS",13),0.5f);
        mhaWeight(metrics,mhaText("Llantas · referencia",14),0.6f);
        mhaWeight(metrics,mhaText("35 PSI",22),1.2f);
        mhaWeight(metrics,mhaText("Referencia · 4 llantas\nSin lectura TPMS",12),0.9f);
        LinearLayout stage=mhaRow(true);mhaWeight(body,stage,1.6f);
        mhaCar=new ImageView(this);mhaCar.setScaleType(ImageView.ScaleType.FIT_CENTER);mhaWeight(stage,mhaCar,1);
        mhaShowAngle();
        mhaCar.setOnTouchListener((v,e)->{
            if(e.getActionMasked()==MotionEvent.ACTION_DOWN){if(mhaSpin!=null)mhaSpin.cancel();mhaCarX=e.getX();return true;}
            if(e.getActionMasked()==MotionEvent.ACTION_MOVE&&(!lastOk||lastKmh<3)){
                float step=Math.max(10,v.getWidth()/16f);int n=(int)((e.getX()-mhaCarX)/step);
                if(n!=0){mhaAngle=((mhaAngle+n)%16+16)%16;mhaCarX+=n*step;mhaShowAngle();}return true;
            }return true;
        });
        stage.addView(mhaButton("Girar 360° · desliza",()->mhaRotate()),new LinearLayout.LayoutParams(-1,mhaDp(43)));
        mhaUpdateSpeed();
    }
    private void mhaImport(final Uri uri){
        new Thread(()->{
            File temp=new File(getFilesDir(),"fiesta360.tmp");temp.mkdirs();
            boolean[] got=new boolean[16];long total=0;
            try(InputStream raw=getContentResolver().openInputStream(uri);java.util.zip.ZipInputStream zip=new java.util.zip.ZipInputStream(raw)){
                java.util.zip.ZipEntry e;byte[] buf=new byte[8192];
                while((e=zip.getNextEntry())!=null){
                    String name=new File(e.getName()).getName();
                    if(!name.matches("fiesta_(0[0-9]|1[0-5])\\.webp"))continue;
                    int index=Integer.parseInt(name.substring(7,9));
                    if(got[index])throw new java.io.IOException("duplicado");
                    File f=new File(temp,name);int n;long count=0;
                    try(FileOutputStream out=new FileOutputStream(f)){
                        while((n=zip.read(buf))!=-1){count+=n;total+=n;if(count>500000||total>8000000)throw new java.io.IOException("archivo grande");out.write(buf,0,n);}
                    }
                    BitmapFactory.Options o=new BitmapFactory.Options();o.inJustDecodeBounds=true;BitmapFactory.decodeFile(f.getAbsolutePath(),o);
                    if(o.outWidth<1||o.outHeight<1||o.outWidth>1024||o.outHeight>1024)throw new java.io.IOException("imagen inválida");
                    got[index]=true;
                }
                for(boolean b:got)if(!b)throw new java.io.IOException("faltan vistas");
                File dest=mhaFrames();dest.mkdirs();
                for(int i=0;i<16;i++){String n=String.format(Locale.US,"fiesta_%02d.webp",i);File d=new File(dest,n);if(d.exists())d.delete();if(!new File(temp,n).renameTo(d))throw new java.io.IOException("no se pudo guardar");}
                runOnUiThread(()->{toast("Animación importada");mhaVehicle();});
            }catch(Exception ex){runOnUiThread(()->toast("ZIP inválido: se necesitan las 16 vistas WebP"));}
            finally{File[] fs=temp.listFiles();if(fs!=null)for(File f:fs)f.delete();temp.delete();}
        }).start();
    }
    private void mhaPhone(boolean contacts){
        LinearLayout body=mhaPage("Teléfono");
        LinearLayout col=mhaRow(true);mhaWeight(body,col,1);
        LinearLayout tabs=mhaRow(false);col.addView(tabs,new LinearLayout.LayoutParams(-1,mhaDp(42)));
        mhaWeight(tabs,mhaButton("Teclado",()->mhaPhone(false)),1);
        mhaWeight(tabs,mhaButton("Contactos",()->mhaPhone(true)),1);
        if(contacts){
            if(android.os.Build.VERSION.SDK_INT>=23&&checkSelfPermission(android.Manifest.permission.READ_CONTACTS)!=PackageManager.PERMISSION_GRANTED){
                mhaWeight(col,mhaButton("Permitir contactos locales",()->requestPermissions(new String[]{android.Manifest.permission.READ_CONTACTS},MHA_CONTACTS)),1);return;
            }
            android.widget.ScrollView sc=new android.widget.ScrollView(this);mhaWeight(col,sc,1);LinearLayout list=mhaRow(true);sc.addView(list);
            android.provider.ContactsContract.CommonDataKinds.Phone p=null;
            String[] projection={android.provider.ContactsContract.CommonDataKinds.Phone.DISPLAY_NAME,android.provider.ContactsContract.CommonDataKinds.Phone.NUMBER};
            try(android.database.Cursor c=getContentResolver().query(android.provider.ContactsContract.CommonDataKinds.Phone.CONTENT_URI,projection,null,null,projection[0]+" ASC")){
                int count=0;while(c!=null&&c.moveToNext()&&count++<1000){
                    final String num=c.getString(1);String name=c.getString(0);
                    list.addView(mhaButton(name+"   "+num,()->{mhaNumber=num.replaceAll("[^+0-9]","");mhaPhone(false);}),new LinearLayout.LayoutParams(-1,mhaDp(48)));
                }if(count==0)list.addView(mhaText("Sin contactos en este dispositivo",16));
            }catch(Exception e){list.addView(mhaText("No se puede leer la agenda local",16));}
            return;
        }
        mhaDial=mhaText(mhaNumber.length()==0?"Introduce un número":mhaNumber,24);mhaWeight(col,mhaDial,0.8f);
        String[] keys={"1","2","3","4","5","6","7","8","9","+","0","⌫"};
        for(int y=0;y<4;y++){LinearLayout row=mhaRow(false);mhaWeight(col,row,1);
            for(int x=0;x<3;x++){String k=keys[y*3+x];mhaWeight(row,mhaButton(k,()->{
                if(k.equals("⌫")){if(mhaNumber.length()>0)mhaNumber=mhaNumber.substring(0,mhaNumber.length()-1);}
                else if(mhaNumber.length()<25&&(!k.equals("+")||mhaNumber.isEmpty()))mhaNumber+=k;
                if(mhaDial!=null)mhaDial.setText(mhaNumber);
            }),1);}
        }
        TextView call=mhaButton("Llamar",()->mhaCall(mhaNumber));call.setBackgroundColor(0xff16764a);mhaWeight(col,call,1);
    }
    private void mhaCall(String number){
        if(!number.matches("\\+?[0-9]{2,25}")){toast("Introduce un número válido");return;}
        boolean emergency=android.telephony.PhoneNumberUtils.isEmergencyNumber(number);
        if(!emergency&&android.os.Build.VERSION.SDK_INT>=23&&checkSelfPermission(android.Manifest.permission.CALL_PHONE)!=PackageManager.PERMISSION_GRANTED){
            mhaPendingCall=number;requestPermissions(new String[]{android.Manifest.permission.CALL_PHONE},MHA_CALL);return;
        }
        Uri uri=Uri.fromParts("tel",number,null);
        try{startActivity(new Intent(emergency?Intent.ACTION_DIAL:Intent.ACTION_CALL,uri));}
        catch(Exception ex){try{startActivity(new Intent(Intent.ACTION_DIAL,uri));}catch(Exception ignored){toast("Este CarBox no expone telefonía Android");}}
    }

    private int mhaMix(int a,int b,float f){return Color.rgb(Math.round(Color.red(a)*(1-f)+Color.red(b)*f),Math.round(Color.green(a)*(1-f)+Color.green(b)*f),Math.round(Color.blue(a)*(1-f)+Color.blue(b)*f));}
    private int mhaPalette(Bitmap bm){
        if(bm==null||bm.isRecycled())return 0xff168cff;
        float[] hsv=new float[3];int[] n=new int[12];float[] sat=new float[12];
        try{
            for(int y=0;y<24;y++)for(int x=0;x<24;x++){
                int c=bm.getPixel(Math.min(bm.getWidth()-1,x*bm.getWidth()/24),Math.min(bm.getHeight()-1,y*bm.getHeight()/24));
                Color.colorToHSV(c,hsv);if(Color.alpha(c)<128||hsv[1]<.18f||hsv[2]<.18f)continue;
                int k=Math.min(11,(int)(hsv[0]/30));n[k]++;sat[k]+=hsv[1];
            }
            int k=0;for(int i=1;i<12;i++)if(n[i]+sat[i]>n[k]+sat[k])k=i;
            if(n[k]<3)return 0xff168cff;
            return Color.HSVToColor(new float[]{k*30+15,Math.max(.42f,Math.min(.76f,sat[k]/n[k])),.98f});
        }catch(Exception e){return 0xff168cff;}
    }
    private void mhaApplyPalette(){
        if(mhaPlayerPanel!=null){
            GradientDrawable bg=new GradientDrawable(GradientDrawable.Orientation.TL_BR,new int[]{mhaMix(0xff121c2a,mhaAccent,.32f),mhaMix(0xff101725,mhaAccent,.12f),0xff0c1420});
            bg.setCornerRadius(14*s);mhaPlayerPanel.setBackground(bg);
        }
        if(mhaPlayButton!=null)mhaPlayButton.setBackground(round(mhaMix(0xff151f30,mhaAccent,.5f),36));
        if(playerArt!=null)playerArt.setMhaAccent(mhaAccent);
        if(mhaProgress!=null)mhaProgress.setProgressTintList(android.content.res.ColorStateList.valueOf(mhaAccent));
        if(root!=null)mhaTintAll(root);
    }
    private void mhaUpdatePalette(){
        Bitmap b=curArt;if(b==mhaPaletteBitmap){mhaApplyPalette();return;}mhaPaletteBitmap=b;
        int to=prefs.getBoolean("mha_dynamic",true)?mhaPalette(b):0xff168cff;
        if(mhaPaletteAnim!=null)mhaPaletteAnim.cancel();if(to==mhaAccent){mhaApplyPalette();return;}
        mhaPaletteAnim=android.animation.ValueAnimator.ofObject(new android.animation.ArgbEvaluator(),mhaAccent,to);mhaPaletteAnim.setDuration(400);
        mhaPaletteAnim.addUpdateListener(x->{mhaAccent=(Integer)x.getAnimatedValue();mhaApplyPalette();});mhaPaletteAnim.start();
    }
    private void mhaShowWeather(){
        if(mhaWeatherText==null)return;Weather.Now n=weatherNow;
        mhaWeatherText.setText(!prefs.getBoolean("weather_on",true)?"Clima apagado":n==null?"Clima · sin datos":Math.round(n.temp)+"°"+n.unit+"  "+I18n.t(Weather.describe(n.code))+(n.cachedAt>0?" · guardado":""));
    }
    private void mhaAudio(){
        final FrameLayout card=card(audX,rowY,audW,cardH,CARD);mhaPlayerPanel=card;float W=audW,H=cardH;
        sourceTv=tv("Music Mha",17,Color.WHITE,true);sourceTv.setGravity(Gravity.CENTER);place(card,sourceTv,10,8,W-20,28);
        playerArt=new PlayerArt(this,s,asset("ic/music_note.png"));playerArt.setSquare(0xff293b4c,0xff172738);
        float A=Math.min(W*.58f,H*.32f);place(card,playerArt,(W-A)/2,36,A,A);
        float Y=36+A+4;
        trackTv=tv("Music Mha",22,Color.WHITE,true);trackTv.setGravity(Gravity.CENTER);
        artistTv=tv("Reproduce una canción",16,0xffd7dee8,false);artistTv.setGravity(Gravity.CENTER);
        place(card,trackTv,12,Y,W-24,30);place(card,artistTv,12,Y+30,W-24,23);
        mhaProgress=new android.widget.ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);mhaProgress.setMax(1000);place(card,mhaProgress,22,Y+54,W-44,8);
        timePosTv=tv("",13,0xffd7dee8,false);timePosTv.setGravity(Gravity.CENTER);place(card,timePosTv,10,Y+62,W-20,19);
        float by=H-143,bs=58,ps=70,gap=14,L=(W-bs*2-ps-gap*2)/2;
        View prev=circleIcon("skip_previous",bs,32,BTN),play=circleIcon("play_arrow",ps,36,RED),next=circleIcon("skip_next",bs,32,BTN);
        place(card,prev,L,by+6,bs,bs);place(card,play,L+bs+gap,by,ps,ps);place(card,next,L+bs+gap+ps+gap,by+6,bs,bs);
        playIc=(ImageView)((FrameLayout)play).getChildAt(0);mhaPlayButton=play;
        prev.setOnClickListener(mediaClick(KeyEvent.KEYCODE_MEDIA_PREVIOUS));play.setOnClickListener(mediaClick(KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE));next.setOnClickListener(mediaClick(KeyEvent.KEYCODE_MEDIA_NEXT));
        playerArt.setOnClickListener(v->openMusicApp());trackTv.setOnClickListener(v->openMusicApp());
        mhaWeatherText=tv("",17,Color.WHITE,true);mhaWeatherText.setGravity(Gravity.CENTER);mhaWeatherText.setBackground(round(0xff192635,8));
        place(card,mhaWeatherText,9,H-62,W-88,51);mhaWeatherText.setOnClickListener(v->showWeatherDetail());
        TextView car=tv("Auto ›",16,Color.WHITE,true);car.setGravity(Gravity.CENTER);car.setBackground(round(0xff192635,8));place(card,car,W-75,H-62,66,51);car.setOnClickListener(v->mhaVehicle());
        if(!showPlayer)board.removeView(card);mhaShowWeather();renderTrack();mhaApplyPalette();
    }
    private void mhaSettingsPage(int cat){
        if(cat==0){mhaHome(false);return;}
        mhaClose();closeDrawer();Obd.removeListener(obdSettingsL);obdLive.clear();if(cat!=C_VEHICLE)settingsSub=null;
        int keep=settingsCat==cat&&settingsScroll!=null?settingsScroll.getScrollY():0;settingsCat=cat;
        if(settingsView!=null)root.removeView(settingsView);
        settingsView=new FrameLayout(this);settingsView.setBackgroundColor(MHA_BG);settingsView.setClickable(true);root.addView(settingsView,new FrameLayout.LayoutParams(-1,-1));
        if(board!=null)board.setVisibility(View.INVISIBLE);
        LinearLayout col=mhaRow(true);FrameLayout.LayoutParams cp=new FrameLayout.LayoutParams(-1,-1);cp.bottomMargin=mhaDockHeight();settingsView.addView(col,cp);
        LinearLayout top=mhaRow(false);col.addView(top,new LinearLayout.LayoutParams(-1,mhaDp(44)));
        top.addView(mhaButton("‹",()->{if(settingsCat==C_HOME)mhaHome(false);else showSettings(C_HOME);}),new LinearLayout.LayoutParams(mhaDp(54),-1));
        mhaWeight(top,mhaText(cat==C_HOME?"Mha CarOS · Ajustes":CAT_NAMES[cat],20),1);
        android.widget.ScrollView sc=new android.widget.ScrollView(this);mhaWeight(col,sc,1);LinearLayout body=mhaRow(true);
        body.setPadding(mhaDp(12),mhaDp(5),mhaDp(12),mhaDp(8));sc.addView(body,new FrameLayout.LayoutParams(-1,-2));settingsScroll=sc;settingsScrollCat=cat;
        switch(cat){
            case C_HOME:
                String[] n={"Mapa y clima","Música","Vehículo","Apariencia","Conectividad","Sistema","Mantenimiento","Acerca de"};
                int[] ids={C_MAP,C_MUSIC,C_VEHICLE,C_LOOK,C_CONN,C_SYS,C_MAINT,C_ABOUT};
                for(int y=0;y<4;y++){LinearLayout rr=mhaRow(false);body.addView(rr,new LinearLayout.LayoutParams(-1,mhaDp(60)));
                    for(int x=0;x<2;x++){final int id=ids[y*2+x];TextView btn=mhaButton(n[y*2+x],()->showSettings(id));
                        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(0,-1,1);lp.setMargins(mhaDp(4),mhaDp(4),mhaDp(4),mhaDp(4));rr.addView(btn,lp);}}
                break;
            case C_MAP:catMapWeather(body);break;case C_MUSIC:catMusic(body);break;case C_VEHICLE:catVehicle(body);break;
            case C_LOOK:catLook(body);break;case C_CONN:catConnection(body);break;case C_SYS:catSystem(body);break;
            case C_MAINT:catMaint(body);break;case C_ABOUT:catAbout(body);break;default:catLook(body);
        }
        if(keep>0)sc.post(()->sc.scrollTo(0,keep));mhaOverlayDock(settingsView);mhaTintAll(root);
    }
