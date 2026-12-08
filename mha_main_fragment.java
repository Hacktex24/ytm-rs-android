
    // Mha CarOS compact native pages; no web view, sockets, or network calls.
    private FrameLayout mhaPanel;
    private TextView mhaSpeed, mhaDial;
    private ImageView mhaCar;
    private int mhaAngle=2;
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
    private LinearLayout mhaBar(){
        LinearLayout bar=mhaRow(false);bar.setBackgroundColor(0xff101b2a);
        String[] names={"Inicio","Música","Mapa","Teléfono","Apps","Ajustes"};
        Runnable[] acts={()->{mhaClose();closeDrawer();if(settingsView!=null)closeSettings();},
            ()->{mhaClose();openMusicApp();},()->{mhaClose();openNavApp();},
            ()->mhaPhone(false),()->{mhaClose();openDrawer();},()->{mhaClose();showSettings(C_HOME);}};
        for(int i=0;i<names.length;i++){
            TextView b=mhaButton(names[i],acts[i]);b.setTextSize(14);
            b.setBackgroundColor(0xff101b2a);mhaWeight(bar,b,1);
        }
        return bar;
    }
    private void mhaDock(){
        LinearLayout bar=mhaBar();
        FrameLayout.LayoutParams p=new FrameLayout.LayoutParams(-1,Math.max(mhaDp(48),Math.round((boardH-dockTop)*s)),Gravity.BOTTOM);
        board.addView(bar,p);
    }
    private void mhaClose(){
        if(mhaPanel!=null){root.removeView(mhaPanel);mhaPanel=null;}
        mhaSpeed=null;mhaCar=null;mhaDial=null;
    }
    private LinearLayout mhaPage(String title){
        mhaClose();closeDrawer();if(settingsView!=null)closeSettings();
        mhaPanel=new FrameLayout(this);mhaPanel.setBackgroundColor(MHA_BG);
        mhaPanel.setClickable(true);root.addView(mhaPanel,new FrameLayout.LayoutParams(-1,-1));
        LinearLayout outer=mhaRow(true);mhaPanel.addView(outer,new FrameLayout.LayoutParams(-1,-1));
        LinearLayout top=mhaRow(false);outer.addView(top,new LinearLayout.LayoutParams(-1,mhaDp(42)));
        top.addView(mhaButton("‹",()->mhaClose()),new LinearLayout.LayoutParams(mhaDp(50),-1));
        TextView heading=mhaText(title,18);mhaWeight(top,heading,1);
        TextView clock=mhaText(new SimpleDateFormat("HH:mm",Locale.US).format(new Date()),16);
        top.addView(clock,new LinearLayout.LayoutParams(mhaDp(64),-1));
        LinearLayout body=mhaRow(false);mhaWeight(outer,body,1);
        outer.addView(mhaBar(),new LinearLayout.LayoutParams(-1,mhaDp(52)));
        return body;
    }
    private void mhaUpdateSpeed(){
        if(mhaSpeed!=null){
            boolean fresh=lastOk&&lastFix>0&&SystemClock.elapsedRealtime()-lastFix<6000;
            mhaSpeed.setText(fresh?Math.round(lastKmh)+" km/h":"— km/h");
        }
    }
    private File mhaFrames(){return new File(getFilesDir(),"fiesta360");}
    private void mhaShowAngle(){
        if(mhaCar==null)return;
        File file=new File(mhaFrames(),String.format(Locale.US,"fiesta_%02d.webp",mhaAngle));
        Bitmap bmp=null;
        if(file.isFile())bmp=BitmapFactory.decodeFile(file.getAbsolutePath());
        if(bmp==null)try(InputStream in=getAssets().open("mha/fiesta_preview.webp")){bmp=BitmapFactory.decodeStream(in);}catch(Exception ignored){}
        mhaCar.setImageBitmap(bmp);
    }
    private void mhaVehicle(){
        LinearLayout body=mhaPage("Ford Fiesta 2019 · Sedán");
        LinearLayout metrics=mhaRow(true);metrics.setPadding(mhaDp(8),0,mhaDp(8),0);mhaWeight(body,metrics,0.9f);
        mhaSpeed=mhaText("— km/h",32);mhaWeight(metrics,mhaSpeed,1);
        mhaWeight(metrics,mhaText("Velocidad GPS",13),0.5f);
        mhaWeight(metrics,mhaText("Llantas · referencia",14),0.6f);
        mhaWeight(metrics,mhaText("35 PSI     35 PSI\n35 PSI     35 PSI",22),1.2f);
        mhaWeight(metrics,mhaText("Sin sensores TPMS\nNo es una medición",12),0.9f);
        LinearLayout stage=mhaRow(true);mhaWeight(body,stage,1.6f);
        mhaCar=new ImageView(this);mhaCar.setScaleType(ImageView.ScaleType.FIT_CENTER);mhaWeight(stage,mhaCar,1);
        mhaShowAngle();
        mhaCar.setOnTouchListener((v,e)->{
            if(e.getActionMasked()==MotionEvent.ACTION_DOWN){mhaCarX=e.getX();return true;}
            if(e.getActionMasked()==MotionEvent.ACTION_MOVE&&mhaFrames().isDirectory()){
                float step=Math.max(10,v.getWidth()/16f);int n=(int)((e.getX()-mhaCarX)/step);
                if(n!=0){mhaAngle=((mhaAngle+n)%16+16)%16;mhaCarX+=n*step;mhaShowAngle();}return true;
            }return true;
        });
        stage.addView(mhaButton(mhaFrames().isDirectory()?"Desliza para girar 360°":"Importar animación 360°",()->{
            Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);i.setType("application/zip");i.addCategory(Intent.CATEGORY_OPENABLE);
            try{startActivityForResult(i,MHA_ZIP);}catch(Exception ex){toast("No hay selector de archivos");}
        }),new LinearLayout.LayoutParams(-1,mhaDp(43)));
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
