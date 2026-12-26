package com.mha.converter;
import android.Manifest;
import android.app.*;
import android.content.*;
import android.content.pm.PackageManager;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.*;
import android.provider.DocumentsContract;
import android.view.*;
import android.widget.*;
import org.json.*;
import java.io.*;
import java.util.*;
import java.util.concurrent.*;

public class MainActivity extends Activity {
    static final int PICK=20,INPUT_FOLDER=21,OUTPUT=22;
    static final int BG=0xff101418,CARD=0xff192228,ACCENT=0xffc7f464,TEXT=0xffecf2f1,MUTED=0xff9baeb5,LINE=0xff2e3c43;
    LinearLayout body,formatGrid,qualityGrid,sourceList;TextView inputSummary,outputSummary,status,formatSubtitle,qualityLabel;
    Button convert,clear,pause,cancel,chooseOutput,chooseFiles,chooseFolder;ProgressBar progress;
    Switch metadata,cover,sidecars,smart,ask;
    Spinner organization,mode;
    SharedPreferences prefs;Uri destination;
    String selected="MP3";int kb=320;boolean preparing,awaitDestination;ArrayList<Button> formatButtons=new ArrayList<>(),qButtons=new ArrayList<>();
    Handler handler=new Handler(Looper.getMainLooper());ExecutorService importer=Executors.newSingleThreadExecutor();
    Runnable tick=new Runnable(){public void run(){refreshStatus();handler.postDelayed(this,800);}};
    int d(float n){return Math.round(n*getResources().getDisplayMetrics().density);}
    GradientDrawable bg(int color,int radius){GradientDrawable x=new GradientDrawable();x.setColor(color);x.setCornerRadius(d(radius));return x;}
    GradientDrawable outline(int color,int stroke){GradientDrawable x=bg(color,14);x.setStroke(d(1),stroke);return x;}
    LinearLayout column(){LinearLayout x=new LinearLayout(this);x.setOrientation(LinearLayout.VERTICAL);return x;}
    LinearLayout row(){LinearLayout x=new LinearLayout(this);x.setOrientation(LinearLayout.HORIZONTAL);x.setGravity(Gravity.CENTER_VERTICAL);return x;}
    void gap(LinearLayout l,int height){View v=new View(this);l.addView(v,new LinearLayout.LayoutParams(1,d(height)));}
    TextView text(String t,float size,int color,boolean bold){TextView x=new TextView(this);x.setText(t);x.setTextSize(size);x.setTextColor(color);x.setFontFeatureSettings("kern");if(bold)x.setTypeface(Typeface.create("sans-serif-medium",Typeface.NORMAL));return x;}
    Button button(String t,boolean main){Button b=new Button(this);b.setText(t);b.setTextSize(14);b.setTextColor(main?BG:TEXT);b.setAllCaps(false);b.setTypeface(Typeface.create("sans-serif-medium",0));b.setBackground(main?bg(ACCENT,14):outline(CARD,LINE));b.setMinHeight(d(46));b.setPadding(d(10),d(6),d(10),d(6));return b;}
    void full(LinearLayout l,View v){l.addView(v,new LinearLayout.LayoutParams(-1,-2));}
    void half(LinearLayout l,View v,int margin){LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(0,-2,1);p.setMargins(d(margin),0,0,0);l.addView(v,p);}
    LinearLayout card(String label,String desc){LinearLayout box=column();box.setPadding(d(16),d(15),d(16),d(15));box.setBackground(bg(CARD,20));full(body,box);full(box,text(label,19,TEXT,true));if(!desc.isEmpty()){gap(box,3);full(box,text(desc,13,MUTED,false));}gap(box,12);gap(body,12);return box;}
    @Override public void onCreate(Bundle saved){super.onCreate(saved);getWindow().setStatusBarColor(BG);getWindow().setNavigationBarColor(BG);prefs=getSharedPreferences(Store.PREF,MODE_PRIVATE);
        selected=prefs.getString("format","MP3");kb=prefs.getInt("quality",320);
        String dest=prefs.getString("destination","");if(!dest.isEmpty())destination=Uri.parse(dest);
        build();refreshImports();receive(getIntent());if(Build.VERSION.SDK_INT>=33&&checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS)!=PackageManager.PERMISSION_GRANTED)requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS},40);
    }
    @Override protected void onStart(){super.onStart();handler.post(tick);}
    @Override protected void onStop(){handler.removeCallbacks(tick);super.onStop();}
    @Override protected void onNewIntent(Intent i){super.onNewIntent(i);setIntent(i);receive(i);}
    @Override protected void onDestroy(){handler.removeCallbacks(tick);super.onDestroy();}
    void build(){
        ScrollView scroll=new ScrollView(this);scroll.setFillViewport(true);scroll.setBackgroundColor(BG);
        body=column();body.setPadding(d(18),d(20),d(18),d(28));scroll.addView(body);setContentView(scroll);
        LinearLayout header=row();TextView logo=text("≋",35,BG,true);logo.setGravity(Gravity.CENTER);logo.setBackground(bg(ACCENT,14));header.addView(logo,new LinearLayout.LayoutParams(d(54),d(54)));
        LinearLayout titles=column();LinearLayout.LayoutParams tp=new LinearLayout.LayoutParams(0,-2,1);tp.setMargins(d(13),0,0,0);header.addView(titles,tp);full(titles,text("Music MHA",23,TEXT,true));full(titles,text("Converter   /   1.0.0",14,MUTED,false));full(body,header);gap(body,22);
        full(body,text("Convierte tu música",29,TEXT,true));gap(body,4);full(body,text("Audio local • Sin conexión • Sin anuncios",14,MUTED,false));gap(body,20);
        LinearLayout source=card("Entrada","Comparte desde Music MHA o selecciona tus archivos.");
        LinearLayout r=row();chooseFiles=button("+ Archivos / ZIP",true);chooseFolder=button("Carpeta",false);half(r,chooseFiles,0);half(r,chooseFolder,8);full(source,r);chooseFiles.setOnClickListener(v->pickFiles());chooseFolder.setOnClickListener(v->pickTree(INPUT_FOLDER));
        gap(source,10);inputSummary=text("Sin archivos seleccionados",14,MUTED,true);full(source,inputSummary);sourceList=column();full(source,sourceList);
        clear=button("Quitar entradas",false);full(source,clear);clear.setOnClickListener(v->new AlertDialog.Builder(this).setTitle("Quitar entradas").setMessage("Solo se eliminarán las copias temporales; los originales no se modificarán.").setNegativeButton("Volver",null).setPositiveButton("Quitar",(a,b)->{Store.clear(this);refreshImports();}).show());
        LinearLayout format=card("Formato de salida","Elige el códec y la calidad que necesitas.");
        formatGrid=column();full(format,formatGrid);for(int i=0;i<Engine.FORMATS.length;i+=3){LinearLayout fr=row();for(int j=i;j<Math.min(i+3,Engine.FORMATS.length);j++){String f=Engine.FORMATS[j];Button b=button(f,false);formatButtons.add(b);half(fr,b,j==i?0:7);b.setOnClickListener(v->{selected=f;kb=defaultQuality(f);updateFormats();save();});}full(formatGrid,fr);gap(formatGrid,7);}
        formatSubtitle=text("",13,MUTED,false);full(format,formatSubtitle);gap(format,12);qualityLabel=text("Calidad / tasa de bits",14,TEXT,true);full(format,qualityLabel);gap(format,6);qualityGrid=column();full(format,qualityGrid);updateFormats();
        LinearLayout meta=card("Información musical","Conserva etiquetas y datos compatibles con el formato.");
        metadata=toggle(meta,"Metadatos de la canción",prefs.getBoolean("metadata",true));
        cover=toggle(meta,"Portada del álbum",prefs.getBoolean("cover",true));
        sidecars=toggle(meta,"JSON, letras y portadas complementarias",prefs.getBoolean("sidecars",true));
        smart=toggle(meta,"Evitar recodificación innecesaria",prefs.getBoolean("smart",true));
        LinearLayout output=card("Destino","Selecciona una ubicación de almacenamiento.");
        outputSummary=text(destination==null?"Selecciona la carpeta de resultados":displayPath(destination),14,ACCENT,true);full(output,outputSummary);gap(output,8);
        chooseOutput=button("Elegir carpeta de salida",false);full(output,chooseOutput);chooseOutput.setOnClickListener(v->pickTree(OUTPUT));
        ask=toggle(output,"Preguntar destino en cada conversión",prefs.getBoolean("ask",false));
        gap(output,10);full(output,text("Organización",14,TEXT,true));organization=spinner(new String[]{"Por origen","Artista / Álbum","Artista","Todos juntos"},prefs.getString("organization","Por origen"));full(output,organization);
        gap(output,10);full(output,text("Resultado",14,TEXT,true));mode=spinner(new String[]{"Archivos","ZIP","Archivos y ZIP"},prefs.getString("mode","Archivos"));full(output,mode);
        LinearLayout run=card("Conversión","Los originales nunca se sobrescriben.");
        progress=new ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);progress.setProgressTintList(ColorStateList.valueOf(ACCENT));full(run,progress);gap(run,8);
        status=text("Lista para convertir",14,MUTED,false);full(run,status);gap(run,12);
        convert=button("Iniciar conversión",true);full(run,convert);convert.setOnClickListener(v->start());
        LinearLayout cr=row();pause=button("Pausar / reanudar",false);cancel=button("Cancelar",false);half(cr,pause,0);half(cr,cancel,8);gap(run,8);full(run,cr);pause.setOnClickListener(v->send("pause"));cancel.setOnClickListener(v->send("cancel"));
        gap(run,8);Button open=button("Abrir carpeta de resultados",false);full(run,open);open.setOnClickListener(v->{if(destination==null){toast("Configura el destino");return;}try{Intent i=new Intent(Intent.ACTION_VIEW).setDataAndType(Store.treeDoc(destination),DocumentsContract.Document.MIME_TYPE_DIR).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);startActivity(i);}catch(Exception e){toast("Abre la ubicación desde el explorador de Android.");}});
        full(body,text("FFmpeg • Conversión en el dispositivo",12,MUTED,false));refreshStatus();
    }
    Switch toggle(LinearLayout l,String label,boolean val){Switch s=new Switch(this);s.setText(label);s.setTextColor(TEXT);s.setTextSize(14);s.setPadding(0,d(8),0,d(8));s.setChecked(val);s.setOnCheckedChangeListener((a,b)->save());full(l,s);return s;}
    Spinner spinner(String[] values,String chosen){Spinner s=new Spinner(this);ArrayAdapter<String> a=new ArrayAdapter<>(this,android.R.layout.simple_spinner_dropdown_item,values);s.setAdapter(a);int i=Arrays.asList(values).indexOf(chosen);s.setSelection(Math.max(i,0));s.setBackground(outline(CARD,LINE));s.setPadding(d(10),d(8),d(10),d(8));s.setOnItemSelectedListener(new android.widget.AdapterView.OnItemSelectedListener(){public void onItemSelected(AdapterView<?> p,View v,int pos,long id){if(v instanceof TextView)((TextView)v).setTextColor(TEXT);save();}public void onNothingSelected(AdapterView<?> p){}});return s;}
    int defaultQuality(String f){return f.equals("OPUS")?192:f.equals("WMA")?192:f.equals("AAC")?256:320;}
    void updateFormats(){
        for(int i=0;i<formatButtons.size();i++){boolean active=Engine.FORMATS[i].equals(selected);Button b=formatButtons.get(i);b.setBackground(active?bg(ACCENT,14):outline(CARD,LINE));b.setTextColor(active?BG:TEXT);}
        boolean loss=Engine.lossless(selected);formatSubtitle.setText(loss?"Sin pérdida adicional. No recupera calidad de una fuente comprimida.":"Codificación con pérdida; copia directa si el códec y la calidad son compatibles.");
        qualityGrid.removeAllViews();qualityLabel.setVisibility(loss?View.GONE:View.VISIBLE);qualityGrid.setVisibility(loss?View.GONE:View.VISIBLE);if(loss)return;
        int[] values=selected.equals("OPUS")?new int[]{64,96,128,192,256}:selected.equals("WMA")?new int[]{64,96,128,160,192}:new int[]{96,128,192,256,320};
        boolean exists=false;for(int n:values)if(kb==n)exists=true;if(!exists)kb=defaultQuality(selected);
        LinearLayout rr=row();qButtons.clear();for(int n:values){Button b=button(n+"k",kb==n);qButtons.add(b);half(rr,b,n==values[0]?0:5);b.setOnClickListener(v->{kb=n;updateFormats();save();});}full(qualityGrid,rr);
    }
    String displayPath(Uri u){try{return DocumentsContract.getTreeDocumentId(u).replace("primary:","Almacenamiento interno / ").replace(":"," / ");}catch(Exception e){return u.toString();}}
    void save(){if(prefs==null)return;SharedPreferences.Editor e=prefs.edit().putString("format",selected).putInt("quality",kb);if(metadata!=null)e.putBoolean("metadata",metadata.isChecked());if(cover!=null)e.putBoolean("cover",cover.isChecked());if(sidecars!=null)e.putBoolean("sidecars",sidecars.isChecked());if(smart!=null)e.putBoolean("smart",smart.isChecked());if(ask!=null)e.putBoolean("ask",ask.isChecked());if(organization!=null&&organization.getSelectedItem()!=null)e.putString("organization",organization.getSelectedItem().toString());if(mode!=null&&mode.getSelectedItem()!=null)e.putString("mode",mode.getSelectedItem().toString());if(destination!=null)e.putString("destination",destination.toString());e.apply();}
    void pickFiles(){Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);i.setType("*/*");i.addCategory(Intent.CATEGORY_OPENABLE);i.putExtra(Intent.EXTRA_ALLOW_MULTIPLE,true);i.putExtra(Intent.EXTRA_MIME_TYPES,new String[]{"audio/*","video/*","application/zip","application/x-zip-compressed","application/octet-stream"});i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);startActivityForResult(i,PICK);}
    void pickTree(int code){Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE);i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION|Intent.FLAG_GRANT_WRITE_URI_PERMISSION|Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);startActivityForResult(i,code);}
    @Override protected void onActivityResult(int code,int result,Intent data){super.onActivityResult(code,result,data);if(result!=RESULT_OK||data==null){awaitDestination=false;return;}if(code==OUTPUT&&data.getData()!=null){destination=data.getData();try{getContentResolver().takePersistableUriPermission(destination,data.getFlags()&(Intent.FLAG_GRANT_READ_URI_PERMISSION|Intent.FLAG_GRANT_WRITE_URI_PERMISSION));}catch(Exception e){toast("No se pudo conservar el permiso de la carpeta.");}outputSummary.setText(displayPath(destination));save();if(awaitDestination){awaitDestination=false;launch();}}else if(code==INPUT_FOLDER&&data.getData()!=null){Uri tree=data.getData();stageFolder(tree);}else if(code==PICK){ArrayList<Uri> list=new ArrayList<>();collect(data,list);stage(list,"");}}
    void collect(Intent i,ArrayList<Uri> list){if(i.getData()!=null)list.add(i.getData());ClipData c=i.getClipData();if(c!=null)for(int n=0;n<c.getItemCount();n++){Uri u=c.getItemAt(n).getUri();if(u!=null&&!list.contains(u))list.add(u);}}
    void receive(Intent i){if(i==null)return;String action=i.getAction();if(!Intent.ACTION_SEND.equals(action)&&!Intent.ACTION_SEND_MULTIPLE.equals(action)&&!Intent.ACTION_VIEW.equals(action))return;ArrayList<Uri> list=new ArrayList<>();collect(i,list);
        if(Intent.ACTION_SEND_MULTIPLE.equals(action)){ArrayList<Uri> extra=i.getParcelableArrayListExtra(Intent.EXTRA_STREAM);if(extra!=null)for(Uri u:extra)if(!list.contains(u))list.add(u);}else{Uri u=i.getParcelableExtra(Intent.EXTRA_STREAM);if(u!=null&&!list.contains(u))list.add(u);}
        if(list.isEmpty())toast("Comparte el archivo de audio o ZIP, no solo un enlace.");else stage(list,"");i.setAction(Intent.ACTION_MAIN);setIntent(i);}
    void stageFolder(Uri tree){if(preparing||ConvertService.running){toast("Espera a que termine el proceso actual");return;}preparing=true;refreshStatus();importer.submit(()->{try{stageInternal(Store.walk(this,tree),Store.leaf(DocumentsContract.getTreeDocumentId(tree)));}catch(Exception e){runOnUiThread(()->toast("Error: "+e.getMessage()));}finally{runOnUiThread(()->{preparing=false;refreshImports();refreshStatus();});}});}
    void stage(List<Uri> list,String group){if(preparing||ConvertService.running){toast("Espera a que termine el proceso actual");return;}preparing=true;refreshStatus();importer.submit(()->{try{stageInternal(list,group);}finally{runOnUiThread(()->{preparing=false;refreshImports();refreshStatus();});}});}
    void stageInternal(List<Uri> list,String group){int good=0,fail=0;String error="";for(Uri u:list){try{Store.stage(this,u,Store.name(this,u),group);good++;}catch(Exception e){fail++;error=e.getMessage();}}final String summary=good+" entradas importadas"+(fail>0?" • "+fail+" errores: "+error:"");runOnUiThread(()->toast(summary));}
    void refreshImports(){JSONArray a=Store.imports(this);inputSummary.setText(a.length()==0?"Sin archivos seleccionados":a.length()+" entradas listas (un ZIP puede contener varias pistas)");sourceList.removeAllViews();for(int i=0;i<Math.min(a.length(),5);i++){JSONObject x=a.optJSONObject(i);if(x!=null){TextView t=text("•  "+x.optString("name"),13,TEXT,false);t.setMaxLines(1);t.setEllipsize(android.text.TextUtils.TruncateAt.END);full(sourceList,t);}}if(a.length()>5)full(sourceList,text("+"+(a.length()-5)+" más",12,MUTED,false));}
    void refreshStatus(){boolean active=ConvertService.running;boolean locked=active||preparing;convert.setEnabled(!locked);clear.setEnabled(!locked);chooseFiles.setEnabled(!locked);chooseFolder.setEnabled(!locked);chooseOutput.setEnabled(!locked);pause.setEnabled(active);cancel.setEnabled(active);
        if(preparing){status.setText("Importando archivos… no cierres la aplicación.");progress.setIndeterminate(true);return;}
        try{JSONObject s=new JSONObject(Store.read(ConvertService.statusFile(this)));int t=s.optInt("total"),done=s.optInt("done");progress.setIndeterminate(active&&t==0);progress.setMax(Math.max(1,t));progress.setProgress(done);status.setText(s.optString("message")+(active?"":""));if(!active&&s.optBoolean("active"))status.setText("Conversión interrumpida. Las entradas se conservan; vuelve a iniciar.");if(!active&&Store.imports(this).length()==0&&!inputSummary.getText().toString().startsWith("Sin"))refreshImports();}catch(Exception e){progress.setIndeterminate(false);}
    }
    void start(){if(Store.imports(this).length()==0){toast("Primero importa archivos");return;}if(destination==null||ask.isChecked()){awaitDestination=true;pickTree(OUTPUT);}else launch();}
    void launch(){try{save();JSONObject job=new JSONObject().put("imports",Store.imports(this)).put("destination",destination.toString()).put("format",selected).put("quality",kb).put("metadata",metadata.isChecked()).put("cover",cover.isChecked()).put("sidecars",sidecars.isChecked()).put("smart",smart.isChecked()).put("organization",organization.getSelectedItem().toString()).put("mode",mode.getSelectedItem().toString());Store.write(ConvertService.jobFile(this),job.toString());startForegroundService(new Intent(this,ConvertService.class));status.setText("Preparando conversión…");}catch(Exception e){toast(e.getMessage());}}
    void send(String action){if(ConvertService.running)startService(new Intent(this,ConvertService.class).setAction(action));}
    void toast(String s){Toast.makeText(this,s,Toast.LENGTH_LONG).show();}
}
