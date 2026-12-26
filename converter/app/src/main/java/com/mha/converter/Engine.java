package com.mha.converter;
import android.content.Context;
import android.util.Base64;
import android.graphics.BitmapFactory;
import org.json.*;
import java.io.*;
import java.util.*;

final class Engine {
    static final String[] FORMATS={"MP3","M4A (AAC)","FLAC","WAV","OPUS","OGG","ALAC","AAC","WMA"};
    static String ext(String f){switch(f){case "M4A (AAC)":case "ALAC":return "m4a";default:return f.toLowerCase(Locale.ROOT);}}
    static String codec(String f){switch(f){case "MP3":return "libmp3lame";case "M4A (AAC)":case "AAC":return "aac";case "FLAC":return "flac";case "WAV":return "pcm_s24le";case "OPUS":return "libopus";case "OGG":return "libvorbis";case "ALAC":return "alac";case "WMA":return "wmav2";default:throw new IllegalArgumentException(f);}}
    static boolean lossless(String f){return f.equals("FLAC")||f.equals("WAV")||f.equals("ALAC");}
    static String mime(String f){switch(f){case "MP3":return "audio/mpeg";case "M4A (AAC)":case "ALAC":return "audio/mp4";case "OPUS":case "OGG":return "audio/ogg";case "WMA":return "audio/x-ms-wma";default:return "audio/"+ext(f);}}
    final Context ctx;volatile Process process;volatile boolean canceled;
    Engine(Context ctx){this.ctx=ctx;}
    void cancel(){canceled=true;Process p=process;if(p!=null)p.destroy();}
    String run(String tool,List<String> args)throws Exception{
        if(canceled)throw new InterruptedIOException("Cancelado");
        ArrayList<String> cmd=new ArrayList<>();cmd.add(new File(ctx.getApplicationInfo().nativeLibraryDir,"lib"+tool+".so").getAbsolutePath());cmd.addAll(args);
        Process p=new ProcessBuilder(cmd).redirectErrorStream(true).start();process=p;
        ByteArrayOutputStream o=new ByteArrayOutputStream();
        try(InputStream in=p.getInputStream()){byte[] b=new byte[8192];int n;while((n=in.read(b))!=-1){if(o.size()<2*1024*1024)o.write(b,0,n);if(canceled){p.destroy();throw new InterruptedIOException();}}}
        int s=p.waitFor();process=null;String output=o.toString("UTF-8");if(s!=0)throw new IOException(output.isEmpty()?"Error del motor "+s:output.substring(0,Math.min(output.length(),1200)));return output;
    }
    JSONObject probe(File f)throws Exception{return new JSONObject(run("ffprobe",Arrays.asList("-v","error","-show_format","-show_streams","-of","json",f.getAbsolutePath())));}
    static JSONObject tags(JSONObject probe){
        JSONObject out=new JSONObject();
        try{
            JSONObject format=probe.optJSONObject("format");JSONObject a=format==null?null:format.optJSONObject("tags");if(a!=null){Iterator<String> k=a.keys();while(k.hasNext()){String x=k.next();out.put(x.toLowerCase(Locale.ROOT),a.get(x));}}
            JSONArray streams=probe.optJSONArray("streams");for(int i=0;streams!=null&&i<streams.length();i++){JSONObject st=streams.getJSONObject(i);if(!"audio".equals(st.optString("codec_type")))continue;JSONObject t=st.optJSONObject("tags");if(t!=null){Iterator<String> k=t.keys();while(k.hasNext()){String x=k.next();out.put(x.toLowerCase(Locale.ROOT),t.get(x));}}break;}
        }catch(Exception ignored){}return out;
    }
    static JSONObject audio(JSONObject p){JSONArray a=p.optJSONArray("streams");for(int i=0;a!=null&&i<a.length();i++){JSONObject s=a.optJSONObject(i);if(s!=null&&"audio".equals(s.optString("codec_type")))return s;}return new JSONObject();}
    static int coverIndex(JSONObject p){JSONArray a=p.optJSONArray("streams");for(int i=0;a!=null&&i<a.length();i++){JSONObject s=a.optJSONObject(i);if(s==null)continue;JSONObject d=s.optJSONObject("disposition");if("video".equals(s.optString("codec_type"))&&d!=null&&d.optInt("attached_pic")==1)return s.optInt("index",-1);}return -1;}
    static boolean canCopy(String fmt,JSONObject probe,int kb){
        String current=audio(probe).optString("codec_name");String desired=codec(fmt);if(desired.equals("libmp3lame"))desired="mp3";if(desired.equals("libopus"))desired="opus";if(desired.equals("libvorbis"))desired="vorbis";
        if(!current.equals(desired))return false;
        if(lossless(fmt))return true;
        long br=audio(probe).optLong("bit_rate",0);return br==0||br<=kb*1050L;
    }
    void convert(File in,File out,String fmt,int quality,boolean preserve,boolean cover,boolean smart,JSONObject probe,File art)throws Exception{
        JSONObject t=tags(probe);int pic=cover?coverIndex(probe):-1;
        if(pic>=0){try{run("ffmpeg",Arrays.asList("-hide_banner","-loglevel","error","-nostdin","-y","-i",in.toString(),"-map","0:"+pic,"-frames:v","1","-c:v","mjpeg","-q:v","2",art.toString()));}catch(Exception ignored){art.delete();}}
        boolean attach=art.isFile()&&Arrays.asList("MP3","M4A (AAC)","ALAC","FLAC").contains(fmt);
        ArrayList<String> a=new ArrayList<>(Arrays.asList("-hide_banner","-loglevel","error","-nostdin","-y","-i",in.toString()));
        if(attach){a.add("-i");a.add(art.toString());}
        Collections.addAll(a,"-map","0:a:0","-map_metadata",preserve?"0":"-1","-map_chapters","-1","-c:a",smart&&canCopy(fmt,probe,quality)?"copy":codec(fmt));
        if(!(smart&&canCopy(fmt,probe,quality))&&!lossless(fmt))Collections.addAll(a,"-b:a",quality+"k");
        if(fmt.equals("FLAC")&&!(smart&&canCopy(fmt,probe,quality)))Collections.addAll(a,"-compression_level","5");
        if(preserve){Iterator<String> keys=t.keys();while(keys.hasNext()){String key=keys.next();String val=t.optString(key);if(val.length()<18000&&!key.equals("metadata_block_picture")&&!key.equals("encoder"))Collections.addAll(a,"-metadata",key+"="+val);}}
        if(art.isFile()&&(fmt.equals("OPUS")||fmt.equals("OGG"))){
            File small=new File(art.getParentFile(),"small-cover.jpg");
            try{
                run("ffmpeg",Arrays.asList("-hide_banner","-loglevel","error","-nostdin","-y","-i",art.toString(),"-vf","scale=256:256:force_original_aspect_ratio=decrease","-frames:v","1","-q:v","5",small.toString()));
                if(small.length()>0&&small.length()<60000){
                    BitmapFactory.Options opt=new BitmapFactory.Options();opt.inJustDecodeBounds=true;BitmapFactory.decodeFile(small.toString(),opt);
                    ByteArrayOutputStream bytes=new ByteArrayOutputStream();DataOutputStream data=new DataOutputStream(bytes);
                    byte[] mime="image/jpeg".getBytes("UTF-8");data.writeInt(3);data.writeInt(mime.length);data.write(mime);data.writeInt(0);data.writeInt(opt.outWidth);data.writeInt(opt.outHeight);data.writeInt(24);data.writeInt(0);data.writeInt((int)small.length());try(InputStream inArt=new FileInputStream(small)){Store.copy(inArt,data);}
                    Collections.addAll(a,"-metadata","METADATA_BLOCK_PICTURE="+Base64.encodeToString(bytes.toByteArray(),Base64.NO_WRAP));
                }
            }catch(Exception ignored){}finally{small.delete();}
        }
        if(attach)Collections.addAll(a,"-map","1:v:0","-c:v","mjpeg","-disposition:v:0","attached_pic","-metadata:s:v:0","title=Album cover","-metadata:s:v:0","comment=Cover (front)");
        if(fmt.equals("MP3"))Collections.addAll(a,"-id3v2_version","3");
        if(fmt.equals("M4A (AAC)")||fmt.equals("ALAC"))Collections.addAll(a,"-movflags","+faststart");
        a.add(out.toString());
        try{run("ffmpeg",a);}catch(Exception e){if(smart&&canCopy(fmt,probe,quality)&&!canceled){int n=a.indexOf("-c:a");a.set(n+1,codec(fmt));if(!lossless(fmt)){a.add(a.size()-1,"-b:a");a.add(a.size()-1,quality+"k");}run("ffmpeg",a);}else throw e;}
        if(!out.isFile()||out.length()==0)throw new IOException("Salida vacía");
        JSONObject target=probe(out);if(audio(target).optString("codec_name").isEmpty())throw new IOException("Salida no verificable");
    }
}
