//! Mobile anonymous search, adapted from upstream ytmapi.rs and ytm.rs.
//! GPL-3.0-only; original project https://github.com/grapedjuice/ytm-rs.
//! No account cookies or stream extraction.
use crate::model::{Track, Link, Thumb};
use serde_json::{Value,json};
use std::{collections::HashSet,time::Duration};
const ORIGIN: &str = "https://music.youtube.com";
const FALLBACK: &str = "1.20261006.10.00";
fn between<'a>(s: &'a str, start: &str, end: &str) -> Option<&'a str> {
    let s=s.split_once(start)?.1; Some(s.split_once(end)?.0)
}
pub fn search(query: &str) -> Result<Vec<Track>,String> {
    let http=reqwest::blocking::Client::builder().timeout(Duration::from_secs(20))
        .user_agent("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36")
        .build().map_err(|e|e.to_string())?;
    let html=http.get(ORIGIN).send().and_then(|r|r.error_for_status()).and_then(|r|r.text()).map_err(|e|format!("Conexión: {e}"))?;
    let ver=between(&html,"\"INNERTUBE_CLIENT_VERSION\":\"","\"").or_else(||between(&html,"\"INNERTUBE_CONTEXT_CLIENT_VERSION\":\"","\"")).unwrap_or(FALLBACK);
    let visitor=between(&html,"\"VISITOR_DATA\":\"","\"").unwrap_or("");
    let body=json!({"query":query,"params":"EgWKAQIIAWoQEAMQBBAJEAoQBRAREBAQFQ%3D%3D",
        "context":{"client":{"clientName":"WEB_REMIX","clientVersion":ver,"platform":"DESKTOP","originalUrl":ORIGIN,"visitorData":visitor,"hl":"en","gl":"MX"},
        "request":{"useSsl":true}}});
    let mut req=http.post(format!("{ORIGIN}/youtubei/v1/search?prettyPrint=false")).header("Origin",ORIGIN).header("Referer",ORIGIN)
        .header("X-YouTube-Client-Name","67").header("X-YouTube-Client-Version",ver);
    if !visitor.is_empty(){req=req.header("X-Goog-Visitor-Id",visitor);}
    let value:Value=req.json(&body).send().and_then(|r|r.error_for_status()).and_then(|r|r.json()).map_err(|e|format!("Búsqueda: {e}"))?;
    Ok(parse(&value))
}
fn text(v:&Value)->String {
    if let Some(s)=v["simpleText"].as_str(){return s.to_owned()}
    v["runs"].as_array().map(|a|a.iter().filter_map(|r|r["text"].as_str()).collect::<Vec<_>>().join("")).unwrap_or_default()
}
fn track(r:&Value)->Option<Track>{
    let cols=r["flexColumns"].as_array()?;
    let title_col=&cols.first()?["musicResponsiveListItemFlexColumnRenderer"]["text"];
    let title=text(title_col);
    let id=r["playlistItemData"]["videoId"].as_str().or_else(||title_col["runs"].as_array()?.iter().find_map(|run|run["navigationEndpoint"]["watchEndpoint"]["videoId"].as_str()))?;
    if title.trim().is_empty() || id.len()!=11 || !id.bytes().all(|b|b.is_ascii_alphanumeric()||b==b'-'||b==b'_'){return None}
    let details=cols.get(1).map(|c|text(&c["musicResponsiveListItemFlexColumnRenderer"]["text"])).unwrap_or_default();
    let mut artists=Vec::new();
    for part in details.split('•').map(str::trim) {if !part.is_empty() && !matches!(part,"Song"|"Video"|"Episode"){artists.push(Link{name:part.to_owned(),id:None});break}}
    let thumbs=r.pointer("/thumbnail/musicThumbnailRenderer/thumbnail/thumbnails").and_then(Value::as_array).map(|a|a.iter().filter_map(|v|Some(Thumb{url:v["url"].as_str()?.to_owned(),width:v["width"].as_u64().unwrap_or(0) as u32,height:v["height"].as_u64().unwrap_or(0) as u32})).collect()).unwrap_or_default();
    Some(Track{id:id.to_owned(),title,artists,thumbs,..Default::default()})
}
fn parse(v:&Value)->Vec<Track>{
    fn walk(v:&Value,seen:&mut HashSet<String>,out:&mut Vec<Track>){
        match v {
            Value::Object(m)=>{if let Some(r)=m.get("musicResponsiveListItemRenderer"){if let Some(t)=track(r){if seen.insert(t.id.clone()){out.push(t);}}return}for x in m.values(){walk(x,seen,out)}}
            Value::Array(a)=>for x in a{walk(x,seen,out)},
            _=>{}
        }
    }
    let mut out=Vec::new();walk(v,&mut HashSet::new(),&mut out);out
}
#[cfg(test)]
mod tests{
    use super::*;
    #[test]fn parses_song_and_deduplicates(){
        let row=json!({"musicResponsiveListItemRenderer":{"playlistItemData":{"videoId":"abcdefghijk"},"flexColumns":[{"musicResponsiveListItemFlexColumnRenderer":{"text":{"runs":[{"text":"Title"}]}}},{"musicResponsiveListItemFlexColumnRenderer":{"text":{"runs":[{"text":"Artist • Album"}]}}}]}});
        let v=parse(&json!([row.clone(),row]));assert_eq!(v.len(),1);assert_eq!(v[0].artist_line(),"Artist");
    }
}
