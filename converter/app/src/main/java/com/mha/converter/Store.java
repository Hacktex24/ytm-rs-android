package com.mha.converter;
import android.content.*;
import android.database.Cursor;
import android.net.Uri;
import android.provider.DocumentsContract;
import android.provider.OpenableColumns;
import org.json.*;
import java.io.*;
import java.util.*;
import java.util.zip.*;

final class Store {
    static final String PREF="converter";
    static final Set<String> AUDIO=new HashSet<>(Arrays.asList("mp3","m4a","mp4","flac","wav","wave","opus","ogg","oga","aac","alac","wma","aiff","aif","amr","mka","webm","mkv","ac3","caf","3gp","mov","m4b"));
    static String ext(String n){int p=n.lastIndexOf('.');return p<0?"":n.substring(p+1).toLowerCase(Locale.ROOT);}
    static String stem(String n){int p=n.lastIndexOf('.');return p<=0?n:n.substring(0,p);}
    static String safe(String s){s=s.replaceAll("[\\\\/:*?\"<>|\\p{Cntrl}]","_").trim();if(s.equals(".")||s.equals("..")||s.isEmpty())s="Audio";return s.length()>140?s.substring(0,140):s;}
    static String leaf(String n){return n.replace('\\','/').substring(n.replace('\\','/').lastIndexOf('/')+1);}
    static File root(Context c){File f=new File(c.getFilesDir(),"queue");f.mkdirs();return f;}
    static File manifest(Context c){return new File(root(c),"imports.json");}
    static synchronized JSONArray imports(Context c){try{return new JSONArray(read(manifest(c)));}catch(Exception e){return new JSONArray();}}
    static String read(File f)throws IOException{try(InputStream in=new FileInputStream(f);ByteArrayOutputStream out=new ByteArrayOutputStream()){copy(in,out);return out.toString("UTF-8");}}
    static synchronized void write(File f,String s)throws IOException{File tmp=new File(f.getParentFile(),f.getName()+".tmp");try(FileOutputStream o=new FileOutputStream(tmp)){o.write(s.getBytes("UTF-8"));o.getFD().sync();}if(!tmp.renameTo(f))throw new IOException("No se guardó el estado");}
    static void copy(InputStream i,OutputStream o)throws IOException{byte[] b=new byte[128*1024];int n;while((n=i.read(b))!=-1){if(Thread.currentThread().isInterrupted())throw new InterruptedIOException();o.write(b,0,n);}}
    static String name(Context c,Uri u){try(Cursor x=c.getContentResolver().query(u,new String[]{OpenableColumns.DISPLAY_NAME},null,null,null)){if(x!=null&&x.moveToFirst())return x.getString(0);}catch(Exception ignored){}return u.getLastPathSegment()==null?"audio":leaf(u.getLastPathSegment());}
    static synchronized void stage(Context c,Uri u,String name,String group)throws Exception {
        String fn= safe(leaf(name));String extension=ext(fn);
        String type=c.getContentResolver().getType(u);
        if(!AUDIO.contains(extension)&&!extension.equals("zip")){
            if(type!=null&&type.contains("zip"))fn+=".zip";
            else if(type!=null&&type.startsWith("audio/"))fn+=".audio";
            else throw new IOException("Archivo no compatible: "+name);
        }
        File dst=new File(root(c),UUID.randomUUID()+"."+ext(fn));
        try{
            try(InputStream in=c.getContentResolver().openInputStream(u);OutputStream out=new FileOutputStream(dst)){if(in==null)throw new IOException("No se pudo leer");copy(in,out);}
            if(dst.length()==0)throw new IOException("Archivo vacío");
            JSONArray a=imports(c);a.put(new JSONObject().put("name",fn).put("file",dst.getName()).put("group",group));write(manifest(c),a.toString());
        }catch(Exception e){dst.delete();throw e;}
    }
    static synchronized void clear(Context c){for(File f:root(c).listFiles()!=null?root(c).listFiles():new File[0])if(f.isFile()&&!f.getName().equals("job.json")&&!f.getName().equals("status.json"))f.delete();}
    static Uri treeDoc(Uri t){return DocumentsContract.buildDocumentUriUsingTree(t,DocumentsContract.getTreeDocumentId(t));}
    static Uri childDir(Context c,Uri parent,String name)throws IOException{
        String id=DocumentsContract.getDocumentId(parent);
        Uri children=DocumentsContract.buildChildDocumentsUriUsingTree(parent,id);
        try(Cursor x=c.getContentResolver().query(children,new String[]{DocumentsContract.Document.COLUMN_DOCUMENT_ID,DocumentsContract.Document.COLUMN_DISPLAY_NAME,DocumentsContract.Document.COLUMN_MIME_TYPE},null,null,null)){
            if(x!=null)while(x.moveToNext())if(name.equals(x.getString(1))&&DocumentsContract.Document.MIME_TYPE_DIR.equals(x.getString(2)))return DocumentsContract.buildDocumentUriUsingTree(parent,x.getString(0));
        }
        Uri d=DocumentsContract.createDocument(c.getContentResolver(),parent,DocumentsContract.Document.MIME_TYPE_DIR,name);if(d==null)throw new IOException("No se pudo crear carpeta "+name);return d;
    }
    static Uri writeDoc(Context c,Uri parent,String name,String mime,File f)throws IOException{
        Uri d=DocumentsContract.createDocument(c.getContentResolver(),parent,mime,safe(name));if(d==null)throw new IOException("No se pudo crear "+name);
        try(InputStream i=new FileInputStream(f);OutputStream o=c.getContentResolver().openOutputStream(d,"w")){if(o==null)throw new IOException("Sin permiso de escritura");copy(i,o);return d;}
        catch(IOException e){try{DocumentsContract.deleteDocument(c.getContentResolver(),d);}catch(Exception ignored){}throw e;}
    }
    static List<Uri> walk(Context c,Uri tree)throws IOException{
        ArrayList<Uri> out=new ArrayList<>();ArrayDeque<Uri> dirs=new ArrayDeque<>();Set<String> visited=new HashSet<>();dirs.add(treeDoc(tree));
        while(!dirs.isEmpty()){
            Uri d=dirs.remove();String id=DocumentsContract.getDocumentId(d);if(!visited.add(id))continue;
            Uri children=DocumentsContract.buildChildDocumentsUriUsingTree(tree,id);
            try(Cursor x=c.getContentResolver().query(children,new String[]{DocumentsContract.Document.COLUMN_DOCUMENT_ID,DocumentsContract.Document.COLUMN_DISPLAY_NAME,DocumentsContract.Document.COLUMN_MIME_TYPE},null,null,null)){
                if(x!=null)while(x.moveToNext()){Uri u=DocumentsContract.buildDocumentUriUsingTree(tree,x.getString(0));if(DocumentsContract.Document.MIME_TYPE_DIR.equals(x.getString(2)))dirs.add(u);else if(AUDIO.contains(ext(x.getString(1)))||"zip".equals(ext(x.getString(1))))out.add(u);}
            }
        }return out;
    }
    static String pathSafe(String path){ArrayList<String> parts=new ArrayList<>();for(String part:path.replace('\\','/').split("/"))if(!part.isEmpty()&&!part.equals(".")&&!part.equals(".."))parts.add(safe(part));return String.join("/",parts);}
    static void remove(File f){if(f.isDirectory()){File[] fs=f.listFiles();if(fs!=null)for(File i:fs)remove(i);}f.delete();}
}
