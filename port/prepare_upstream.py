"""Prepare a first Android compilation of the COMPLETE upstream source tree.
Run with the path to an exact checkout of the upstream revision. No mock UI.
This is a work-in-progress compile target, not a supported release.
"""
from pathlib import Path
import sys
root = Path(sys.argv[1])
def change(s, before, after):
    if s.count(before) != 1:
        raise RuntimeError(f"Unexpected upstream source: {before[:100]}")
    return s.replace(before, after, 1)
# Music Mha 0.5.12 candidate: baseline backports (upstream #638 #855 #847 #737 #713).
# Apply before Android adaptations; each hunk must match exactly.
import json as _mha_json
for _mha_path, _mha_before, _mha_after in _mha_json.loads("[[\"src/ui/find.rs\",\"        Page::Library(LibTab::Downloads) => \\\"downloads\\\",\\n        Page::Library(LibTab::Playlists) => \\\"playlists\\\",\\n        Page::Library(LibTab::Albums) => \\\"albums\\\",\\n        Page::Library(LibTab::Podcasts) => \\\"podcasts\\\",\\n        _ => return None,\\n    };\\n\",\"        Page::Library(LibTab::Downloads) => \\\"downloads\\\",\\n        Page::Library(LibTab::Playlists) => \\\"playlists\\\",\\n        Page::Library(LibTab::Albums) => \\\"albums\\\",\\n        Page::Library(LibTab::Artists) => \\\"artists\\\",\\n        Page::Library(LibTab::Podcasts) => \\\"podcasts\\\",\\n        _ => return None,\\n    };\\n\"],[\"src/ui/find.rs\",\"        cards[1].title = \\\"Aardvark\\\".into();\\n        assert_eq!(f.cards(&page, &cards), vec![0, 2, 1]);\\n    }\\n}\\n\",\"        cards[1].title = \\\"Aardvark\\\".into();\\n        assert_eq!(f.cards(&page, &cards), vec![0, 2, 1]);\\n    }\\n\\n    #[test]\\n    fn artist_grid_sorts_by_name() {\\n        let page = Page::Library(LibTab::Artists);\\n        let mut f = ListFind::default();\\n        let cards = vec![card(\\\"Radiohead\\\"), card(\\\"ABBA\\\"), card(\\\"Zappa\\\")];\\n        f.set_sort(&page, Sort::Title);\\n        assert_eq!(f.sort(&page), Sort::Title);\\n        assert_eq!(f.cards(&page, &cards), vec![1, 0, 2]);\\n    }\\n}\\n\"],[\"src/m4a.rs\",\"\\nuse crate::video::{be32, be64, boxes, find};\\n\\n/// A run of samples that sit together in the file: one `trun`'s.\\nstruct Chunk {\\n    /// Where its first sample starts in the fragmented file.\\n\",\"\\nuse crate::video::{be32, be64, boxes, find};\\n\\n/// The most samples a chunk of the plain file has: 32 of 1024 is under a second. A\\n/// fragment's run is 10 s (about 430), and players that read a chunk at a time\\n/// (some bots, car and older players) stutter at each one's edge.\\nconst MAX_CHUNK: usize = 32;\\n\\n/// A run of samples that sit together in the file: one `trun`'s.\\nstruct Chunk {\\n    /// Where its first sample starts in the fragmented file.\\n\"],[\"src/m4a.rs\",\"    if chunks.is_empty() || !chunks.iter().all(|c| mdats.iter().any(|m| m.start <= c.at && c.at + len(c) <= m.end)) {\\n        return None;\\n    }\\n    let mdat_len: usize = chunks.iter().map(len).sum();\\n    let media_duration: u64 = durations.iter().map(|&d| d as u64).sum();\\n    let ftyp = mp4_box(b\\\"ftyp\\\", b\\\"M4A \\\\0\\\\0\\\\0\\\\0M4A mp42isom\\\");\\n\",\"    if chunks.is_empty() || !chunks.iter().all(|c| mdats.iter().any(|m| m.start <= c.at && c.at + len(c) <= m.end)) {\\n        return None;\\n    }\\n    // Cut into short chunks; the bytes stay where they are, one after another.\\n    let chunks: Vec<Chunk> = chunks\\n        .into_iter()\\n        .flat_map(|c| {\\n            let mut at = c.at;\\n            c.sizes\\n                .chunks(MAX_CHUNK)\\n                .map(|sizes| {\\n                    let piece = Chunk { at, sizes: sizes.to_vec() };\\n                    at += len(&piece);\\n                    piece\\n                })\\n                .collect::<Vec<_>>()\\n        })\\n        .collect();\\n    let mdat_len: usize = chunks.iter().map(len).sum();\\n    let media_duration: u64 = durations.iter().map(|&d| d as u64).sum();\\n    let ftyp = mp4_box(b\\\"ftyp\\\", b\\\"M4A \\\\0\\\\0\\\\0\\\\0M4A mp42isom\\\");\\n\"],[\"src/m4a.rs\",\"        out\\n    }\\n\\n    #[test]\\n    fn a_fragmented_file_is_laid_out_plain_with_the_same_samples() {\\n        let fragments = vec![samples(40, 1), samples(40, 2), samples(13, 3)];\\n\",\"        out\\n    }\\n\\n    /// How many samples each of the plain file's chunks has, from `stsc` and `stco`.\\n    fn chunk_samples(plain: &[u8]) -> Vec<u32> {\\n        let stbl = find(plain, &[\\\"moov\\\", \\\"trak\\\", \\\"mdia\\\", \\\"minf\\\", \\\"stbl\\\"]).unwrap();\\n        let (stsc, stco) = (find(stbl, &[\\\"stsc\\\"]).unwrap(), find(stbl, &[\\\"stco\\\"]).unwrap());\\n        let runs: Vec<(u32, u32)> = (0..be32(stsc, 4).unwrap() as usize).map(|i| (be32(stsc, 8 + 12 * i).unwrap(), be32(stsc, 12 + 12 * i).unwrap())).collect();\\n        (1..=be32(stco, 4).unwrap()).map(|c| runs.iter().rev().find(|(first, _)| *first <= c).unwrap().1).collect()\\n    }\\n\\n    #[test]\\n    fn a_long_fragment_is_cut_into_chunks_of_at_most_32_samples() {\\n        // As YouTube's: about 430 samples a fragment.\\n        let fragments = vec![samples(431, 4), samples(430, 5), samples(100, 6)];\\n        let plain = unfragment(&fragmented(&fragments)).unwrap();\\n        let per = chunk_samples(&plain);\\n        assert!(per.iter().all(|&n| (1..=MAX_CHUNK as u32).contains(&n)), \\\"{per:?}\\\");\\n        assert_eq!(per.len(), 14 + 14 + 4);\\n        assert_eq!(per.iter().sum::<u32>(), 961);\\n        assert_eq!(read_back(&plain), fragments.concat());\\n        // `mdat` is the samples in order, as before.\\n        assert_eq!(find(&plain, &[\\\"mdat\\\"]).unwrap(), fragments.concat().concat());\\n    }\\n\\n    #[test]\\n    fn a_fragmented_file_is_laid_out_plain_with_the_same_samples() {\\n        let fragments = vec![samples(40, 1), samples(40, 2), samples(13, 3)];\\n\"],[\"src/m4a.rs\",\"        let stbl = find(moov, &[\\\"trak\\\", \\\"mdia\\\", \\\"minf\\\", \\\"stbl\\\"]).unwrap();\\n        assert_eq!(find(stbl, &[\\\"stts\\\"]), Some(&[0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 93, 0, 0, 4, 0][..]));\\n        assert_eq!(be32(find(moov, &[\\\"trak\\\", \\\"mdia\\\", \\\"mdhd\\\"]).unwrap(), 16), Some(93 * 1024));\\n        // Two chunks of 40, then one of 13.\\n        assert_eq!(find(stbl, &[\\\"stsc\\\"]), Some(&[0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 1, 0, 0, 0, 40, 0, 0, 0, 1, 0, 0, 0, 3, 0, 0, 0, 13, 0, 0, 0, 1][..]));\\n        // Laid out already: nothing to do.\\n        assert_eq!(unfragment(&plain), None);\\n        // Cut short (a download that stopped): not touched.\\n\",\"        let stbl = find(moov, &[\\\"trak\\\", \\\"mdia\\\", \\\"minf\\\", \\\"stbl\\\"]).unwrap();\\n        assert_eq!(find(stbl, &[\\\"stts\\\"]), Some(&[0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 93, 0, 0, 4, 0][..]));\\n        assert_eq!(be32(find(moov, &[\\\"trak\\\", \\\"mdia\\\", \\\"mdhd\\\"]).unwrap(), 16), Some(93 * 1024));\\n        // Each run of 40 as chunks of 32 and 8, then one of 13.\\n        assert_eq!(chunk_samples(&plain), [32, 8, 32, 8, 13]);\\n        // Laid out already: nothing to do.\\n        assert_eq!(unfragment(&plain), None);\\n        // Cut short (a download that stopped): not touched.\\n\"],[\"src/m4a.rs\",\"    fn a_plain_file_reads_back_through_symphonia_and_takes_tags() {\\n        use symphonia::core::formats::{FormatOptions, FormatReader};\\n        use symphonia::core::io::MediaSourceStream;\\n        let fragments = vec![samples(30, 7), samples(30, 8)];\\n        let plain = unfragment(&fragmented(&fragments)).unwrap();\\n        // Tagged as a download is, with a cover that makes `moov` grow: mp4ameta moves the\\n        // chunk offsets along.\\n\",\"    fn a_plain_file_reads_back_through_symphonia_and_takes_tags() {\\n        use symphonia::core::formats::{FormatOptions, FormatReader};\\n        use symphonia::core::io::MediaSourceStream;\\n        let fragments = vec![samples(100, 7), samples(70, 8)];\\n        let plain = unfragment(&fragmented(&fragments)).unwrap();\\n        // Tagged as a download is, with a cover that makes `moov` grow: mp4ameta moves the\\n        // chunk offsets along.\\n\"],[\"src/m4a.rs\",\"        assert!(is_fragmented(&path).unwrap());\\n        let _ = std::fs::remove_dir_all(&dir);\\n\\n        assert_eq!(read_back(&tagged), fragments.concat());\\n        let mss = MediaSourceStream::new(Box::new(std::io::Cursor::new(tagged)), Default::default());\\n        let mut reader = symphonia::default::formats::IsoMp4Reader::try_new(mss, &FormatOptions::default()).unwrap();\\n\",\"        assert!(is_fragmented(&path).unwrap());\\n        let _ = std::fs::remove_dir_all(&dir);\\n\\n        assert!(chunk_samples(&tagged).iter().all(|&n| n as usize <= MAX_CHUNK));\\n        assert_eq!(read_back(&tagged), fragments.concat());\\n        let mss = MediaSourceStream::new(Box::new(std::io::Cursor::new(tagged)), Default::default());\\n        let mut reader = symphonia::default::formats::IsoMp4Reader::try_new(mss, &FormatOptions::default()).unwrap();\\n\"],[\"src/images.rs\",\"    drawn: Instant,\\n}\\n\\n#[derive(Default)]\\nstruct TextureState {\\n    pass: u64,\\n    cache: HashMap<String, Texture>,\\n}\\n\\n/// Texture loader for `https://` images (and bundled previews). Unlike egui's default one it drops the\\n\",\"    drawn: Instant,\\n}\\n\\n#[derive(Clone, Debug, Eq, Hash, Ord, PartialEq, PartialOrd)]\\nstruct TextureKey {\\n    uri: String,\\n    size_hint: Option<SizeHint>,\\n}\\n\\nimpl TextureKey {\\n    fn new(uri: &str, size_hint: SizeHint) -> Self {\\n        Self { uri: uri.to_owned(), size_hint: uri.starts_with(FILE_COVER).then_some(size_hint) }\\n    }\\n}\\n\\n#[derive(Default)]\\nstruct TextureState {\\n    pass: u64,\\n    cache: HashMap<TextureKey, Texture>,\\n}\\n\\n/// Texture loader for `https://` images (and bundled previews). Unlike egui's default one it drops the\\n\"],[\"src/images.rs\",\"        {\\n            let mut state = self.state.lock().unwrap();\\n            let pass = state.pass;\\n            if let Some(t) = state.cache.get_mut(uri).filter(|t| t.options == options) {\\n                t.last_used = pass;\\n                t.drawn = Instant::now();\\n                return Ok(TexturePoll::Ready { texture: SizedTexture::new(t.handle.id(), t.size) });\\n\",\"        {\\n            let mut state = self.state.lock().unwrap();\\n            let pass = state.pass;\\n            let key = TextureKey::new(uri, size_hint);\\n            if let Some(t) = state.cache.get_mut(&key).filter(|t| t.options == options) {\\n                t.last_used = pass;\\n                t.drawn = Instant::now();\\n                return Ok(TexturePoll::Ready { texture: SizedTexture::new(t.handle.id(), t.size) });\\n\"],[\"src/images.rs\",\"        match ctx.try_load_image(uri, size_hint)? {\\n            ImagePoll::Pending { size } => Ok(TexturePoll::Pending { size }),\\n            ImagePoll::Ready { image } => {\\n                let size = image.source_size;\\n                let handle = ctx.load_texture(uri, image, options);\\n                let texture = SizedTexture::new(handle.id(), size);\\n\",\"        match ctx.try_load_image(uri, size_hint)? {\\n            ImagePoll::Pending { size } => Ok(TexturePoll::Pending { size }),\\n            ImagePoll::Ready { image } => {\\n                let image = if uri.starts_with(FILE_COVER) {\\n                    match downscaled_size(image.size, size_hint) {\\n                        Some(size) => Arc::new(downscale_cover(&image, size)),\\n                        None => image,\\n                    }\\n                } else {\\n                    image\\n                };\\n                let size = image.source_size;\\n                let handle = ctx.load_texture(uri, image, options);\\n                let texture = SizedTexture::new(handle.id(), size);\\n\"],[\"src/images.rs\",\"                }\\n                let mut state = self.state.lock().unwrap();\\n                let last_used = state.pass;\\n                state.cache.insert(uri.to_owned(), Texture { handle, options, size, last_used, drawn: Instant::now() });\\n                Ok(TexturePoll::Ready { texture })\\n            }\\n        }\\n    }\\n\\n    fn forget(&self, uri: &str) {\\n        self.state.lock().unwrap().cache.remove(uri);\\n    }\\n\\n    fn forget_all(&self) {\\n\",\"                }\\n                let mut state = self.state.lock().unwrap();\\n                let last_used = state.pass;\\n                state.cache.insert(TextureKey::new(uri, size_hint), Texture { handle, options, size, last_used, drawn: Instant::now() });\\n                Ok(TexturePoll::Ready { texture })\\n            }\\n        }\\n    }\\n\\n    fn forget(&self, uri: &str) {\\n        self.state.lock().unwrap().cache.retain(|key, _| key.uri != uri);\\n    }\\n\\n    fn forget_all(&self) {\\n\"],[\"src/images.rs\",\"            return;\\n        }\\n        // Oldest first; anything drawn in the last couple of frames stays.\\n        let mut old: Vec<(u64, String)> = state.cache.iter().filter(|(_, t)| t.last_used + 2 < pass_index).map(|(k, t)| (t.last_used, k.clone())).collect();\\n        old.sort_unstable();\\n        for (_, uri) in old {\\n            if total <= TEXTURE_BUDGET * 3 / 4 {\\n                break;\\n            }\\n            if let Some(t) = state.cache.remove(&uri) {\\n                total -= t.handle.byte_size();\\n            }\\n        }\\n\",\"            return;\\n        }\\n        // Oldest first; anything drawn in the last couple of frames stays.\\n        let mut old: Vec<(u64, TextureKey)> = state.cache.iter().filter(|(_, t)| t.last_used + 2 < pass_index).map(|(k, t)| (t.last_used, k.clone())).collect();\\n        old.sort_unstable();\\n        for (_, key) in old {\\n            if total <= TEXTURE_BUDGET * 3 / 4 {\\n                break;\\n            }\\n            if let Some(t) = state.cache.remove(&key) {\\n                total -= t.handle.byte_size();\\n            }\\n        }\\n\"],[\"src/images.rs\",\"        self.state.lock().unwrap().cache.values().map(|t| t.handle.byte_size()).sum()\\n    }\\n}\\n\",\"        self.state.lock().unwrap().cache.values().map(|t| t.handle.byte_size()).sum()\\n    }\\n}\\n\\n/// Return a smaller pixel size only when the hint actually shrinks the source image.\\nfn downscaled_size([width, height]: [usize; 2], hint: SizeHint) -> Option<[usize; 2]> {\\n    if width == 0 || height == 0 {\\n        return None;\\n    }\\n    let scale = match hint {\\n        SizeHint::Scale(scale) => scale.0.min(1.0),\\n        SizeHint::Width(w) => (w as f32 / width as f32).min(1.0),\\n        SizeHint::Height(h) => (h as f32 / height as f32).min(1.0),\\n        SizeHint::Size { width: w, height: h, .. } => (w as f32 / width as f32).min(h as f32 / height as f32).min(1.0),\\n    };\\n    if scale >= 1.0 {\\n        return None;\\n    }\\n    let size = [((width as f32 * scale).round() as usize).max(1), ((height as f32 * scale).round() as usize).max(1)];\\n    (size[0] < width || size[1] < height).then_some(size)\\n}\\n\\n/// Raster decoders don't necessarily honor `SizeHint`; keep song files' embedded covers\\n/// small when a row only asks to display a thumbnail.\\nfn downscale_cover(image: &egui::ColorImage, [new_width, new_height]: [usize; 2]) -> egui::ColorImage {\\n    let [width, height] = image.size;\\n    let rgba = image::RgbaImage::from_fn(width as u32, height as u32, |x, y| {\\n        image::Rgba(image.pixels[y as usize * width + x as usize].to_srgba_unmultiplied())\\n    });\\n    let resized = image::imageops::resize(&rgba, new_width as u32, new_height as u32, image::imageops::FilterType::Lanczos3);\\n    egui::ColorImage::new(\\n        [new_width, new_height],\\n        resized.pixels().map(|p| egui::Color32::from_rgba_unmultiplied(p[0], p[1], p[2], p[3])).collect(),\\n    )\\n}\\n\\n#[cfg(test)]\\nmod downscale_tests {\\n    use super::{downscale_cover, downscaled_size, Texture, TextureKey, TextureLoader, Textures, FILE_COVER};\\n    use egui::load::{ImageLoadResult, ImageLoader, ImagePoll, SizeHint, TexturePoll};\\n    use egui::{Color32, ColorImage, TextureOptions, Vec2};\\n    use std::sync::Arc;\\n    use std::time::Instant;\\n\\n    struct Covers(ColorImage);\\n\\n    impl ImageLoader for Covers {\\n        fn id(&self) -> &str { \\\"images::downscale_tests::Covers\\\" }\\n        fn load(&self, _ctx: &egui::Context, uri: &str, _hint: SizeHint) -> ImageLoadResult {\\n            if uri.starts_with(FILE_COVER) { Ok(ImagePoll::Ready { image: Arc::new(self.0.clone()) }) } else { Err(egui::load::LoadError::NotSupported) }\\n        }\\n        fn forget(&self, _uri: &str) {}\\n        fn forget_all(&self) {}\\n        fn byte_size(&self) -> usize { 0 }\\n    }\\n\\n    fn load_size(loader: &Textures, ctx: &egui::Context, uri: &str, hint: SizeHint) -> Vec2 {\\n        match TextureLoader::load(loader, ctx, uri, TextureOptions::LINEAR, hint).unwrap() {\\n            TexturePoll::Ready { texture } => texture.size,\\n            TexturePoll::Pending { .. } => panic!(\\\"test image should be ready\\\"),\\n        }\\n    }\\n\\n    #[test]\\n    fn small_song_cover_texture_does_not_shadow_larger_view() {\\n        let ctx = egui::Context::default();\\n        ctx.add_image_loader(Arc::new(Covers(ColorImage::filled([128, 128], Color32::WHITE))));\\n        let loader = Textures::default();\\n        let uri = format!(\\\"{FILE_COVER}track-id\\\");\\n\\n        assert_eq!(load_size(&loader, &ctx, &uri, SizeHint::Width(32)), Vec2::splat(32.0));\\n        assert_eq!(load_size(&loader, &ctx, &uri, SizeHint::Width(96)), Vec2::splat(96.0));\\n        assert_eq!(loader.state.lock().unwrap().cache.len(), 2);\\n    }\\n\\n    #[test]\\n    fn downscaling_never_upscales_or_resizes_when_target_is_large_enough() {\\n        assert_eq!(downscaled_size([128, 64], SizeHint::Width(32)), Some([32, 16]));\\n        assert_eq!(downscaled_size([128, 64], SizeHint::Width(128)), None);\\n        assert_eq!(downscaled_size([128, 64], SizeHint::Width(256)), None);\\n        let image = ColorImage::filled([128, 64], Color32::WHITE);\\n        assert_eq!(downscale_cover(&image, [32, 16]).size, [32, 16]);\\n        assert_eq!(image.size, [128, 64]);\\n    }\\n\\n    #[test]\\n    fn forget_removes_every_size_variant_for_only_that_uri() {\\n        let loader = Textures::default();\\n        let ctx = egui::Context::default();\\n        let mut state = loader.state.lock().unwrap();\\n        for (uri, hint) in [(\\\"song-cover://one\\\", SizeHint::Width(32)), (\\\"song-cover://one\\\", SizeHint::Width(96)), (\\\"song-cover://two\\\", SizeHint::Width(32))] {\\n            let key = TextureKey::new(uri, hint);\\n            let handle = ctx.load_texture(uri, ColorImage::filled([1, 1], Color32::WHITE), TextureOptions::LINEAR);\\n            state.cache.insert(key, Texture { handle, options: TextureOptions::LINEAR, size: Vec2::splat(1.0), last_used: 0, drawn: Instant::now() });\\n        }\\n        drop(state);\\n\\n        TextureLoader::forget(&loader, \\\"song-cover://one\\\");\\n\\n        let state = loader.state.lock().unwrap();\\n        assert_eq!(state.cache.len(), 1);\\n        assert!(state.cache.keys().all(|key| key.uri == \\\"song-cover://two\\\"));\\n    }\\n}\\n\"],[\"src/images.rs\",\"/// until it. It comes back from the disk cache when it's next shown.\\nconst BIG: usize = 1024 * 1024;\\nconst BIG_UNUSED: Duration = Duration::from_secs(30);\\n\\nstruct Texture {\\n    handle: TextureHandle,\\n    options: TextureOptions,\\n    size: Vec2,\\n    last_used: u64,\\n    /// When it was last drawn.\\n    drawn: Instant,\\n\",\"/// until it. It comes back from the disk cache when it's next shown.\\nconst BIG: usize = 1024 * 1024;\\nconst BIG_UNUSED: Duration = Duration::from_secs(30);\\n/// Small covers also become stale after a few minutes without being drawn.\\nconst UNUSED: Duration = Duration::from_secs(4 * 60);\\n\\nstruct Texture {\\n    handle: TextureHandle,\\n    options: TextureOptions,\\n    size: Vec2,\\n    bytes: usize,\\n    last_used: u64,\\n    /// When it was last drawn.\\n    drawn: Instant,\\n\"],[\"src/images.rs\",\"#[derive(Default)]\\nstruct TextureState {\\n    pass: u64,\\n    cache: HashMap<TextureKey, Texture>,\\n}\\n\\n/// Texture loader for `https://` images (and bundled previews). Unlike egui's default one it drops the\\n/// downloaded and decoded copies once the texture exists (only the GPU copy is\\n/// needed), and it keeps the textures under [`TEXTURE_BUDGET`] by evicting the ones\\n\",\"#[derive(Default)]\\nstruct TextureState {\\n    pass: u64,\\n    total_bytes: usize,\\n    cache: HashMap<TextureKey, Texture>,\\n}\\n\\n/// Run age-based cleanup once a second; ordinary passes only check the cached byte total.\\nconst TEXTURE_SWEEP_PASSES: u64 = 60;\\n\\n/// Texture loader for `https://` images (and bundled previews). Unlike egui's default one it drops the\\n/// downloaded and decoded copies once the texture exists (only the GPU copy is\\n/// needed), and it keeps the textures under [`TEXTURE_BUDGET`] by evicting the ones\\n\"],[\"src/images.rs\",\"                let size = image.source_size;\\n                let handle = ctx.load_texture(uri, image, options);\\n                let texture = SizedTexture::new(handle.id(), size);\\n                let loaders = ctx.loaders();\\n                for l in loaders.bytes.lock().iter() {\\n                    l.forget(uri);\\n\",\"                let size = image.source_size;\\n                let handle = ctx.load_texture(uri, image, options);\\n                let texture = SizedTexture::new(handle.id(), size);\\n                let bytes = handle.byte_size();\\n                let loaders = ctx.loaders();\\n                for l in loaders.bytes.lock().iter() {\\n                    l.forget(uri);\\n\"],[\"src/images.rs\",\"                }\\n                let mut state = self.state.lock().unwrap();\\n                let last_used = state.pass;\\n                state.cache.insert(TextureKey::new(uri, size_hint), Texture { handle, options, size, last_used, drawn: Instant::now() });\\n                Ok(TexturePoll::Ready { texture })\\n            }\\n        }\\n    }\\n\\n    fn forget(&self, uri: &str) {\\n        self.state.lock().unwrap().cache.retain(|key, _| key.uri != uri);\\n    }\\n\\n    fn forget_all(&self) {\\n        self.state.lock().unwrap().cache.clear();\\n    }\\n\\n    fn end_pass(&self, pass_index: u64) {\\n        let mut state = self.state.lock().unwrap();\\n        state.pass = pass_index;\\n        state.cache.retain(|_, t| t.handle.byte_size() < BIG || t.drawn.elapsed() < BIG_UNUSED);\\n        let mut total = state.cache.values().map(|t| t.handle.byte_size()).sum::<usize>();\\n        if total <= TEXTURE_BUDGET {\\n            return;\\n        }\\n        // Oldest first; anything drawn in the last couple of frames stays.\\n        let mut old: Vec<(u64, TextureKey)> = state.cache.iter().filter(|(_, t)| t.last_used + 2 < pass_index).map(|(k, t)| (t.last_used, k.clone())).collect();\\n        old.sort_unstable();\\n        for (_, key) in old {\\n            if total <= TEXTURE_BUDGET * 3 / 4 {\\n                break;\\n            }\\n            if let Some(t) = state.cache.remove(&key) {\\n                total -= t.handle.byte_size();\\n            }\\n        }\\n    }\\n\\n    fn byte_size(&self) -> usize {\\n        self.state.lock().unwrap().cache.values().map(|t| t.handle.byte_size()).sum()\\n    }\\n}\\n\\n\",\"                }\\n                let mut state = self.state.lock().unwrap();\\n                let last_used = state.pass;\\n                if let Some(previous) = state.cache.insert(TextureKey::new(uri, size_hint), Texture { handle, options, size, bytes, last_used, drawn: Instant::now() }) {\\n                    state.total_bytes -= previous.bytes;\\n                }\\n                state.total_bytes += bytes;\\n                Ok(TexturePoll::Ready { texture })\\n            }\\n        }\\n    }\\n\\n    fn forget(&self, uri: &str) {\\n        let mut state = self.state.lock().unwrap();\\n        let mut removed = 0;\\n        state.cache.retain(|key, t| {\\n            let keep = key.uri != uri;\\n            if !keep {\\n                removed += t.bytes;\\n            }\\n            keep\\n        });\\n        state.total_bytes -= removed;\\n    }\\n\\n    fn forget_all(&self) {\\n        let mut state = self.state.lock().unwrap();\\n        state.cache.clear();\\n        state.total_bytes = 0;\\n    }\\n\\n    fn end_pass(&self, pass_index: u64) {\\n        let mut state = self.state.lock().unwrap();\\n        state.pass = pass_index;\\n        if pass_index.is_multiple_of(TEXTURE_SWEEP_PASSES) {\\n            let mut removed = 0usize;\\n            state.cache.retain(|_, t| {\\n                let unused_for = t.drawn.elapsed();\\n                let keep = if t.bytes >= BIG { unused_for < BIG_UNUSED } else { unused_for < UNUSED };\\n                if !keep { removed += t.bytes; }\\n                keep\\n            });\\n            state.total_bytes -= removed;\\n        }\\n        if state.total_bytes <= TEXTURE_BUDGET {\\n            return;\\n        }\\n        // Oldest first; anything drawn in the last couple of frames stays.\\n        let mut old: Vec<(u64, TextureKey)> = state.cache.iter().filter(|(_, t)| t.last_used + 2 < pass_index).map(|(k, t)| (t.last_used, k.clone())).collect();\\n        old.sort_unstable();\\n        for (_, key) in old {\\n            if state.total_bytes <= TEXTURE_BUDGET * 3 / 4 {\\n                break;\\n            }\\n            if let Some(t) = state.cache.remove(&key) {\\n                state.total_bytes -= t.bytes;\\n            }\\n        }\\n    }\\n\\n    fn byte_size(&self) -> usize {\\n        self.state.lock().unwrap().total_bytes\\n    }\\n}\\n\\n#[cfg(test)]\\nmod cache_tests {\\n    use super::{BIG, TEXTURE_BUDGET, Texture, TextureKey, TextureLoader, Textures};\\n    use egui::load::SizeHint;\\n    use egui::{Color32, ColorImage, TextureOptions};\\n    use std::time::Instant;\\n\\n    fn key(name: &str) -> TextureKey {\\n        TextureKey::new(name, SizeHint::default())\\n    }\\n\\n    fn insert(textures: &Textures, ctx: &egui::Context, name: &str, bytes: usize, last_used: u64) {\\n        let handle = ctx.load_texture(name, ColorImage::filled([1, 1], Color32::WHITE), TextureOptions::LINEAR);\\n        let size = egui::Vec2::splat(1.0);\\n        let mut state = textures.state.lock().unwrap();\\n        state.total_bytes += bytes;\\n        state.cache.insert(key(name), Texture { handle, options: TextureOptions::LINEAR, size, bytes, last_used, drawn: Instant::now() - super::BIG_UNUSED - std::time::Duration::from_secs(1) });\\n    }\\n\\n    #[test]\\n    fn byte_total_tracks_forget_and_eviction() {\\n        let ctx = egui::Context::default();\\n        let textures = Textures::default();\\n        insert(&textures, &ctx, \\\"first\\\", BIG, 0);\\n        insert(&textures, &ctx, \\\"second\\\", BIG, 0);\\n        assert_eq!(TextureLoader::byte_size(&textures), BIG * 2);\\n        TextureLoader::forget(&textures, \\\"first\\\");\\n        assert_eq!(TextureLoader::byte_size(&textures), BIG);\\n        TextureLoader::forget_all(&textures);\\n        assert_eq!(TextureLoader::byte_size(&textures), 0);\\n\\n        insert(&textures, &ctx, \\\"old-a\\\", TEXTURE_BUDGET / 2, 0);\\n        insert(&textures, &ctx, \\\"old-b\\\", TEXTURE_BUDGET / 2, 1);\\n        insert(&textures, &ctx, \\\"current\\\", TEXTURE_BUDGET / 4, 99);\\n        TextureLoader::end_pass(&textures, 100);\\n        assert!(TextureLoader::byte_size(&textures) <= TEXTURE_BUDGET * 3 / 4);\\n        assert!(textures.state.lock().unwrap().cache.contains_key(&key(\\\"current\\\")));\\n    }\\n\\n    #[test]\\n    fn periodic_sweep_evicts_stale_small_textures_and_tracks_bytes() {\\n        let ctx = egui::Context::default();\\n        let textures = Textures::default();\\n        insert(&textures, &ctx, \\\"stale-small\\\", 32 * 32 * 4, 0);\\n        insert(&textures, &ctx, \\\"recent-small\\\", 32 * 32 * 4, 59);\\n        textures.state.lock().unwrap().cache.get_mut(&key(\\\"stale-small\\\")).unwrap().drawn =\\n            Instant::now() - super::UNUSED - std::time::Duration::from_secs(1);\\n        let expected = 2 * 32 * 32 * 4;\\n        assert_eq!(TextureLoader::byte_size(&textures), expected);\\n\\n        TextureLoader::end_pass(&textures, super::TEXTURE_SWEEP_PASSES);\\n\\n        assert!(!textures.state.lock().unwrap().cache.contains_key(&key(\\\"stale-small\\\")));\\n        assert!(textures.state.lock().unwrap().cache.contains_key(&key(\\\"recent-small\\\")));\\n        assert_eq!(TextureLoader::byte_size(&textures), 32 * 32 * 4);\\n    }\\n\\n    #[test]\\n    #[ignore = \\\"manual release-mode performance baseline\\\"]\\n    fn end_pass_large_cache_baseline() {\\n        use std::hint::black_box;\\n        use std::time::Instant;\\n\\n        let ctx = egui::Context::default();\\n        let textures = Textures::default();\\n        for i in 0..10_000 {\\n            insert(&textures, &ctx, &format!(\\\"texture-{i}\\\"), 4, 0);\\n        }\\n        let start = Instant::now();\\n        for pass in 1..=1_000 {\\n            // Avoid periodic sweeps and budget eviction to isolate the within-budget path.\\n            TextureLoader::end_pass(&textures, pass * 60 + 1);\\n            black_box(TextureLoader::byte_size(&textures));\\n        }\\n        let cached = start.elapsed();\\n        let start = Instant::now();\\n        for _ in 0..1_000 {\\n            let state = textures.state.lock().unwrap();\\n            let total = state.cache.values().map(|t| {\\n                black_box(t.drawn.elapsed() < super::BIG_UNUSED);\\n                black_box(t.handle.byte_size())\\n            }).sum::<usize>();\\n            black_box(total);\\n        }\\n        eprintln!(\\\"images::end_pass cache=10k passes=1k: cached={cached:?}, legacy full scan={:?}\\\", start.elapsed());\\n    }\\n}\\n\\n\"],[\"src/images.rs\",\"        for (uri, hint) in [(\\\"song-cover://one\\\", SizeHint::Width(32)), (\\\"song-cover://one\\\", SizeHint::Width(96)), (\\\"song-cover://two\\\", SizeHint::Width(32))] {\\n            let key = TextureKey::new(uri, hint);\\n            let handle = ctx.load_texture(uri, ColorImage::filled([1, 1], Color32::WHITE), TextureOptions::LINEAR);\\n            state.cache.insert(key, Texture { handle, options: TextureOptions::LINEAR, size: Vec2::splat(1.0), last_used: 0, drawn: Instant::now() });\\n        }\\n        drop(state);\\n\\n\",\"        for (uri, hint) in [(\\\"song-cover://one\\\", SizeHint::Width(32)), (\\\"song-cover://one\\\", SizeHint::Width(96)), (\\\"song-cover://two\\\", SizeHint::Width(32))] {\\n            let key = TextureKey::new(uri, hint);\\n            let handle = ctx.load_texture(uri, ColorImage::filled([1, 1], Color32::WHITE), TextureOptions::LINEAR);\\n            state.total_bytes += 4;\\n            state.cache.insert(key, Texture { handle, options: TextureOptions::LINEAR, size: Vec2::splat(1.0), bytes: 4, last_used: 0, drawn: Instant::now() });\\n        }\\n        drop(state);\\n\\n\"],[\"src/images.rs\",\"        let state = loader.state.lock().unwrap();\\n        assert_eq!(state.cache.len(), 1);\\n        assert!(state.cache.keys().all(|key| key.uri == \\\"song-cover://two\\\"));\\n    }\\n}\\n\",\"        let state = loader.state.lock().unwrap();\\n        assert_eq!(state.cache.len(), 1);\\n        assert!(state.cache.keys().all(|key| key.uri == \\\"song-cover://two\\\"));\\n        assert_eq!(state.total_bytes, 4);\\n    }\\n}\\n\"],[\"src/ytm.rs\",\"            Some((list_item(r)?, r[\\\"playlistItemData\\\"][\\\"playlistSetVideoId\\\"].as_str().map(str::to_owned)))\\n\",\"            // Upstream #713: omit unavailable remote tracks.\\n            if r[\\\"musicItemRendererDisplayPolicy\\\"].as_str() == Some(\\\"MUSIC_ITEM_RENDERER_DISPLAY_POLICY_GREY_OUT\\\") { return None; }\\n            Some((list_item(r)?, r[\\\"playlistItemData\\\"][\\\"playlistSetVideoId\\\"].as_str().map(str::to_owned)))\\n\"],[\"src/cache.rs\",\"    \\\"translations\\\",\\n\",\"    \\\"translations\\\",\\n    \\\"lyrics_cache\\\",\\n\"],[\"src/lyrics.rs\",\"    recent: std::sync::Mutex<std::collections::VecDeque<(String, LyricsSet)>>,\\n\",\"    recent: std::sync::Mutex<std::collections::VecDeque<(String, LyricsSet)>>,\\n    disk_dir: PathBuf,\\n\"],[\"src/lyrics.rs\",\"            recent: Default::default(),\\n\",\"            recent: Default::default(),\\n            disk_dir: data_dir.join(\\\"lyrics_cache\\\"),\\n\"],[\"src/lyrics.rs\",\"        let (stream, unison, youtube) = tokio::join!(self.fetch_stream(q), self.fetch_unison(q), youtube);\\n\",\"        let disk_path = mha_lyrics_path(&self.disk_dir, q.video_id);\\n        if let Some(path) = disk_path.clone() {\\n            if let Ok(Some(set)) = tokio::task::spawn_blocking(move || mha_read_lyrics(&path)).await {\\n                let mut recent = self.recent.lock().unwrap();\\n                if recent.len() >= RECENT { recent.pop_front(); }\\n                recent.push_back((q.video_id.to_owned(), set.clone()));\\n                return Ok(set);\\n            }\\n        }\\n        let (stream, unison, youtube) = tokio::join!(self.fetch_stream(q), self.fetch_unison(q), youtube);\\n\"],[\"src/lyrics.rs\",\"        let set = LyricsSet { sources };\\n        let mut recent = self.recent.lock().unwrap();\\n\",\"        let set = LyricsSet { sources };\\n        if set.sources.iter().any(usable) {\\n            if let Some(path) = disk_path {\\n                let keep = set.clone();\\n                tokio::task::spawn_blocking(move || mha_write_lyrics(&path, &keep));\\n            }\\n        }\\n        let mut recent = self.recent.lock().unwrap();\\n\"],[\"src/lyrics.rs\",\"const RECENT: usize = 8;\\n\",\"const RECENT: usize = 8;\\n\\n// Positive-only, private, bounded cache. Downloaded lyrics are independent.\\nconst MHA_LYRICS_MAX_ENTRY: u64 = 1024 * 1024;\\nconst MHA_LYRICS_MAX_BYTES: u64 = 128 * 1024 * 1024;\\nconst MHA_LYRICS_TTL: Duration = Duration::from_secs(14 * 24 * 3600);\\nstatic MHA_LYRICS_WRITES: std::sync::Mutex<()> = std::sync::Mutex::new(());\\nstatic MHA_LYRICS_SEQ: std::sync::atomic::AtomicU64 = std::sync::atomic::AtomicU64::new(0);\\n\\nfn mha_lyrics_path(dir: &Path, id: &str) -> Option<PathBuf> {\\n    if id.len() != 11 || !id.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'-' || b == b'_') { return None; }\\n    Some(dir.join(format!(\\\"{id}.json\\\")))\\n}\\nfn mha_read_lyrics(path: &Path) -> Option<LyricsSet> {\\n    let m = std::fs::metadata(path).ok()?;\\n    if !m.is_file() || m.len() > MHA_LYRICS_MAX_ENTRY || m.modified().ok()?.elapsed().ok()? > MHA_LYRICS_TTL { return None; }\\n    let set: LyricsSet = serde_json::from_slice(&std::fs::read(path).ok()?).ok()?;\\n    set.sources.iter().any(usable).then_some(set)\\n}\\nfn mha_write_lyrics(path: &Path, set: &LyricsSet) {\\n    let Ok(bytes) = serde_json::to_vec(set) else { return };\\n    if bytes.len() as u64 > MHA_LYRICS_MAX_ENTRY || !set.sources.iter().any(usable) { return; }\\n    let Ok(_guard) = MHA_LYRICS_WRITES.lock() else { return };\\n    let Some(dir) = path.parent() else { return };\\n    if std::fs::create_dir_all(dir).is_err() { return; }\\n    let sequence = MHA_LYRICS_SEQ.fetch_add(1, std::sync::atomic::Ordering::Relaxed);\\n    let temp = path.with_extension(format!(\\\"tmp-{}-{sequence}\\\", std::process::id()));\\n    if std::fs::write(&temp, bytes).is_err() || std::fs::rename(&temp, path).is_err() {\\n        let _ = std::fs::remove_file(&temp); return;\\n    }\\n    if sequence % 32 != 0 { return; }\\n    let Ok(entries) = std::fs::read_dir(dir) else { return };\\n    let mut files: Vec<_> = entries.flatten().filter_map(|e| {\\n        let p = e.path();\\n        if p.extension().and_then(|x| x.to_str()) != Some(\\\"json\\\") { return None; }\\n        let m = e.metadata().ok()?;\\n        if !m.is_file() { return None; }\\n        Some((m.modified().ok()?, m.len(), p))\\n    }).collect();\\n    files.sort_by_key(|x| std::cmp::Reverse(x.0));\\n    let mut bytes = 0u64;\\n    for (i, (modified, len, file)) in files.into_iter().enumerate() {\\n        bytes = bytes.saturating_add(len);\\n        if i >= 4096 || bytes > MHA_LYRICS_MAX_BYTES || modified.elapsed().is_ok_and(|age| age > MHA_LYRICS_TTL) {\\n            let _ = std::fs::remove_file(file);\\n        }\\n    }\\n}\\n#[cfg(test)]\\nmod mha_disk_lyrics_tests {\\n    use super::*;\\n    #[test]\\n    fn cache_keys_are_safe_and_corrupt_entries_are_ignored() {\\n        let dir = std::env::temp_dir().join(format!(\\\"mha-lyrics-test-{}\\\", std::process::id()));\\n        let _ = std::fs::create_dir_all(&dir);\\n        assert!(mha_lyrics_path(&dir, \\\"../bad/path\\\").is_none());\\n        let path = mha_lyrics_path(&dir, \\\"abcDEF_123-\\\").unwrap();\\n        std::fs::write(&path, b\\\"corrupt\\\").unwrap();\\n        assert!(mha_read_lyrics(&path).is_none());\\n        let _ = std::fs::remove_dir_all(&dir);\\n    }\\n}\\n\\n\"]]"):
    _mha_file = root / _mha_path
    _mha_file.write_text(change(_mha_file.read_text(), _mha_before, _mha_after))

cargo = root / "Cargo.toml"
s = cargo.read_text()
s = change(s, 'edition = "2024"\n', 'edition = "2024"\nautobins = false\n')
s = change(s, '[dependencies]\n', '[lib]\npath = "src/main.rs"\ncrate-type = ["cdylib"]\n\n[dependencies]\n')
s = change(s, '"persistence", "wayland", "x11"]', '"persistence", "android-native-activity"]')
# eframe 0.37 requires GameActivity for AccessKit on Android; retain NativeActivity.
s = change(s, '"clipboard", "accesskit", "persistence"', '"clipboard", "persistence"')
s += """
[target.'cfg(target_os = "android")'.dependencies]
winit = { version = "0.30", default-features = false, features = ["android-native-activity"] }
android_logger = "0.15"
# Android has no pre-generated bindings in rquickjs-sys 0.14.0.
rquickjs = { version = "0.14.0", features = ["bindgen"] }
openssl = { version = "0.10", features = ["vendored"] }

[package.metadata.android]
package = "com.hacktex.ytmrs.port"
apk_name = "ytm-rs-android-port"
build_targets = ["aarch64-linux-android"]
resources = "android-res"

[package.metadata.android.sdk]
min_sdk_version = 26
target_sdk_version = 35

[[package.metadata.android.uses_permission]]
name = "android.permission.INTERNET"

[package.metadata.android.application]
label = "YTM Rust"
icon = "@mipmap/ic_launcher"
theme = "@android:style/Theme.DeviceDefault.NoActionBar"
"""
# Desktop tray-icon depends on muda, which has no Android platform backend.
s = change(s, 'tray-icon = "0.26.1"\n', '')
s += '\n[target.\'cfg(not(target_os = "android"))\'.dependencies]\ntray-icon = "0.26.1"\n'
# rfd's desktop file picker has no Android backend.
s = change(s, 'rfd = "0.17.2"\n', '')
s += '\n[target.\'cfg(any(target_os = "windows", target_os = "linux", target_os = "macos"))\'.dependencies]\nrfd = "0.17.2"\n'
cargo.write_text(s)
main = root / "src/main.rs"
s = main.read_text()
s = change(s, 'fn main() -> eframe::Result {', '''static ANDROID_DATA_DIR: OnceLock<std::path::PathBuf> = OnceLock::new();

#[cfg(target_os = "android")]
#[unsafe(no_mangle)]
fn android_main(app: winit::platform::android::activity::AndroidApp) {
    android_logger::init_once(android_logger::Config::default().with_max_level(log::LevelFilter::Info));
    let Some(path) = app.internal_data_path() else {
        log::error!("Android private data directory unavailable");
        return;
    };
    let _ = ANDROID_DATA_DIR.set(path);
    if let Err(err) = run_android(app) {
        log::error!("YTM upstream Android startup: {err}");
    }
}

#[cfg(target_os = "android")]
fn run_android(app: winit::platform::android::activity::AndroidApp) -> eframe::Result {''')
# Keep the actual upstream UI, theme, backend, and audio creation in this function.
# Desktop process hand-off is not part of Android lifecycle.
start = s.index("    // The updater's helper")
end = s.index("    stream::init_dev_hooks();", start)
s = s[:start] + s[end:]
s = change(s, 'let background = std::env::var_os("YTM_BACKGROUND").is_some();', 'let background = false;')
s = change(s, '.with_inner_size(DEFAULT_SIZE)\n        .with_min_inner_size(MIN_SIZE)', '.with_inner_size([400.0, 760.0])')
s = change(s, 'let options = eframe::NativeOptions {\n        viewport,', 'let options = eframe::NativeOptions {\n        android_app: Some(app),\n        viewport,')
s = change(s, 'pub fn data_dir() -> std::path::PathBuf {\n', 'pub fn data_dir() -> std::path::PathBuf {\n    if let Some(dir) = ANDROID_DATA_DIR.get() { return dir.clone(); }\n')
# Avoid launching desktop executable processes on renderer failure.
start = s.index("    if let Err(error) = &run {")
end = s.index("\n    run\n}", start)
s = s[:start] + s[end:]
s = change(s, 'mod tray;', '#[cfg(not(target_os = "android"))]\nmod tray;\n#[cfg(target_os = "android")]\n#[path = "android_tray.rs"]\nmod tray;')
main.write_text(s)
# Android does not have a desktop tray. Return an explicit unsupported error
# so upstream never hides its window behind a nonexistent icon.
(root / "src/android_tray.rs").write_text("""//! Android platform adapter: desktop notification-area icons do not exist.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Cmd { Click, Toggle, PlayPause, Next, Prev, Recognize, Quit }
#[derive(Debug)]
pub struct Unsupported(pub String);
impl std::fmt::Display for Unsupported {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str(&self.0)
    }
}
impl std::error::Error for Unsupported {}
pub struct Tray;
impl Tray {
    pub fn new(_icon: &crate::appicon::Variant, _wake: impl Fn() + Send + Sync + Clone + 'static) -> anyhow::Result<Self> {
        Err(Unsupported("Desktop tray is unavailable on Android; native media controls are not implemented yet.".to_owned()).into())
    }
    pub fn set_shown(&mut self, _shown: bool) {}
    pub fn set_now(&mut self, _song: Option<(&str, &str)>, _playing: bool) {}
}
pub fn take() -> Vec<Cmd> { Vec::new() }
pub fn double_click_time() -> std::time::Duration { std::time::Duration::from_millis(500) }
""")
ui = root / "src/ui/mod.rs"
s = ui.read_text()
s = change(s, 'close_to_tray: get("close_to_tray").is_some_and(|v| v == "1"),', 'close_to_tray: !cfg!(target_os = "android") && get("close_to_tray").is_some_and(|v| v == "1"),')
ui.write_text(s)
pages = root / "src/ui/pages.rs"
s = pages.read_text()
s = change(s, 'toggle(ui, &mut app.close_to_tray, tr!("settings-close-to-tray"));', 'ui.add_enabled_ui(!cfg!(target_os = "android"), |ui| { toggle(ui, &mut app.close_to_tray, tr!("settings-close-to-tray")); });')
pages.write_text(s)
# Keep the original library/download UI. Android uses private app storage until
# a Storage Access Framework bridge is implemented. Explicitly disable only the
# unavailable file-picker actions; never pretend that a file was selected.
account = root / "src/ui/account.rs"
s = account.read_text()
s = change(s, '    pub(super) fn pick_uploads(&self, ctx: &egui::Context) {', '    #[cfg(not(target_os = "android"))]\n    pub(super) fn pick_uploads(&self, ctx: &egui::Context) {')
s = change(s, '    pub(super) fn pick_cover(&self, ctx: &egui::Context, playlist: String) {', '    #[cfg(not(target_os = "android"))]\n    pub(super) fn pick_cover(&self, ctx: &egui::Context, playlist: String) {')
account.write_text(s)
downloads = root / "src/downloads.rs"
s = downloads.read_text()
s = change(s, 'pub fn default_folder() -> PathBuf {', '#[cfg(target_os = "android")]\npub fn default_folder() -> PathBuf { crate::data_dir().join("music") }\n\n#[cfg(not(target_os = "android"))]\npub fn default_folder() -> PathBuf {')
s = change(s, 'pub fn pick_folder(ctx: &egui::Context) {', '#[cfg(not(target_os = "android"))]\npub fn pick_folder(ctx: &egui::Context) {')
s = change(s, 'st.folder = if folder.is_empty() { default_folder() } else { PathBuf::from(folder) };', 'st.folder = if cfg!(target_os = "android") || folder.is_empty() { default_folder() } else { PathBuf::from(folder) };')
# Prevent desktop xdg-open subprocess calls on Android.
s = s.replace('#[cfg(all(unix, not(target_os = "macos")))]', '#[cfg(all(unix, not(any(target_os = "macos", target_os = "android"))))]')
downloads.write_text(s)
pages = root / "src/ui/pages.rs"
s = pages.read_text()
s = change(s, '                if pill(ui, crate::tr!("nav-upload-music"), Some(icon::UPLOAD), true).clicked() {', '                #[cfg(target_os = "android")]\n                ui.label("Android: file import not available yet");\n                #[cfg(not(target_os = "android"))]\n                if pill(ui, crate::tr!("nav-upload-music"), Some(icon::UPLOAD), true).clicked() {')
s = change(s, '            if pill(ui, tr!("settings-change"), None, false).clicked() {\n                crate::downloads::pick_folder(ui.ctx());', '            #[cfg(target_os = "android")]\n            ui.label("Android: private app storage");\n            #[cfg(not(target_os = "android"))]\n            if pill(ui, tr!("settings-change"), None, false).clicked() {\n                crate::downloads::pick_folder(ui.ctx());')
s = change(s, '            if pill(ui, tr!("settings-open"), Some(icon::FOLDER_OPEN), false).clicked() {\n                crate::downloads::open_folder();', '            #[cfg(not(target_os = "android"))]\n            if pill(ui, tr!("settings-open"), Some(icon::FOLDER_OPEN), false).clicked() {\n                crate::downloads::open_folder();')
s = change(s, '                if pill(ui, crate::tr!("nav-open-folder"), Some(icon::FOLDER_OPEN), false).clicked() {\n                    crate::downloads::open_folder();', '                #[cfg(not(target_os = "android"))]\n                if pill(ui, crate::tr!("nav-open-folder"), Some(icon::FOLDER_OPEN), false).clicked() {\n                    crate::downloads::open_folder();')
pages.write_text(s)
dialogs = root / "src/ui/dialogs.rs"
s = dialogs.read_text()
s = change(s, '                            Some(CoverPick::Change) => self.pick_cover(ui.ctx(), id.clone()),', '                            Some(CoverPick::Change) => {\n                                #[cfg(not(target_os = "android"))]\n                                self.pick_cover(ui.ctx(), id.clone());\n                                #[cfg(target_os = "android")]\n                                self.toast("Android: image picker not available yet".to_owned());\n                            },')
dialogs.write_text(s)
# A new Android resource only; existing upstream UI assets remain intact.
import shutil
icon = Path(__file__).resolve().parent.parent / "res/mipmap-anydpi/ic_launcher.xml"
dest = root / "android-res/mipmap-anydpi/ic_launcher.xml"
dest.parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile(icon, dest)
print("Prepared complete upstream Android target. Desktop integration adapters are still required.")

# Mobile presentation only, 2026-11-29.
MOBILE_SHELL = "\n// Android-only compact chrome. Original pages, artwork and playback state are reused.\n#[cfg(target_os = \"android\")]\nfn mobile_hit(ui: &Ui, rect: Rect, id: &str, glyph: char, active: bool) -> bool {\n    let hit = ui.interact(rect, ui.scope_id().with(id), Sense::click());\n    let color = if active { theme::text() } else { theme::text_dim() };\n    if active || hit.is_pointer_button_down_on() {\n        ui.painter().rect_filled(rect.shrink(3.0), 12.0, theme::glass(0.12));\n    }\n    icon_at(ui, rect.center(), glyph, 20.0, color);\n    hit.clicked()\n}\n#[cfg(target_os = \"android\")]\npub fn mobile_nav(app: &mut App, ui: &mut Ui) {\n    let r = ui.max_rect();\n    let w = r.width() / 5.0;\n    let items = [\n        (icon::HOUSE, crate::tr!(\"settings-home\"), Page::Home, app.page == Page::Home),\n        (icon::COMPASS, crate::tr!(\"nav-explore\"), Page::Explore, matches!(app.page, Page::Explore | Page::Mood(_))),\n        (icon::LIBRARY, crate::tr!(\"nav-library\"), Page::Library(LibTab::Playlists), matches!(app.page, Page::Library(_))),\n        (icon::USERS, crate::tr!(\"nav-listen-together\"), Page::Jam, app.page == Page::Jam),\n        (icon::SETTINGS, crate::tr!(\"settings-title\"), Page::Settings, app.settings_open),\n    ];\n    for (i,(glyph,label,page,selected)) in items.into_iter().enumerate() {\n        let cell = Rect::from_min_size(pos2(r.left() + i as f32*w,r.top()),vec2(w,54.0));\n        let active = selected && (!app.settings_open || i == 4);\n        let hit = ui.interact(cell, ui.scope_id().with((\"mobile-nav\",i)), Sense::click());\n        if active { ui.painter().rect_filled(cell.shrink2(vec2(3.0,3.0)),12.0,theme::glass(0.15)); }\n        let color = if active { theme::text() } else { theme::text_dim() };\n        icon_at(ui,pos2(cell.center().x,cell.top()+17.0),glyph,20.0,color);\n        let label = if i == 3 && app.locale.hl.starts_with(\"es\") { \"Juntos\" } else if i == 3 { \"Together\" } else { label };\n        let text = widgets::galley(ui,label,theme::regular(10.0),color,(w-5.0).max(10.0));\n        ui.painter().galley(pos2(cell.center().x-text.size().x/2.0,cell.top()+31.0),text,color);\n        if hit.clicked() { app.actions.push(Action::Go(page)); }\n    }\n}\n#[cfg(target_os = \"android\")]\npub fn mobile_top(app: &mut App, ui: &mut Ui) {\n    let w=ui.available_width().max(120.0);\n    let (r,_) = ui.allocate_exact_size(vec2(w,46.0),Sense::hover());\n    let back=Rect::from_min_size(r.min,vec2(38.0,44.0));\n    if mobile_hit(ui,back,\"mobile-back\",icon::CHEVRON_LEFT,false) { app.nav_back(ui.ctx()); }\n    let account=Rect::from_min_size(pos2(r.right()-40.0,r.top()),vec2(40.0,44.0));\n    let resp=ui.interact(account,ui.scope_id().with(\"mobile-account\"),Sense::click());\n    account_button(app,ui,account.shrink(4.0),resp,15.0);\n    let search=Rect::from_min_max(pos2(back.right()+4.0,r.top()+2.0),pos2(account.left()-4.0,r.bottom()-2.0));\n    let submit=Rect::from_min_size(pos2(search.right()-40.0,search.top()),vec2(40.0,search.height()));\n    let editrect=Rect::from_min_max(search.min,pos2(submit.left()-2.0,search.bottom()));\n    let edit=ui.put(editrect,egui::TextEdit::singleline(&mut app.search_text).hint_text(crate::tr!(\"nav-search-music\")).desired_width(editrect.width()));\n    if std::mem::take(&mut app.search_refocus) { edit.request_focus(); }\n    app.search_focused=edit.has_focus();\n    app.search_rect=Some(editrect);\n    if edit.changed() { app.suggest_sel=None; app.suggest_due=Some(ui.input(|i| i.time)+0.22); }\n    let send=mobile_hit(ui,submit,\"mobile-submit\",icon::SEARCH,false);\n    if send || (edit.lost_focus() && ui.input(|i|i.key_pressed(egui::Key::Enter))) {\n        let q=app.search_text.trim().to_owned();\n        if !q.is_empty() {\n            if let Some(link)=link::parse(&q) {app.actions.push(Action::OpenLink(link,false));}\n            else {app.actions.push(Action::Go(Page::Search(q)));}\n            app.suggestions=Default::default();app.suggest_sel=None;\n            app.search_focused=false;edit.surrender_focus();\n        }\n    }\n}\n#[cfg(target_os = \"android\")]\npub fn mobile_player(app: &mut App, ui: &mut Ui) {\n    let r=ui.max_rect();\n    let track=app.current().cloned();\n    let total=app.audio.status.duration().map(|d|d.as_secs_f32()).or(track.as_ref().and_then(|t|t.duration).map(|d|d as f32)).unwrap_or(0.0);\n    let pos=app.seek_drag.unwrap_or(app.audio.status.position_smooth().as_secs_f32()).clamp(0.0,total.max(0.0));\n    let seek=Rect::from_min_size(r.min,vec2(r.width(),14.0));\n    let hit=ui.interact(seek,ui.scope_id().with(\"mobile-seek\"),Sense::click_and_drag());\n    let line=Rect::from_min_size(pos2(r.left(),r.top()+5.0),vec2(r.width(),3.0));\n    ui.painter().rect_filled(line,2.0,theme::glass(0.22));\n    if total>0.0 {\n        let fill=Rect::from_min_size(line.min,vec2(line.width()*pos/total,line.height()));\n        ui.painter().rect_filled(fill,2.0,app.accent_color());\n        if (hit.clicked()||hit.dragged()||hit.drag_stopped()) && let Some(p)=hit.interact_pointer_pos() {\n            let at=((p.x-seek.left())/seek.width()).clamp(0.0,1.0)*total;\n            if hit.dragged() {app.seek_drag=Some(at);}\n            else {app.seek_drag=None;app.actions.push(Action::Seek(at));}\n        }\n        if hit.drag_stopped() && let Some(at)=app.seek_drag.take(){app.actions.push(Action::Seek(at));}\n    }\n    let y=r.top()+15.0;\n    let art=Rect::from_min_size(pos2(r.left()+8.0,y+5.0),vec2(45.0,45.0));\n    let control=36.0_f32.min((r.width()*0.10).max(27.0));\n    let text_right=r.right()-4.0-4.0*control;\n    if let Some(t)=&track {widgets::paint_cover(ui,art,&t.thumbs,6.0,1.0);}\n    let info=Rect::from_min_max(pos2(r.left()+4.0,y),pos2(text_right,y+56.0));\n    if ui.interact(info,ui.scope_id().with(\"mobile-now-playing\"),Sense::click()).clicked() && track.is_some() {app.actions.push(Action::OpenNowPlaying(!app.np_open));}\n    let x=art.right()+8.0;\n    let width=(text_right-x-4.0).max(1.0);\n    let (title,artist)=track.as_ref().map(|t|(t.title.as_str(),t.artist_line())).unwrap_or((crate::tr!(\"player-nothing-playing\"),String::new()));\n    widgets::text_at_elided(ui,pos2(x,y+8.0),title,theme::semibold(13.0),theme::text(),width);\n    widgets::text_at_elided(ui,pos2(x,y+28.0),&artist,theme::regular(11.0),theme::text_dim(),width);\n    let btn=|i:usize|Rect::from_min_size(pos2(text_right+i as f32*control,y+3.0),vec2(control,49.0));\n    if mobile_hit(ui,btn(0),\"mobile-prev\",icon::SKIP_BACK,false){app.prev();}\n    let play=btn(1);\n    if ui.interact(play,ui.scope_id().with(\"mobile-play\"),Sense::click()).clicked(){app.toggle();}\n    let c=play.center();let color=theme::text();\n    if app.playing(){for dx in [-4.0,4.0]{ui.painter().rect_filled(Rect::from_center_size(c+vec2(dx,0.0),vec2(4.0,16.0)),1.0,color);}}\n    else{ui.painter().add(egui::Shape::convex_polygon(vec![c+vec2(-6.0,-9.0),c+vec2(9.0,0.0),c+vec2(-6.0,9.0)],color,egui::Stroke::NONE));}\n    if mobile_hit(ui,btn(2),\"mobile-next\",icon::SKIP_FORWARD,false){app.next();}\n    if mobile_hit(ui,btn(3),\"mobile-queue\",icon::LIST_MUSIC,app.queue_open){app.toggle_queue();}\n}\n"

# Mobile UI pass: keep upstream playback, requests, persistence and themes.
if True:
    mod = root / "src/ui/mod.rs"
    s = mod.read_text()
    s = change(s, '    fn bar_height(&self) -> f32 {\n', '    fn bar_height(&self) -> f32 {\n        if cfg!(target_os = "android") { return 76.0; }\n')
    s = change(s, '        self.request_lyric_extras();', '        if cfg!(target_os = "android") { self.show_roman = false; self.show_trans = false; self.lyrics_full_rate = false; }\n        else { self.request_lyric_extras(); }')
    for key in ("show_roman","show_trans","lyrics_full_rate"):
        before = next(l for l in s.splitlines() if l.strip().startswith(key + ': get('))
        s = change(s, before, before.replace(': get(', ': !cfg!(target_os = "android") && get('))
    s = change(s, '        if !self.fullscreen {\n            let pages = theme::set_mode(&ctx, bar_light);', '''        #[cfg(target_os = "android")]
        if !self.fullscreen && !self.np_open && !covered {
            egui::Panel::bottom("mobile-navigation").resizable(false).exact_size(68.0)
                .frame(egui::Frame::new().fill(theme::panel(0.93)))
                .show_separator_line(false).show(ui, |ui| shell::mobile_nav(self, ui));
        }
        if !self.fullscreen {
            let pages = theme::set_mode(&ctx, bar_light);''')
    s = change(s, 'let floating = look.chrome.player_bar == crate::preset::PlayerBar::Floating;', 'let floating = !cfg!(target_os = "android") && look.chrome.player_bar == crate::preset::PlayerBar::Floating;')
    s = change(s, '            use crate::preset::SidebarStyle;', '            let mut side_w = 0.0;\n            if !cfg!(target_os = "android") {\n            use crate::preset::SidebarStyle;')
    s = change(s, '            let side_w = full_side -', '            side_w = full_side -')
    s = change(s, '            let q = theme::anim_bool(&ctx, "queue-drawer"', '            }\n            let q = theme::anim_bool(&ctx, "queue-drawer"')
    s = change(s, 'let w = shell::queue_w(self, (screen.width() - 40.0).min(shell::QUEUE_W.1));', 'let w = if cfg!(target_os = "android") { screen.width() } else { shell::queue_w(self, (screen.width() - 40.0).min(shell::QUEUE_W.1)) };')
    s = change(s, 'vec2(w, screen.height() - self.bar_height())', 'vec2(w, (screen.height() - self.bar_height() - if cfg!(target_os = "android") { 68.0 } else { 0.0 }).max(1.0))') if s.count('vec2(w, screen.height() - self.bar_height())') == 1 else s
    s = change(s, 'inner_margin(egui::Margin { left: 28, right: 0, top: titlebar::top_margin(14, 42.0), bottom: 0 })', 'inner_margin(if cfg!(target_os = "android") { egui::Margin { left: 10, right: 10, top: 26, bottom: 0 } } else { egui::Margin { left: 28, right: 0, top: titlebar::top_margin(14, 42.0), bottom: 0 } })')
    s = change(s, '                    let glass = crate::shader::glass_ready() && !light;', '''                    #[cfg(target_os = "android")]
                    {
                        self.page_insets = [0.0, 0.0];
                        shell::mobile_top(self, ui);
                        ui.add_space(6.0);
                        ui.scope_builder(egui::UiBuilder::new().scope_id(egui::Id::unique("main-page")), |ui| pages::page(self, ui, now));
                        return;
                    }
                    let glass = crate::shader::glass_ready() && !light;''')
    s = change(s, 'let under_bar = if self.fullscreen { 0.0 } else { self.bar_height() };', 'let under_bar = if self.fullscreen { 0.0 } else { self.bar_height() + if cfg!(target_os = "android") && !self.np_open && !covered { 68.0 } else { 0.0 } };')
    mod.write_text(s)
    shell = root / "src/ui/shell.rs"
    s = shell.read_text()
    s = change(s, 'pub fn player_bar(app: &mut App, ui: &mut Ui, now: f64) {\n', 'pub fn player_bar(app: &mut App, ui: &mut Ui, now: f64) {\n    #[cfg(target_os = "android")]\n    { mobile_player(app, ui); return; }\n')
    shell.write_text(s + MOBILE_SHELL)
    pages = root / "src/ui/pages.rs"
    s = pages.read_text()
    s = change(s, 'const CARD: f32 = 180.0;', 'const CARD: f32 = if cfg!(target_os = "android") { 136.0 } else { 180.0 };')
    s = change(s, 'ui.set_max_width((ui.available_width() - 20.0).max(0.0));', 'ui.set_max_width((ui.available_width() - if cfg!(target_os = "android") { 2.0 } else { 20.0 }).max(0.0));')
    s = change(s, 'let col_w = (ui.available_width() / 2.6).clamp(300.0, 420.0);', 'let col_w = if cfg!(target_os = "android") { ui.available_width().clamp(120.0, 420.0) } else { (ui.available_width() / 2.6).clamp(300.0, 420.0) };')
    s = change(s, 'let w = ui.available_width().clamp(260.0, TOP_RESULT_W);', 'let w = ui.available_width().min(TOP_RESULT_W).max(1.0);')
    s = change(s, '    // A control wider than its room (a long button label, in some languages) takes', '''    if cfg!(target_os = "android") && w < 680.0 {
        let result = ui.vertical(|ui| {
            ui.set_max_width(w);
            ui.add_space(10.0);
            ui.label(egui::RichText::new(title).font(theme::semibold(14.5)).color(theme::text()));
            if let Some(d) = desc { ui.label(egui::RichText::new(d).font(theme::regular(12.5)).color(theme::text_dim())); }
            ui.add_space(4.0);
            ui.horizontal_wrapped(|ui| control(ui));
            ui.add_space(10.0);
        });
        return Some(result.response);
    }
    // A control wider than its room (a long button label, in some languages) takes''')
    for key in ("settings-romanization","settings-translation","settings-translate-into","settings-lyrics-full-frame-rate"):
        anchor = '        setting_row(ui, tr!("' + key + '"),'
        s = change(s, anchor, '        #[cfg(not(target_os = "android"))]\n' + anchor)
    pages.write_text(s)
    np = root / "src/ui/nowplaying.rs"
    s = np.read_text()
    s = change(s, 'let [pad_x, pad_y] = look.now_playing.fullscreen_padding.filter(|_| app.fullscreen).unwrap_or([32.0, 20.0]);', 'let [pad_x, pad_y] = if cfg!(target_os = "android") { [12.0, 28.0] } else { look.now_playing.fullscreen_padding.filter(|_| app.fullscreen).unwrap_or([32.0, 20.0]) };')
    s = change(s, 'let (roman, trans) = decorations(app.show_roman, app.show_trans,', 'let (roman, trans) = decorations(!cfg!(target_os = "android") && app.show_roman, !cfg!(target_os = "android") && app.show_trans,')
    s = change(s, '        if app.lyrics_full_rate {', '        if cfg!(target_os = "android") { super::pace::repaint_after(ui.ctx(), std::time::Duration::from_millis(33)); }\n        else if app.lyrics_full_rate {')
    s = change(s, '    switch_row(ui, &tip, &mut app.show_trans);', '    #[cfg(not(target_os = "android"))]\n    switch_row(ui, &tip, &mut app.show_trans);')
    s = change(s, '    switch_row(ui, crate::tr!("settings-romanization"), &mut app.show_roman);', '    #[cfg(not(target_os = "android"))]\n    switch_row(ui, crate::tr!("settings-romanization"), &mut app.show_roman);')
    # Dedicated always-visible mobile tabs, rather than hover-only desktop controls.
    anchor='    let (header, content) = np_rects(area, app.fullscreen);'
    s = change(s, anchor, '''    #[cfg(target_os = "android")]
    {
        let head = Rect::from_min_size(area.min, vec2(area.width(), 88.0));
        let mut h = ui.new_child(egui::UiBuilder::new().max_rect(head));
        h.horizontal(|ui| {
            if ui.button(crate::tr!("ui-close-now-playing")).clicked() { app.np_open = false; }
            let heard = app.playing_track().cloned().unwrap_or_else(|| track.clone());
            let lyrics_menu = app.np_tab == NpTab::Lyrics;
            options_menu(app, ui, &heard, lyrics_menu, false);
        });
        h.horizontal_wrapped(|ui| {
            for (tab, label) in [(NpTab::Art, "Portada"), (NpTab::Lyrics, crate::tr!("settings-lyrics")), (NpTab::UpNext, crate::tr!("ui-up-next")), (NpTab::Comments, crate::tr!("player-comments"))] {
                if tab == NpTab::Comments && !app.show_comments { continue; }
                if ui.selectable_label(app.np_tab == tab, label).clicked() { app.np_tab = tab; }
            }
        });
        let bottom = (h.min_rect().bottom() + 8.0).max(area.top() + 82.0);
        let content = Rect::from_min_max(pos2(area.left(), bottom.min(area.bottom()-1.0)), area.max);
        let no_lyrics = app.no_lyrics() || video_mode;
        np_content(app, ui, content, &track, video.as_ref(), false, no_lyrics, now);
        return;
    }
''' + anchor)
    np.write_text(s)

# Avoid expensive lyric-only blur/glow passes on mobile, but keep word timing,
# line tracking, scrolling, accent color, and the album-art background.
karaoke = root / "src/ui/karaoke.rs"
s = karaoke.read_text()
s = change(s, '                let cfg = Arc::new(soft);', '''                #[cfg(target_os = "android")]
                {
                    for table in [&mut soft.past, &mut soft.upcoming, &mut soft.past_lines, &mut soft.upcoming_lines] {
                        for row in table.iter_mut() { row[1] = 0.0; }
                    }
                    soft.glow_rem = 0.0;
                    soft.glow_alpha = 0.0;
                    soft.long_glow_alpha = 0.0;
                    soft.active_glow = None;
                    soft.hover_glow = None;
                    soft.aura = None;
                    soft.blur_from = None;
                    soft.word_shadow = None;
                    soft.wobble = false;
                    soft.wave.on = false;
                }
                let cfg = Arc::new(soft);''')
karaoke.write_text(s)

MOBILE_FULL_TRANSPORT = "\n#[cfg(target_os = \"android\")]\nfn mobile_full_transport(app: &mut App, ui: &mut Ui) {\n    let r = ui.max_rect().shrink2(vec2(14.0, 0.0));\n    let total = app.audio.status.duration().map(|d| d.as_secs_f32())\n        .or(app.current().and_then(|t| t.duration).map(|d| d as f32)).unwrap_or(0.0);\n    let pos = app.seek_drag.unwrap_or(app.audio.status.position_smooth().as_secs_f32()).clamp(0.0,total.max(0.0));\n    let seek = Rect::from_min_size(pos2(r.left(),r.top()+3.0),vec2(r.width(),27.0));\n    let hit = ui.interact(seek,ui.scope_id().with(\"mobile-full-seek\"),Sense::click_and_drag());\n    let line = Rect::from_center_size(seek.center(),vec2(seek.width(),4.0));\n    ui.painter().rect_filled(line,2.0,theme::glass(0.27));\n    if total>0.0 {\n        let x=line.left()+line.width()*pos/total;\n        ui.painter().rect_filled(Rect::from_min_max(line.min,pos2(x,line.bottom())),2.0,app.accent_color());\n        ui.painter().circle_filled(pos2(x,line.center().y),5.5,theme::text());\n        if (hit.clicked()||hit.dragged()||hit.drag_stopped()) && let Some(p)=hit.interact_pointer_pos() {\n            let at=((p.x-seek.left())/seek.width()).clamp(0.0,1.0)*total;\n            if hit.dragged() {app.seek_drag=Some(at);}\n            else {app.seek_drag=None;app.actions.push(Action::Seek(at));}\n        }\n        if hit.drag_stopped() && let Some(at)=app.seek_drag.take(){app.actions.push(Action::Seek(at));}\n    }\n    ui.painter().text(pos2(r.left(),r.top()+30.0),egui::Align2::LEFT_TOP,fmt_time(pos as u32),theme::regular(12.0),theme::text_dim());\n    ui.painter().text(pos2(r.right(),r.top()+30.0),egui::Align2::RIGHT_TOP,fmt_time(total as u32),theme::regular(12.0),theme::text_dim());\n    let w=r.width()/5.0;\n    let y=r.top()+73.0;\n    let btn=|i:usize|Rect::from_center_size(pos2(r.left()+(i as f32+0.5)*w,y),vec2(w.min(52.0),52.0));\n    if mobile_hit(ui,btn(0),\"full-shuffle\",icon::SHUFFLE,app.queue.shuffled()){app.toggle_shuffle();}\n    if mobile_hit(ui,btn(1),\"full-prev\",icon::SKIP_BACK,false){app.prev();}\n    let center=btn(2).center();\n    let play=Rect::from_center_size(center,Vec2::splat(w.min(62.0)));\n    if ui.interact(play,ui.scope_id().with(\"full-play\"),Sense::click()).clicked(){app.toggle();}\n    ui.painter().circle_filled(center,play.width()*0.5,Color32::WHITE);\n    let ink=Color32::from_rgb(20,20,22);\n    if app.playing(){for dx in [-5.0,5.0]{ui.painter().rect_filled(Rect::from_center_size(center+vec2(dx,0.0),vec2(5.0,22.0)),1.5,ink);}}\n    else{ui.painter().add(egui::Shape::convex_polygon(vec![center+vec2(-7.0,-12.0),center+vec2(12.0,0.0),center+vec2(-7.0,12.0)],ink,egui::Stroke::NONE));}\n    if mobile_hit(ui,btn(3),\"full-next\",icon::SKIP_FORWARD,false){app.next();}\n    let (glyph,on)=match app.queue.repeat {Repeat::Off=>(icon::REPEAT,false),Repeat::All=>(icon::REPEAT,true),Repeat::One=>(icon::REPEAT_1,true)};\n    if mobile_hit(ui,btn(4),\"full-repeat\",glyph,on){app.queue.repeat=app.queue.repeat.next();}\n}\n"
MOBILE_NP_CONTENT = "\n#[cfg(target_os = \"android\")]\nfn mobile_song_actions(app: &mut App, ui: &mut Ui, track: &crate::model::Track) {\n    let heard=app.playing_track().cloned().unwrap_or_else(||track.clone());\n    let liked=app.heard_liked();\n    let downloaded=crate::downloads::file_for(&heard).is_some();\n    let w=ui.available_width();\n    let (r,_)=ui.allocate_exact_size(vec2(w,40.0),Sense::hover());\n    let items=[(icon::HEART,liked),(icon::DOWNLOAD,downloaded),(icon::LINK,false),(icon::LIST_MUSIC,app.np_tab==NpTab::UpNext)];\n    for (i,(glyph,active)) in items.into_iter().enumerate(){\n        let cell=Rect::from_center_size(pos2(r.left()+(i as f32+0.5)*w/4.0,r.center().y),vec2((w/4.0-8.0).min(54.0),36.0));\n        let resp=ui.interact(cell,ui.scope_id().with((\"mobile-song-action\",i)),Sense::click());\n        ui.painter().rect_filled(cell,10.0,theme::glass(if active {0.23} else {0.10}));\n        widgets::icon_at(ui,cell.center(),glyph,20.0,if active{app.accent_color()}else{theme::text()});\n        if resp.clicked(){\n            match i{\n                0=>{if let Some(a)=app.heard_like_action(!liked){app.actions.push(a);}},\n                1=>{if !downloaded{app.actions.push(Action::Download(heard.clone()));}},\n                2=>app.actions.push(Action::Share(crate::model::Target::Song(heard.clone()))),\n                _=>app.np_tab=NpTab::UpNext,\n            }\n        }\n    }\n}\n#[cfg(target_os = \"android\")]\nfn mobile_np_content(app: &mut App, ui: &mut Ui, content: Rect, track: &crate::model::Track, video: Option<&crate::model::Track>, now:f64) {\n    if content.height()<120.0 || (content.width()>content.height()*1.65 && app.np_tab==NpTab::Art){\n        let no_lyrics=app.no_lyrics()||video.is_some();\n        np_content(app,ui,content,track,video,false,no_lyrics,now);return;\n    }\n    if let Some(video)=video{\n        if app.np_tab==NpTab::Art {video_stage(app,ui,content,video);return;}\n    }else if app.video.take().is_some(){app.video_frame=None;app.glow=None;app.restore_art();}\n    let mut child=ui.new_child(egui::UiBuilder::new().max_rect(content).layout(egui::Layout::top_down(egui::Align::Min)));\n    child.set_clip_rect(content.intersect(ui.clip_rect()));\n    child.set_max_width(content.width());\n    let w=content.width();\n    if app.np_tab==NpTab::Art{\n        let side=(w-28.0).min(content.height()-152.0).max(56.0).min(w);\n        child.vertical_centered(|ui|{\n            ui.add_space(((content.height()-side-142.0)*0.25).max(0.0));\n            let (art,_)=ui.allocate_exact_size(Vec2::splat(side),Sense::hover());\n            widgets::soft_shadow(ui,art,14.0,15.0,0.25);\n            widgets::paint_cover(ui,art,&track.thumbs,14.0,1.0);\n            let px=(side*ui.ctx().pixels_per_point()) as u32;\n            if let Some((tex,shown))=cover_clip(app,ui.ctx(),track,px,now){\n                egui::Image::from_texture(&tex).corner_radius(14.0).tint(Color32::WHITE.gamma_multiply(shown)).paint_at(ui,art);\n            }\n            ui.add_space(10.0);\n            ui.label(egui::RichText::new(&track.title).font(theme::bold(23.0)).color(theme::text()));\n            ui.label(egui::RichText::new(track.artist_line()).font(theme::regular(15.0)).color(theme::text_dim()));\n            if let Some(album)=&track.album{ui.label(egui::RichText::new(&album.name).font(theme::regular(12.0)).color(theme::text_dim()));}\n            ui.add_space(5.0);\n        });\n        mobile_song_actions(app,&mut child,track);\n        return;\n    }\n    app.drop_cover_clip(now);\n    let (head,_)=child.allocate_exact_size(vec2(w,64.0),Sense::hover());\n    child.painter().rect_filled(head,12.0,theme::glass(0.09));\n    let art=Rect::from_min_size(head.min+vec2(7.0,7.0),Vec2::splat(50.0));\n    widgets::paint_cover(&child,art,&track.thumbs,7.0,1.0);\n    let x=art.right()+10.0;\n    let tw=(head.right()-x-12.0).max(1.0);\n    widgets::text_at_elided(&child,pos2(x,head.top()+11.0),&track.title,theme::bold(17.0),theme::text(),tw);\n    widgets::text_at_elided(&child,pos2(x,head.top()+35.0),&track.artist_line(),theme::regular(13.0),theme::text_dim(),tw);\n    child.add_space(8.0);\n    match app.np_tab{\n        NpTab::Lyrics=>{\n            let rect=Rect::from_min_max(pos2(content.left(),child.cursor().top()),content.max);\n            let mut lyr=child.new_child(egui::UiBuilder::new().max_rect(rect));\n            lyr.set_clip_rect(rect);\n            lyrics_panel(app,&mut lyr,rect,now,true);\n        }\n        NpTab::UpNext=>{\n            child.horizontal_wrapped(|ui|{\n                ui.label(egui::RichText::new(crate::tr!(\"ui-up-next\")).font(theme::bold(19.0)).color(theme::text()));\n                if ui.button(if app.locale.hl.starts_with(\"es\"){\"Agregar canciones\"}else{\"Add songs\"}).clicked(){\n                    app.np_open=false; app.search_refocus=true;\n                }\n            });\n            super::shell::queue_list(app,&mut child,\"android-now-playing\");\n        }\n        NpTab::Comments=>super::comments::panel(app,&mut child),\n        _=>{}\n    }\n}\n"
MOBILE_MOOD_PREVIEWS = "\n#[cfg(target_os = \"android\")]\nfn mobile_mood_previews(app: &mut App, ui: &mut Ui, groups: Vec<(String,Vec<(String,String)>)>, now:f64) {\n    for (idx,(title,categories)) in groups.into_iter().enumerate(){\n        if categories.is_empty(){continue;}\n        ui.add_space(14.0);\n        ui.label(RichText::new(browse_label(&title)).font(theme::bold(22.0)).color(theme::text()));\n        let id=ui.id().with((\"mobile-mood-choice\",idx));\n        let mut chosen=ui.data(|d|d.get_temp::<usize>(id)).unwrap_or(0).min(categories.len()-1);\n        egui::ComboBox::from_id_salt(id).selected_text(browse_label(&categories[chosen].0)).width(ui.available_width().min(310.0)).show_ui(ui,|ui|{\n            for (i,(name,_)) in categories.iter().enumerate(){ui.selectable_value(&mut chosen,i,browse_label(name));}\n        });\n        ui.data_mut(|d|d.insert_temp(id,chosen));\n        // Two categories are previewed directly; the selector exposes the others.\n        let indices=[Some(chosen),(chosen+1<categories.len()).then_some(chosen+1)];\n        for i in indices.into_iter().flatten(){\n            let (name,param)=&categories[i];\n            let label=browse_label(name);\n            let mut cards=Vec::<Card>::new();\n            if let Some(m)=app.mobile_mood_cache.get(param){\n                for shelf in &m.shelves{\n                    if let ShelfKind::Cards(items)=&shelf.kind{\n                        for c in items{\n                            if matches!(&c.target,Target::Playlist(_)) && !cards.iter().any(|x|x.target==c.target){cards.push(c.clone());}\n                            if cards.len()>=12{break;}\n                        }\n                    }\n                    if cards.len()>=12{break;}\n                }\n            }\n            if !cards.is_empty(){\n                let refs:Vec<&Card>=cards.iter().collect();\n                cards_shelf(ui,&app.liked,&mut app.actions,&format!(\"mobile-mood-{idx}-{i}\"),label,None,None,&refs);\n            }else{\n                ui.label(RichText::new(label).font(theme::semibold(17.0)));\n                if app.mobile_mood_cache.contains_key(param){\n                    ui.label(if app.locale.hl.starts_with(\"es\"){\"Sin listas disponibles\"}else{\"No playlists available\"});\n                }else if let Some(at)=app.mobile_mood_pending.get(param).copied(){\n                    if now-at>20.0 {\n                        if ui.button(if app.locale.hl.starts_with(\"es\"){\"Reintentar\"}else{\"Retry\"}).clicked(){app.mobile_mood_pending.remove(param);}\n                    }else{ui.spinner();ui.ctx().request_repaint_after(std::time::Duration::from_secs(1));}\n                }else if now>=app.mobile_mood_next{\n                    app.mobile_mood_next=now+1.0;\n                    app.mobile_mood_pending.insert(param.clone(),now);\n                    app.backend.request(crate::backend::Req::Mood(param.clone()));\n                    ui.spinner();\n                }else{ui.spinner();ui.ctx().request_repaint_after(std::time::Duration::from_secs(1));}\n            }\n            if ui.button(if app.locale.hl.starts_with(\"es\"){\"Ver todas las listas\"}else{\"See all playlists\"}).clicked(){app.actions.push(Action::Go(Page::Mood(param.clone())));}\n        }\n    }\n}\n"

# Mobile v2: full transport, real mood playlist previews and Android back.
shell = root / "src/ui/shell.rs"
s = shell.read_text()
s = change(s, 'pub fn mobile_player(app: &mut App, ui: &mut Ui) {\n', 'pub fn mobile_player(app: &mut App, ui: &mut Ui) {\n    if app.np_open && app.current().is_some() { mobile_full_transport(app, ui); return; }\n')
shell.write_text(s + MOBILE_FULL_TRANSPORT)

mod = root / "src/ui/mod.rs"
s = mod.read_text()
s = change(s, 'if cfg!(target_os = "android") { return 76.0; }', 'if cfg!(target_os = "android") { return if self.np_open && self.current().is_some() { 112.0 } else { 76.0 }; }')
s = change(s, '    mood: Option<crate::ytm::MoodPage>,', '''    mood: Option<crate::ytm::MoodPage>,
    #[cfg(target_os = "android")]
    mobile_mood_cache: HashMap<String, crate::ytm::MoodPage>,
    #[cfg(target_os = "android")]
    mobile_mood_pending: HashMap<String, f64>,
    #[cfg(target_os = "android")]
    mobile_mood_next: f64,''')
s = change(s, '            mood: None,', '''            mood: None,
            #[cfg(target_os = "android")]
            mobile_mood_cache: HashMap::new(),
            #[cfg(target_os = "android")]
            mobile_mood_pending: HashMap::new(),
            #[cfg(target_os = "android")]
            mobile_mood_next: 0.0,''')
s = change(s, '    fn nav_back(&mut self, ctx: &egui::Context) {\n', '''    fn nav_back(&mut self, ctx: &egui::Context) {
        #[cfg(target_os = "android")]
        if !self.fullscreen && !self.np_open {
            if self.settings_open {
                if !self.settings_query.is_empty() { self.settings_query.clear(); }
                else if self.settings_page { self.settings_page = false; }
                else { self.settings_open = false; }
                return;
            }
            if self.queue_open { self.queue_open = false; return; }
        }
''')
mod.write_text(s)
# NativeActivity receives Android KEYCODE_BACK as a key event. The vendored
# Winit maps it to BrowserBack, which egui does not handle as Escape.
keycodes = root / "vendor/winit/src/platform_impl/android/keycodes.rs"
s = keycodes.read_text()
s = change(s, 'Back => Key::Named(NamedKey::BrowserBack),', 'Back => Key::Named(NamedKey::Escape),')
keycodes.write_text(s)
actions = root / "src/ui/actions.rs"
s = actions.read_text()
s = change(s, '            if self.row_drag.take().is_some() {\n                // Just the drag.\n            } else if self.fullscreen {', '''            if self.row_drag.take().is_some() {
                // Just the drag.
            } else if cfg!(target_os = "android") {
                if !typing { self.nav_back(ctx); }
            } else if self.fullscreen {''')
# On mobile, Escape (including Android Back) is also allowed after a widget
# has focus; only an actual active text edit gets first refusal.
s = change(s, 'if !typing { self.nav_back(ctx); }', 'if !editing { self.nav_back(ctx); }')
actions.write_text(s)

responses = root / "src/ui/responses.rs"
s = responses.read_text()
s = change(s, '            Resp::Mood(m) => {\n', '''            Resp::Mood(m) => {
                #[cfg(target_os = "android")]
                if self.mobile_mood_pending.remove(&m.params).is_some() && self.page != Page::Mood(m.params.clone()) {
                    self.mobile_mood_cache.insert(m.params.clone(),m);
                    return;
                }
''')
s = change(s, '            Resp::LoggedIn(v) => self.on_logged_in(v, now),', '''            Resp::LoggedIn(v) => {
                #[cfg(target_os = "android")]
                if self.logged_in != v {
                    self.mobile_mood_cache.clear();
                    self.mobile_mood_pending.clear();
                    self.mobile_mood_next = 0.0;
                }
                self.on_logged_in(v, now);
            },''')
responses.write_text(s)

pages = root / "src/ui/pages.rs"
s = pages.read_text()
s = change(s, '    for g in &e.moods {\n        mood_grid(ui, g, &mut app.actions);\n    }', '''    #[cfg(target_os = "android")]
    {
        let groups = e.moods.iter().map(|g| (g.title.clone(),g.moods.iter().map(|m|(m.title.clone(),m.params.clone())).collect())).collect();
        mobile_mood_previews(app,ui,groups,now);
    }
    #[cfg(not(target_os = "android"))]
    for g in &e.moods { mood_grid(ui, g, &mut app.actions); }''')
pages.write_text(s + MOBILE_MOOD_PREVIEWS)

np = root / "src/ui/nowplaying.rs"
s = np.read_text()
s = change(s, '            if ui.button(crate::tr!("ui-close-now-playing")).clicked() { app.np_open = false; }', '''            if icon_button(ui,icon::CHEVRON_DOWN,24.0,crate::tr!("ui-close-now-playing"),false).clicked() { app.np_open=false; }
            let reserve = (ui.available_width()-46.0).max(0.0);
            let (r,_) = ui.allocate_exact_size(vec2(reserve,34.0),Sense::hover());
            let caption = track.album.as_ref().map(|a|a.name.as_str()).unwrap_or(track.title.as_str());
            widgets::text_at_elided(ui,pos2(r.left()+5.0,r.top()+8.0),caption,theme::semibold(14.0),theme::text(),(reserve-10.0).max(1.0));''')
s = change(s, '        let bottom = (h.min_rect().bottom() + 8.0).max(area.top() + 82.0);', '        let bottom = (h.min_rect().bottom() + 6.0).max(area.top() + 70.0);')
s = change(s, '        let no_lyrics = app.no_lyrics() || video_mode;\n        np_content(app, ui, content, &track, video.as_ref(), false, no_lyrics, now);', '        mobile_np_content(app,ui,content,&track,video.as_ref(),now);')
np.write_text(s + MOBILE_NP_CONTENT)

MOBILE_LIBRARY_TABS = "\n#[cfg(target_os = \"android\")]\nfn mobile_library_tabs(app:&mut App,ui:&mut Ui,tab:LibTab){\n    let tabs:Vec<_>=LibTab::ALL.into_iter().filter(|t|app.show_podcasts||*t!=LibTab::Podcasts).collect();\n    let gap=8.0;\n    let w=((ui.available_width()-2.0*gap)/3.0).max(1.0);\n    let es=crate::i18n::current().starts_with(\"es\");\n    for line in tabs.chunks(3){\n        ui.horizontal(|ui|{\n            ui.spacing_mut().item_spacing.x=gap;\n            for &t in line{\n                let (glyph,label)=match t{\n                    LibTab::Playlists=>(icon::LIST_MUSIC,if es{\"Listas\"}else{\"Playlists\"}),\n                    LibTab::Saved=>(icon::MUSIC,if es{\"Canciones\"}else{\"Songs\"}),\n                    LibTab::Songs=>(icon::HEART,if es{\"Me gusta\"}else{\"Liked\"}),\n                    LibTab::Albums=>(icon::DISC_3,t.label()),\n                    LibTab::Artists=>(icon::USERS,t.label()),\n                    LibTab::Podcasts=>(icon::MIC_VOCAL,t.label()),\n                    LibTab::History=>(icon::HISTORY,t.label()),\n                    LibTab::Uploads=>(icon::UPLOAD,t.label()),\n                    LibTab::Downloads=>(icon::DOWNLOAD,t.label()),\n                };\n                let (r,hit)=ui.allocate_exact_size(vec2(w,61.0),Sense::click());\n                let active=t==tab;\n                let color=if active{app.accent_color()}else{theme::text()};\n                ui.painter().rect_filled(r,12.0,theme::glass(if active{0.20}else{0.08}));\n                widgets::icon_at(ui,pos2(r.center().x,r.top()+20.0),glyph,22.0,color);\n                let g=widgets::galley(ui,label,theme::semibold(11.0),theme::text(),(w-6.0).max(1.0));\n                ui.painter().galley(pos2(r.center().x-g.size().x*0.5,r.top()+38.0),g,theme::text());\n                if hit.clicked(){\n                    if tab==t {app.refresh();}\n                    else {app.actions.push(Action::Go(Page::Library(t)));}\n                }\n            }\n        });\n        ui.add_space(gap);\n    }\n}\n"
MOBILE_PROGRESS_WAVE = "\n#[cfg(target_os = \"android\")]\nfn mobile_progress_wave(app:&App,ui:&Ui,line:Rect,ratio:f32,animated:bool){\n    let fraction=ratio.clamp(0.0,1.0);\n    let end=line.left()+line.width()*fraction;\n    let color=app.accent_color();\n    let phase=ui.input(|i|i.time) as f32*6.0;\n    let amplitude=if animated{2.8}else{0.0};\n    let length=(end-line.left()).max(0.0);\n    if length>0.0{\n        let steps=((length/2.5).ceil() as usize).clamp(2,180);\n        let points:Vec<_>=(0..=steps).map(|i|{\n            let dx=length*i as f32/steps as f32;\n            let taper=(dx/8.0).min(1.0)*((length-dx)/8.0).min(1.0);\n            pos2(line.left()+dx,line.center().y+amplitude*taper*(dx*0.33-phase).sin())\n        }).collect();\n        ui.painter().add(egui::Shape::line(points,egui::Stroke::new(4.0,color)));\n    }\n    ui.painter().circle_filled(pos2(end,line.center().y),if animated{6.0}else{5.0},theme::text());\n    if animated{ui.ctx().request_repaint_after(std::time::Duration::from_millis(33));}\n}\n"

# Mobile v3: portrait detail pages, visual library and active transport.
pages = root / "src/ui/pages.rs"
s = pages.read_text()
s = change(s, '    if let Some(h) = &app.home\n        && !h.chips.is_empty()', '    if !cfg!(target_os = "android") && let Some(h) = &app.home\n        && !h.chips.is_empty()')
# Keep the original collection action handlers, editing, downloads, filters,
# pagination, row selection and track list; change only header geometry.
s = change(s, '    ui.horizontal_top(|ui| {\n        let (img, img_resp) = ui.allocate_exact_size(Vec2::splat(232.0),', '''    let mobile = cfg!(target_os = "android");
    let header_w = ui.available_width();
    let art_side = if mobile { (header_w * 0.68).min(236.0).max(1.0) } else { 232.0 };
    let header_layout = if mobile { egui::Layout::top_down(egui::Align::Center) } else { egui::Layout::left_to_right(egui::Align::Min) };
    ui.with_layout(header_layout, |ui| {
        let (img, img_resp) = ui.allocate_exact_size(Vec2::splat(art_side),''')
s = change(s, '        ui.add_space(26.0);\n        ui.vertical(|ui| {\n            let full = ui.available_width();\n            ui.add_space(24.0);', '''        ui.add_space(if mobile { 12.0 } else { 26.0 });
        ui.vertical(|ui| {
            let full = if mobile { header_w } else { ui.available_width() };
            if mobile { ui.set_width(full); }
            ui.add_space(if mobile { 0.0 } else { 24.0 });''')
s = change(s, '                ui.label(RichText::new(kind.to_uppercase()).font(theme::semibold(12.0)).color(theme::text_dim()));', '                if !mobile { ui.label(RichText::new(kind.to_uppercase()).font(theme::semibold(12.0)).color(theme::text_dim())); }')
s = change(s, 'theme::weighted(look.app.header_title_weight, look.app.header_title_px)', 'theme::weighted(look.app.header_title_weight, if mobile { 25.0 } else { look.app.header_title_px })')
# On phones, the search and sorting controls use separate lines.
s = change(s, '    let layout = if right { egui::Layout::right_to_left(egui::Align::Center) } else { egui::Layout::left_to_right(egui::Align::Center) };', '''    if cfg!(target_os = "android") {
        ui.vertical(|ui| {
            match page {
                Page::Playlist(id) if !saved.is_empty() => saved_sort_pill(ui, find, page, id, saved, busy, sorting, acts),
                _ => sort_pill(ui, find, page),
            }
            find_field(ui, find, sel, page, tracks);
        });
        return;
    }
    let layout = if right { egui::Layout::right_to_left(egui::Align::Center) } else { egui::Layout::left_to_right(egui::Align::Center) };''')
# Artist titles must wrap rather than being painted past the right edge.
s = change(s, 'let hero_h = (w * 0.34).clamp(240.0, 380.0);', 'let hero_h = if cfg!(target_os = "android") { (w * 0.53).clamp(110.0, 210.0) } else { (w * 0.34).clamp(240.0, 380.0) };')
s = change(s, '    ui.painter().text(base - vec2(0.0, 44.0), Align2::LEFT_BOTTOM, &a.name, theme::bold(58.0), Color32::WHITE);', '''    if cfg!(target_os = "android") {
        ui.add_space(8.0);
        ui.label(RichText::new(&a.name).font(theme::bold(27.0)).color(theme::text()));
    } else {
        ui.painter().text(base - vec2(0.0, 44.0), Align2::LEFT_BOTTOM, &a.name, theme::bold(58.0), Color32::WHITE);
    }''')
s = change(s, '    ui.horizontal(|ui| {\n        ui.spacing_mut().item_spacing.x = 10.0;\n        play_pill(ui, acts, &Target::Artist', '    ui.horizontal_wrapped(|ui| {\n        ui.spacing_mut().item_spacing.x = 10.0;\n        play_pill(ui, acts, &Target::Artist')
# Keep charts and real artwork shelves, remove text-only category selectors.
start = s.index('        let id=ui.id().with(("mobile-mood-choice",idx));')
end = s.index('            let (name,param)=&categories[i];',start)
s = s[:start] + '        for i in 0..categories.len() {\n' + s[end:]
# Load previews only near the viewport and at a limited rate; not every category at once.
s = change(s, '            let label=browse_label(name);\n            let mut cards=Vec::<Card>::new();', '''            let label=browse_label(name);
            let visible = ui.clip_rect().expand(260.0).contains(pos2(ui.clip_rect().center().x, ui.cursor().top()));
            let mut cards=Vec::<Card>::new();''')
s = change(s, '                }else if now>=app.mobile_mood_next{', '                }else if visible && now>=app.mobile_mood_next{')
# Match the outer loading branch by its preceding statement. The inner
# pending-request branch has the same else text and must not confuse change().
s = change(s, '                    ui.spinner();\n                }else{ui.spinner();ui.ctx().request_repaint_after(std::time::Duration::from_secs(1));}', '                    ui.spinner();\n                }else if visible{ui.spinner();ui.ctx().request_repaint_after(std::time::Duration::from_secs(1));}')
# Keep every library destination, but replace long text chips with icon tiles.
s = change(s, '    page_title(ui, tr!("nav-library"));\n    ui.add_space(12.0);\n    ui.horizontal_wrapped(|ui| {', '''    page_title(ui, tr!("nav-library"));
    ui.add_space(8.0);
    #[cfg(target_os = "android")]
    mobile_library_tabs(app,ui,tab);
    #[cfg(not(target_os = "android"))]
    ui.horizontal_wrapped(|ui| {''')
s = change(s, 'arrive::item(ui, g, k, 16.0, |ui| card(ui, &cards[i], CARD, false, pin, acts));', 'arrive::item(ui, g, k, 16.0, |ui| card(ui, &cards[i], if cfg!(target_os = "android") { CARD } else { CARD }, false, pin, acts));')
# Use wrap for action rows in library (also helps small desktop windows).
a = s.index('fn library(app:')
b = s.index('// ------------------------------------------------------------------ settings',a)
lib = s[a:b].replace('ui.horizontal(|ui| {','ui.horizontal_wrapped(|ui| {')
lib = lib.replace('            ui.label(\n                RichText::new(crate::tr!("nav-offline-downloads"))','            if !cfg!(target_os = "android") { ui.label(\n                RichText::new(crate::tr!("nav-offline-downloads"))').replace('                    .color(theme::text_dim()),\n            );\n            ui.add_space(12.0);','                    .color(theme::text_dim()),\n            ); }\n            ui.add_space(12.0);')
s = s[:a]+lib+s[b:]
pages.write_text(s + MOBILE_LIBRARY_TABS)

mod = root / "src/ui/mod.rs"
s = mod.read_text()
s = change(s, 'np_tab: if get("np_art").is_some_and(|v| v == "1") { NpTab::Art } else { NpTab::Lyrics },','np_tab: if cfg!(target_os = "android") || get("np_art").is_some_and(|v| v == "1") { NpTab::Art } else { NpTab::Lyrics },')
s = change(s, 'return if self.np_open && self.current().is_some() { 112.0 } else { 76.0 };','return if self.np_open && self.current().is_some() { 128.0 } else { 76.0 };')
mod.write_text(s)

actions = root / "src/ui/actions.rs"
s = actions.read_text()
s = change(s, '        match a {\n            // Clicking the song', '''        #[cfg(target_os = "android")]
        if !self.np_open && matches!(&self.page,Page::Home|Page::Explore|Page::Mood(_)|Page::Search(_)|Page::Album(_)|Page::Playlist(_)|Page::Artist(_)|Page::Library(_)) {
            let selected = match &a {
                Action::Play(tracks,i) | Action::PlayFound(tracks,i) => tracks.get(*i),
                Action::Open(Target::Song(t)) => Some(t),
                _ => None,
            };
            if selected.is_some_and(|t|!self.explicit_hidden(t)) {
                self.np_tab = NpTab::Art;
                self.np_open = true;
            }
        }
        match a {
            // Clicking the song''')
s = change(s, '                    self.np_open = open;\n', '                    if cfg!(target_os = "android") && open && !self.np_open { self.np_tab = NpTab::Art; }\n                    self.np_open = open;\n')
actions.write_text(s)

shell = root / "src/ui/shell.rs"
s = shell.read_text()
s = change(s, 'app.locale.hl.starts_with("es") { "Juntos" }', 'crate::i18n::current().starts_with("es") { "Juntos" }')
s = change(s, '        let x=line.left()+line.width()*pos/total;\n        ui.painter().rect_filled(Rect::from_min_max(line.min,pos2(x,line.bottom())),2.0,app.accent_color());\n        ui.painter().circle_filled(pos2(x,line.center().y),5.5,theme::text());', '        mobile_progress_wave(app,ui,line,pos/total,app.playing() && app.seek_drag.is_none());')
s = change(s, '    let y=r.top()+73.0;', '    let y=r.top()+78.0;')
s = change(s, 'Vec2::splat(w.min(62.0))', 'Vec2::splat(w.min(56.0))')
shell.write_text(s + MOBILE_PROGRESS_WAVE)

np = root / "src/ui/nowplaying.rs"
s = np.read_text()
s = change(s, '(NpTab::Art, "Portada")', '(NpTab::Art, if crate::i18n::current().starts_with("es") { "Reproductor" } else { "Player" })')
s = s.replace('app.locale.hl.starts_with("es")','crate::i18n::current().starts_with("es")')
# Use a balanced portrait cover with enough room for metadata and controls.
s = change(s, 'let side=(w-28.0).min(content.height()-152.0).max(56.0).min(w);', 'let side=(w-42.0).min(content.height()-162.0).max(48.0).min(w);')
s = change(s, 'ui.add_space(((content.height()-side-142.0)*0.25).max(0.0));', 'ui.add_space(((content.height()-side-150.0)*0.35).clamp(0.0,32.0));')
s = change(s, '            ui.add_space(10.0);\n            ui.label(egui::RichText::new(&track.title).font(theme::bold(23.0))', '            ui.add_space(16.0);\n            ui.label(egui::RichText::new(&track.title).font(theme::bold(24.0))')
s = change(s, '        ui.painter().rect_filled(cell,10.0,theme::glass(if active {0.23} else {0.10}));','        ui.painter().circle_filled(cell.center(),18.0,theme::glass(if active {0.20} else {0.06}));')
np.write_text(s)

# Music Mha - next mobile release
MHA_STATS = "\nuse crate::model::Track;\nuse std::{collections::HashMap,path::PathBuf,time::Instant};\n#[derive(Clone,serde::Serialize,serde::Deserialize)]\nstruct Count {track:Track,plays:u64}\npub struct Stats {\n    path:PathBuf, counts:HashMap<String,Count>, pub top:Vec<Track>,\n    id:Option<String>, last:Option<(u64,u64,Instant,bool)>, listened:f64, counted:bool,\n}\nimpl Stats{\n    pub fn load(path:PathBuf)->Self{\n        let counts=std::fs::read(&path).ok().and_then(|v|serde_json::from_slice(&v).ok()).unwrap_or_default();\n        let mut s=Self{path,counts,top:Vec::new(),id:None,last:None,listened:0.,counted:false};\n        s.rebuild();s\n    }\n    fn rebuild(&mut self){\n        let mut rows:Vec<_>=self.counts.values().collect();\n        rows.sort_by(|a,b|b.plays.cmp(&a.plays).then_with(||a.track.id.cmp(&b.track.id)));\n        self.top=rows.into_iter().take(100).map(|c|c.track.clone()).collect();\n    }\n    pub fn merge_recovered(&mut self){\n        let path=self.path.with_file_name(\"mha-listening-recovered.json\");\n        let Ok(bytes)=std::fs::read(&path)else{return};\n        let Ok(old)=serde_json::from_slice::<HashMap<String,Count>>(&bytes)else{return};\n        for (id,c) in old{self.counts.entry(id).and_modify(|x|{if x.plays<c.plays{*x=c.clone();}}).or_insert(c);}\n        self.rebuild();\n        if let Ok(bytes)=serde_json::to_vec(&self.counts){let tmp=self.path.with_extension(\"tmp\");if std::fs::write(&tmp,bytes).is_ok()&&std::fs::rename(tmp,&self.path).is_ok(){let _=std::fs::remove_file(path);}}\n    }\n    pub fn reset(&mut self){self.id=None;self.last=None;self.listened=0.;self.counted=false;}\n    pub fn count(&self,id:&str)->u64{self.counts.get(id).map_or(0,|c|c.plays)}\n    pub fn tick(&mut self,track:Option<Track>,generation:u64,pos:u64,playing:bool)->Option<Track>{\n        let Some(track)=track else {self.last=None;return None};\n        if self.id.as_deref()!=Some(track.id.as_str()){self.reset();self.id=Some(track.id.clone());}\n        let now=Instant::now();\n        if self.last.as_ref().is_some_and(|(_,_,at,_)|now.duration_since(*at).as_millis()<200){return None;}\n        if let Some((g,prev,at,was_playing))=self.last.take(){\n            let dt=now.duration_since(at).as_secs_f64();\n            let advance=pos.saturating_sub(prev) as f64/1000.;\n            // Count real elapsed listening, not seeks, buffering, pauses or a suspended UI.\n            if g==generation && playing && was_playing && dt<=5.0 && pos>prev && advance<=dt*4.+0.35{\n                self.listened+=advance.min(dt+0.10);\n            }\n        }\n        self.last=Some((generation,pos,now,playing));\n        if self.counted||self.listened<20.0{return None}\n        self.counted=true;\n        let count=self.counts.entry(track.id.clone()).or_insert(Count{track:track.clone(),plays:0});\n        count.track=track.clone();count.plays=count.plays.saturating_add(1);\n        self.rebuild();\n        let save=(||->anyhow::Result<()>{\n            let bytes=serde_json::to_vec(&self.counts)?;\n            let tmp=self.path.with_extension(\"tmp\");\n            std::fs::write(&tmp,bytes)?;std::fs::rename(tmp,&self.path)?;Ok(())\n        })();\n        if let Err(e)=save{log::warn!(\"Music Mha: could not save play counts: {e:#}\");crate::mha_diag::event(\"top100_save_error\",\"could not save counts\");}else{crate::mha_diag::event(\"top100_count\",&format!(\"id={} plays={}\",track.id,self.count(&track.id)));}\n        Some(track)\n    }\n}\n"
MHA_STORAGE = "\nstatic MHA_LIMIT:std::sync::atomic::AtomicU64=std::sync::atomic::AtomicU64::new(50);\npub fn limit_gb()->u64{MHA_LIMIT.load(std::sync::atomic::Ordering::Relaxed)}\npub fn set_limit_gb(gb:u64){MHA_LIMIT.store(gb.clamp(1,500),std::sync::atomic::Ordering::Relaxed);}\npub fn used_bytes()->u64{\n    let paths:HashSet<PathBuf>=STATE.read().unwrap().index.values().map(|e|e.path.clone()).collect();\n    paths.iter().filter_map(|p|std::fs::metadata(p).ok().map(|m|m.len())).fold(0,u64::saturating_add)\n}\nfn mha_quota(incoming:u64,replacing:u64)->anyhow::Result<()>{\n    if cfg!(target_os=\"android\") && used_bytes().saturating_sub(replacing).saturating_add(incoming)>limit_gb()*1_000_000_000{\n        anyhow::bail!(\"Music Mha: límite de almacenamiento alcanzado\");\n    }\n    Ok(())\n}\n#[cfg(target_os=\"android\")]\npub fn allowed_folder(path:&Path)->bool{\n    if !path.is_absolute()||path.components().any(|c|matches!(c,std::path::Component::ParentDir)){return false;}\n    let inside=|base:&Path|path!=base&&path.starts_with(base);\n    inside(&crate::data_dir())||crate::ANDROID_EXTERNAL_DIR.get().is_some_and(|p|inside(p))\n}\n"
MHA_COMPACT = "\npub fn compact_begin(ui:&mut Ui,n:usize){\n    let width=((ui.available_width()-4.0*n.saturating_sub(1) as f32-1.0)/n.max(1) as f32).max(1.0);\n    ui.spacing_mut().item_spacing.x=4.0;\n    ui.data_mut(|d|d.insert_temp(egui::Id::unique(\"mha-list-action-width\"),width));\n}\npub fn compact_end(ui:&Ui){ui.data_mut(|d|d.insert_temp(egui::Id::unique(\"mha-list-action-width\"),0.0_f32));}\npub fn compact_active(ui:&Ui)->bool{compact_width(ui).is_some()}\nfn compact_width(ui:&Ui)->Option<f32>{\n    ui.data(|d|d.get_temp::<f32>(egui::Id::unique(\"mha-list-action-width\"))).filter(|w|*w>0.0)\n}\nfn compact_button(ui:&mut Ui,width:f32,label:&str,glyph:char,primary:bool)->Response{\n    let (r,hit)=ui.allocate_exact_size(vec2(width,38.0),Sense::click());\n    let hit=named(hit,label).on_hover_text(label);\n    let fg=if primary{theme::on_text()}else{theme::text()};\n    ui.painter().rect_filled(r.shrink(1.0),10.0,if primary{theme::text()}else{theme::glass(if hit.is_pointer_button_down_on(){0.23}else{0.10})});\n    icon_at(ui,r.center(),glyph,19.0_f32.min(width*0.56),fg);\n    hit\n}\n"
MHA_LIST_TOOLS = "\nfn mha_list_tools(ui:&mut Ui,find:&mut ListFind,sel:&mut Selection,page:&Page,tracks:&[Track],acts:&mut Vec<Action>){\n    if !tracks.is_empty(){\n        ui.horizontal(|ui|{\n            let sorting=!find.holding(page)&&!sort_options(page).is_empty();\n            widgets::compact_begin(ui,3+usize::from(sorting));\n            if pill(ui,crate::tr!(\"ui-play\"),Some(icon::PLAY),true).clicked(){acts.push(play_all(find,page,tracks));}\n            if pill(ui,crate::tr!(\"ui-shuffle\"),Some(icon::SHUFFLE),false).clicked(){acts.push(Action::Shuffle(tracks.to_vec()));}\n            select_pill(ui,sel,page);\n            if sorting{sort_pill(ui,find,page);}\n            widgets::compact_end(ui);\n        });\n        ui.add_space(6.0);\n        find_field(ui,find,sel,page,tracks);\n    }\n}\nfn mha_desktop_setting(tab:SettingsTab)->bool{\n    cfg!(target_os=\"android\") && matches!(tab,SettingsTab::Mini|SettingsTab::Shortcuts|SettingsTab::Discord|SettingsTab::AppIcon)\n}\n"
MHA_SETTINGS = "\n#[cfg(target_os=\"android\")]\nfn mha_download_settings(app:&mut App,ui:&mut Ui){\n    let current=crate::downloads::folder();\n    let folder_id=egui::Id::unique(\"mha-folder-draft\");\n    let base=crate::data_dir();\n    let external=crate::ANDROID_EXTERNAL_DIR.get().cloned();\n    let mut use_external=ui.data(|d|d.get_temp::<bool>(folder_id.with(\"external\"))).unwrap_or_else(||external.as_ref().is_some_and(|p|current.starts_with(p)));\n    let mut name=ui.data(|d|d.get_temp::<String>(folder_id)).unwrap_or_else(||current.file_name().map(|s|s.to_string_lossy().into_owned()).unwrap_or_else(||\"music\".to_owned()));\n    ui.label(\"Ubicación de nuevas descargas\");\n    ui.radio_value(&mut use_external,false,\"Almacenamiento privado interno\");\n    if external.is_some(){ui.radio_value(&mut use_external,true,\"Almacenamiento externo de la aplicación\");}else{use_external=false;}\n    ui.label(\"Nombre de carpeta\");\n    ui.text_edit_singleline(&mut name);\n    ui.data_mut(|d|{d.insert_temp(folder_id,name.clone());d.insert_temp(folder_id.with(\"external\"),use_external);});\n    if ui.button(\"Aplicar carpeta\").clicked(){\n        let name=name.trim();\n        if name.is_empty()||name==\".\"||name==\"..\"||name.contains(['/', '\\\\', '\\0']){\n            app.toast(\"Introduce un nombre de carpeta válido.\".to_owned());\n        }else{\n            let dir=if use_external{external.as_ref().unwrap_or(&base)}else{&base};\n            let dest=dir.join(name);\n            if crate::downloads::allowed_folder(&dest){\n                match std::fs::create_dir_all(&dest){\n                    Ok(())=>{crate::downloads::set_folder(dest);app.toast(\"Carpeta actualizada para nuevas descargas.\".to_owned());}\n                    Err(e)=>app.toast(format!(\"No se pudo crear la carpeta: {e}\")),\n                }\n            }\n        }\n    }\n    ui.label(egui::RichText::new(current.display().to_string()).size(12.0).color(theme::text_dim()));\n    ui.label(egui::RichText::new(\"Las descargas anteriores permanecen disponibles en su ubicación original.\").size(12.0).color(theme::text_dim()));\n    divider(ui);\n    let mut limit=crate::downloads::limit_gb();\n    ui.label(\"Límite de almacenamiento (GB)\");\n    if ui.add(egui::Slider::new(&mut limit,1..=500).suffix(\" GB\")).changed(){crate::downloads::set_limit_gb(limit);}\n    let now=ui.input(|i|i.time);\n    let id=egui::Id::unique(\"mha-download-usage\");\n    let (at,mut used)=ui.data(|d|d.get_temp::<(f64,u64)>(id)).unwrap_or((-10.0,0));\n    if now-at>=2.0{used=crate::downloads::used_bytes();ui.data_mut(|d|d.insert_temp(id,(now,used)));}\n    ui.label(format!(\"{:.2} GB utilizados de {} GB\",used as f64/1e9,limit));\n    ui.add(egui::ProgressBar::new((used as f64/(limit as f64*1e9)).clamp(0.,1.) as f32));\n    ui.label(\"Al alcanzar el límite no se guardan archivos nuevos; no se borran canciones automáticamente.\");\n    divider(ui);\n    ui.checkbox(&mut app.mobile_auto_download,\"Descargar canciones escuchadas (20 s)\");\n    ui.label(\"Actívalo solo para música que tienes autorización de guardar. No descarga archivos duplicados.\");\n    divider(ui);\n}\n"

# Music Mha: mobile presentation, local listening statistics and bounded downloads.
cargo = root / "Cargo.toml"
s = cargo.read_text()
s = change(s, 'label = "YTM Rust"', 'label = "Music Mha"')
cargo.write_text(s)
main = root / "src/main.rs"
s = main.read_text()
s = change(s, 'static ANDROID_DATA_DIR: OnceLock<std::path::PathBuf> = OnceLock::new();', '''static ANDROID_DATA_DIR: OnceLock<std::path::PathBuf> = OnceLock::new();
#[cfg(target_os = "android")]
static ANDROID_EXTERNAL_DIR: OnceLock<std::path::PathBuf> = OnceLock::new();''')
s = change(s, '    let _ = ANDROID_DATA_DIR.set(path);', '    let _ = ANDROID_DATA_DIR.set(path);\n    if let Some(p) = app.external_data_path() { let _ = ANDROID_EXTERNAL_DIR.set(p); }')
s = change(s, '    let run = eframe::run_native(\n        "ytm-rs",', '    let run = eframe::run_native(\n        "Music Mha",')
main.write_text(s)

# Keep existing index and files, but validate stored Android folder paths and
# enforce a byte quota before committing each file, including final tags.
downloads = root / "src/downloads.rs"
s = downloads.read_text()
s = change(s, 'st.folder = if cfg!(target_os = "android") || folder.is_empty() { default_folder() } else { PathBuf::from(folder) };', '''st.folder = if folder.is_empty() { default_folder() } else { PathBuf::from(folder) };
    #[cfg(target_os = "android")]
    if !allowed_folder(&st.folder) { st.folder = default_folder(); }''')
s = change(s, '    std::fs::create_dir_all(&folder)?;\n    // Opus comes as WebM', '''    let folder = if cfg!(target_os = "android") && per_list() {
        // Existing entries stay where they are so a re-save doesn't orphan a file.
        if let Some((path,_)) = &mine {
            path.parent().map(Path::to_path_buf).unwrap_or(folder)
        } else {
            let artist = safe_name(t.artists.first().map(|a|a.name.as_str()).unwrap_or("Artista desconocido"),90);
            let album = safe_name(t.album.as_ref().map(|a|a.name.as_str()).unwrap_or("Sin álbum"),90);
            folder_for_artist_album(&root,&artist,&album)
        }
    } else { folder };
    std::fs::create_dir_all(&folder)?;
    // Opus comes as WebM''')
# Root is moved by the existing None branch, so retain a clone before that match.
s = change(s, '(None, None) => (root, None),', '(None, None) => (root.clone(), None),')
s = change(s, '    std::fs::write(&part, &audio)?;\n    let tagged = match ext {', '''    let replacing=if mine.as_ref()==Some(&path){std::fs::metadata(&path).map_or(0,|m|m.len())}else{0};
    mha_quota(audio.len() as u64,replacing)?;
    std::fs::write(&part, &audio)?;
    let tagged = match ext {''')
s = change(s, '    std::fs::rename(&part, &path)?;\n    drop(_writing);', '''    if let Err(e)=mha_quota(std::fs::metadata(&part)?.len(),replacing){
        let _=std::fs::remove_file(&part);
        return Err(e);
    }
    std::fs::rename(&part, &path)?;
    drop(_writing);''')
downloads.write_text(s+MHA_STORAGE+'''
fn folder_for_artist_album(root:&Path,artist:&str,album:&str)->PathBuf{
    root.join(if artist.is_empty(){"Artista desconocido"}else{artist}).join(if album.is_empty(){"Sin álbum"}else{album})
}
''')
(root / "src/ui/mobile_stats.rs").write_text(MHA_STATS)
mod = root / "src/ui/mod.rs"
s = mod.read_text()
s = change(s, 'mod playback;', 'mod playback;\nmod mobile_stats;')
s = change(s, '    Downloads,\n}\n\nimpl LibTab', '    Downloads,\n    Top100,\n}\n\nimpl LibTab')
s = change(s, 'const ALL: [Self; 9]', 'const ALL: [Self; 10]')
s = change(s, 'Self::History, Self::Uploads, Self::Downloads,', 'Self::History, Self::Uploads, Self::Downloads, Self::Top100,')
s = change(s, '            Self::Downloads => crate::tr!("settings-downloads"),', '            Self::Downloads => crate::tr!("settings-downloads"),\n            Self::Top100 => "Top 100",')
s = change(s, 'Page::Library(t) if !logged_in && *t != LibTab::Downloads => Page::Home,', 'Page::Library(t) if !logged_in && !matches!(t, LibTab::Downloads|LibTab::Top100) => Page::Home,')
s = change(s, 'pub struct App {', 'pub struct App {\n    mobile_stats: mobile_stats::Stats,\n    mobile_auto_download: bool,')
s = change(s, '        let mut app = Self {', '''        let mobile_stats=mobile_stats::Stats::load(backend.data_dir().join("mha-listening.json"));
        crate::downloads::set_limit_gb(get("mha_limit_gb").and_then(|v|v.parse().ok()).unwrap_or(50));
        let mut app = Self {
            mobile_stats,
            mobile_auto_download: get("mha_auto_download").is_some_and(|v|v=="1"),''')
s = change(s, 'get("download_folder_per_list").is_some_and(|v| v == "1"),', 'get("download_folder_per_list").map_or(cfg!(target_os = "android"),|v|v=="1"),')
s = change(s, '            Page::Library(_) if self.logged_in => Some(Req::Library),', '            Page::Library(LibTab::Top100) => None,\n            Page::Library(_) if self.logged_in => Some(Req::Library),')
s = change(s, '            Page::Library(LibTab::Downloads) => true,', '            Page::Library(LibTab::Downloads | LibTab::Top100) => true,')
s = change(s, '        self.pump(ctx, now);', '''        self.pump(ctx, now);
        #[cfg(target_os = "android")]
        {
            let track=self.current().cloned();
            let active=self.playing()&&self.audio.status.started(self.generation)&&!self.buffering&&self.resume_at.is_none()&&self.seek_drag.is_none();
            let pos=self.audio.status.position().as_millis() as u64;
            if let Some(t)=self.mobile_stats.tick(track,self.generation,pos,active){
                if self.mobile_auto_download && !crate::downloads::is_listed(&t) && !self.jam.guest(){
                    self.actions.push(Action::Download(t));
                }
            }
        }''')
s = change(s, '        storage.set_string("download_folder_per_list", b(crate::downloads::per_list()));', '''        storage.set_string("download_folder_per_list", b(crate::downloads::per_list()));
        storage.set_string("mha_limit_gb",crate::downloads::limit_gb().to_string());
        storage.set_string("mha_auto_download",b(self.mobile_auto_download));''')
s = change(s, 'return if self.np_open && self.current().is_some() { 128.0 } else { 76.0 };', 'return if self.mobile_inline_player() { 0.0 } else if self.np_open && self.current().is_some() { 128.0 } else { 76.0 };')
s = change(s, '    fn bar_height(&self) -> f32 {', '''    fn mobile_inline_player(&self)->bool {
        cfg!(target_os="android") && self.np_open && self.current().is_some() && self.np_tab != NpTab::Lyrics && self.shown_video().is_none()
    }
    fn bar_height(&self) -> f32 {''')
s = change(s, '        if !self.fullscreen {\n            let pages = theme::set_mode(&ctx, bar_light);', '        if !self.fullscreen && !self.mobile_inline_player() {\n            let pages = theme::set_mode(&ctx, bar_light);')
mod.write_text(s)

playback = root / "src/ui/playback.rs"
s = playback.read_text()
s = change(s, '        let swap = std::mem::take(&mut self.resume_as_song) || swap;', '        let swap = std::mem::take(&mut self.resume_as_song) || swap;\n        if report && !swap && at.is_zero() { self.mobile_stats.reset(); }')
s = change(s, '        self.generation = generation;', '        self.generation = generation;\n        self.mobile_stats.reset();')
playback.write_text(s)
find = root / "src/ui/find.rs"
s = find.read_text()
s = change(s, 'let w = ui.available_width().min(BOX_W);', 'let w = if cfg!(target_os="android") {ui.available_width()} else {ui.available_width().min(BOX_W)};')
s = change(s, '        Page::Library(LibTab::Downloads) => "downloads",', '        Page::Library(LibTab::Downloads) => "downloads",\n        Page::Library(LibTab::Top100) => "mha-top100",')
find.write_text(s)

# Use compact action icons only within song lists, keeping original actions.
widgets = root / "src/ui/widgets.rs"
s = widgets.read_text()
s = change(s, 'pub fn pill(ui: &mut Ui, label: &str, glyph: Option<char>, primary: bool) -> Response {\n', '''pub fn pill(ui: &mut Ui, label: &str, glyph: Option<char>, primary: bool) -> Response {
    if let Some(w)=compact_width(ui) { return compact_button(ui,w,label,glyph.unwrap_or(icon::LIST_PLUS),primary); }
''')
s = change(s, 'pub fn more_pill(ui: &mut Ui, name: &str) -> Response {\n', '''pub fn more_pill(ui: &mut Ui, name: &str) -> Response {
    if let Some(w)=compact_width(ui) {return compact_button(ui,w,name,icon::ELLIPSIS_VERTICAL,false);}
''')
widgets.write_text(s+MHA_COMPACT)

pages = root / "src/ui/pages.rs"
s = pages.read_text()
s = change(s, 'let resp = pill(ui, &label, None, false);', 'let glyph = widgets::compact_active(ui).then_some(icon::LIST_MINUS);\n    let resp = pill(ui, &label, glyph, false);')
s = change(s, 'let resp = ui.add_enabled_ui(!busy, |ui| pill(ui, &label, None, false)).inner;', 'let resp = ui.add_enabled_ui(!busy, |ui| {let glyph=widgets::compact_active(ui).then_some(icon::LIST_MINUS);pill(ui, &label, glyph, false)}).inner;')
# Sorting joins the existing action row; the find box is below it at full width.
s = change(s, '        ui.vertical(|ui| {\n            match page {\n                Page::Playlist(id) if !saved.is_empty() => saved_sort_pill(ui, find, page, id, saved, busy, sorting, acts),\n                _ => sort_pill(ui, find, page),\n            }\n            find_field(ui, find, sel, page, tracks);\n        });', '        find_field(ui, find, sel, page, tracks);')
s = change(s, '                    let target = if is_album { Target::Album(id.to_owned()) } else { Target::Playlist(id.to_owned()) };\n                    play_pill', '''                    let target = if is_album { Target::Album(id.to_owned()) } else { Target::Playlist(id.to_owned()) };
                    let has_sort=!find.holding(page)&&(!c.sorts.is_empty()||!sort_options(page).is_empty());
                    if mobile {
                        let save=app.logged_in&&!matches!(id,"LM"|"SE")&&(if is_album{c.save_id.is_some()}else{!c.owned});
                        let n=3+2*usize::from(!tracks.is_empty())+usize::from(save)+usize::from(run.is_some()||downloaded||!tracks.is_empty())+usize::from(has_sort);
                        widgets::compact_begin(ui,n);
                    }
                    play_pill''')
# End of the more menu, before the row closes.
s = change(s, '                    });\n                });\n                if beside {\n                    find_tools(ui, find, selection, page, tracks, &c.sorts, busy, sorting, acts, true);', '''                    });
                    if mobile {
                        if has_sort {
                            match page{
                                Page::Playlist(id) if !c.sorts.is_empty()=>saved_sort_pill(ui,find,page,id,&c.sorts,busy,sorting,acts),
                                _=>sort_pill(ui,find,page),
                            }
                        }
                        widgets::compact_end(ui);
                    }
                });
                if beside {
                    find_tools(ui, find, selection, page, tracks, &c.sorts, busy, sorting, acts, true);''')
s = change(s, 'let beside = full >= BUTTONS_W + tools_w;', 'let beside = !mobile && full >= BUTTONS_W + tools_w;')
s = change(s, '        Page::Library(LibTab::Downloads) => (crate::tr!("ui-newest-first"), true),', '        Page::Library(LibTab::Downloads) => (crate::tr!("ui-newest-first"), true),\n        Page::Library(LibTab::Top100) => ("Más escuchadas",false),')
s = change(s, '        Page::Library(LibTab::Downloads) => app.downloads.as_deref().map(|d| (d, false)),', '        Page::Library(LibTab::Downloads) => app.downloads.as_deref().map(|d| (d, false)),\n        Page::Library(LibTab::Top100) => Some((app.mobile_stats.top.as_slice(),false)),')
s = change(s, 'if !app.logged_in && tab != LibTab::Downloads {', 'if !app.logged_in && !matches!(tab,LibTab::Downloads|LibTab::Top100) {')
s = change(s, 'LibTab::Songs | LibTab::Saved | LibTab::History | LibTab::Uploads | LibTab::Downloads => unreachable!(),', 'LibTab::Songs | LibTab::Saved | LibTab::History | LibTab::Uploads | LibTab::Downloads | LibTab::Top100 => unreachable!(),')
s = change(s, '                    LibTab::Downloads=>(icon::DOWNLOAD,t.label()),', '                    LibTab::Downloads=>(icon::DOWNLOAD,t.label()),\n                    LibTab::Top100=>(icon::HISTORY,t.label()),')
s = change(s, '    match tab {\n        LibTab::History => {', '''    match tab {
        LibTab::Top100 => {
            ui.label(RichText::new("Mis Top 100").font(theme::bold(22.0)).color(theme::text()));
            ui.label(format!("{} canciones · Clasificación local",app.mobile_stats.top.len()));
            let songs=app.mobile_stats.top.clone();
            if songs.is_empty(){ui.label("Escucha una canción durante 20 segundos para comenzar.");return;}
            mha_list_tools(ui,&mut app.find,&mut app.selection,&app.page,&songs,&mut app.actions);
            ui.add_space(8.0);
            list(ui,&rows,&app.liked,&songs,true,|i,_|Some(i+1),ListCtx{sel:&mut app.selection,find:&app.find,drag:&mut app.row_drag,movable:false,page:&app.page,own:false},&mut app.actions);
        }
        LibTab::History => {''')
# The history row has an expression closure (no braces), unlike the other
# library rows. Accept exactly one of the known layout variants.
history_rows = [
    '            ui.horizontal(|ui| find_box_right(ui, &mut app.find, &mut app.selection, &app.page, h));',
    '            ui.horizontal_wrapped(|ui| find_box_right(ui, &mut app.find, &mut app.selection, &app.page, h));',
]
history_matches = [row for row in history_rows if s.count(row) == 1]
if len(history_matches) != 1:
    raise RuntimeError("Unexpected history row: expected one layout variant")
history_row = history_matches[0]
s = change(s, history_row, '            if cfg!(target_os="android"){mha_list_tools(ui,&mut app.find,&mut app.selection,&app.page,h,&mut app.actions);}else{' + history_row.strip() + '}')
# Existing library rows are still available to desktop. On Android use one
# compact row and a full-width find field for downloads, liked and saved songs.
a=s.index('        LibTab::Downloads => {\n            let Some(songs)')
b=s.index('            // Side by side',a)
old=s[a:b]
start=old.index('            ui.horizontal_wrapped(')
s=s[:a]+old[:start]+'''            if cfg!(target_os="android"){
                mha_list_tools(ui,&mut app.find,&mut app.selection,&app.page,songs,&mut app.actions);
            }else{
'''+old[start:]+'''            }
'''+s[b:]
a=s.index('            if !liked.is_empty() {',s.index('        LibTab::Songs | LibTab::Saved => {'))
b=s.index('            list(ui, &rows, &app.liked, liked,',a)
old=s[a:b]
s=s[:a]+'''            if cfg!(target_os="android"){
                mha_list_tools(ui,&mut app.find,&mut app.selection,&app.page,liked,&mut app.actions);
            }else{
'''+old+'''            }
'''+s[b:]
a=s.index('        LibTab::Uploads => {',s.index('fn library(app:'))
b=s.index('            ui.add_space(6.0);',a)
old=s[a:b]; start=old.index('            ui.horizontal_wrapped(')
s=s[:a]+old[:start]+'''            if cfg!(target_os="android"){
                if let Some(up)=&app.uploads{
                    mha_list_tools(ui,&mut app.find,&mut app.selection,&app.page,up,&mut app.actions);
                }
            }else{
'''+old[start:]+'''            }
'''+s[b:]
# Remove desktop-only categories in both navigation and search.
s = change(s, '            for &tab in tabs {\n                let selected', '            for &tab in tabs {\n                if mha_desktop_setting(tab){continue;}\n                let selected')
s = change(s, '                for tab in SettingsTab::ALL {\n                    FILTER', '                for tab in SettingsTab::ALL {\n                    if mha_desktop_setting(tab){continue;}\n                    FILTER')
s = change(s, 'fn settings_tab(app: &mut App, ui: &mut Ui, tab: SettingsTab) {\n', 'fn settings_tab(app: &mut App, ui: &mut Ui, tab: SettingsTab) {\n    if mha_desktop_setting(tab){return;}\n')
s = change(s, '            settings_window(app, ui);', '            if !cfg!(target_os="android"){settings_window(app, ui);}')
s = change(s, '            settings_updates(app, ui);', '            if !cfg!(target_os="android"){settings_updates(app, ui);}')
s = change(s, '        let folder = crate::downloads::folder().display().to_string();\n        setting_row(ui, tr!("settings-download-folder"), Some(&folder), |ui| {', '''        #[cfg(target_os="android")]
        mha_download_settings(app,ui);
        #[cfg(not(target_os="android"))]
        {
        let folder = crate::downloads::folder().display().to_string();
        setting_row(ui, tr!("settings-download-folder"), Some(&folder), |ui| {''')
s = change(s, '        });\n        divider(ui);\n        setting_row(ui, tr!("settings-download-liked"),', '        });\n        }\n        divider(ui);\n        setting_row(ui, tr!("settings-download-liked"),')
s = change(s, 'setting_row(ui, tr!("settings-folder-per-list"), Some(tr!("settings-folder-per-list-desc")), |ui| {', 'setting_row(ui, if cfg!(target_os="android"){"Carpetas por artista y álbum"}else{tr!("settings-folder-per-list")}, Some(if cfg!(target_os="android"){"Artista / Álbum / Canción (nuevas descargas)"}else{tr!("settings-folder-per-list-desc")}), |ui| {')
pages.write_text(s+MHA_LIST_TOOLS+MHA_SETTINGS)

# Scrollable player: artwork, actions, animated transport and the original
# queue are in the same vertical scroll area. Lyrics keep a fixed transport.
shell = root / "src/ui/shell.rs"
s = shell.read_text()
s = change(s, 'fn mobile_full_transport(app: &mut App, ui: &mut Ui) {','pub(super) fn mobile_full_transport(app: &mut App, ui: &mut Ui) {')
a=s.index('pub fn queue_list(')
b=s.index('\n}',a)+2
part=s[a:b]
part=change(part,'    area.show(ui, |ui| {','    let mut draw = |ui: &mut Ui| {')
part=change(part,'    });\n    ui.data_mut(|d| d.insert_temp(egui::Id::unique("in-queue"), false));','    };\n    if salt=="android-player-scroll" { draw(ui); } else { area.show(ui,draw); }\n    ui.data_mut(|d| d.insert_temp(egui::Id::unique("in-queue"), false));')
s=s[:a]+part+s[b:]
shell.write_text(s)
np = root / "src/ui/nowplaying.rs"
s = np.read_text()
s = change(s,'            if t >= 1.0 {\n                super::bar_swipe::swipe(app, ctx, rect, "now-playing", Some(sheet_id));','            if t >= 1.0 && !cfg!(target_os="android") {\n                super::bar_swipe::swipe(app, ctx, rect, "now-playing", Some(sheet_id));')
# Map former queue-tab requests to the new position below the transport.
s = change(s, '        let head = Rect::from_min_size(area.min, vec2(area.width(), 88.0));', '''        if app.np_tab==NpTab::UpNext{
            app.np_tab=NpTab::Art;
            ui.data_mut(|d|d.insert_temp(egui::Id::unique("mha-scroll-queue"),true));
        }
        let head = Rect::from_min_size(area.min, vec2(area.width(), 88.0));''')
a=s.index('            for (tab, label) in [(NpTab::Art, if crate::i18n::current()')
b=s.index('                if ui.selectable_label',a)
s=s[:a]+'''            for (tab, label) in [(NpTab::Art, if crate::i18n::current().starts_with("es") {"Reproductor"}else{"Player"}),(NpTab::Lyrics,crate::tr!("settings-lyrics"))] {
'''+s[b:]
s = change(s, '                _=>app.np_tab=NpTab::UpNext,', '                _=>{app.np_tab=NpTab::Art;ui.data_mut(|d|d.insert_temp(egui::Id::unique("mha-scroll-queue"),true));},')
s = change(s, '        let side=(w-42.0).min(content.height()-162.0).max(48.0).min(w);\n        child.vertical_centered(|ui|{', '''        let side=(w*0.72).min(250.0).max(48.0).min(w);
        egui::ScrollArea::vertical().id_salt("mha-player-scroll").auto_shrink(false).show(&mut child,|child|{
        child.vertical_centered(|ui|{''')
s = change(s, '            ui.add_space(((content.height()-side-150.0)*0.35).clamp(0.0,32.0));', '            ui.add_space(6.0);')
s = change(s, '        mobile_song_actions(app,&mut child,track);\n        return;', '''        mobile_song_actions(app,child,track);
        child.add_space(4.0);
        let (transport,_)=child.allocate_exact_size(vec2(child.available_width(),113.0),Sense::hover());
        let mut bar=child.new_child(egui::UiBuilder::new().max_rect(transport));
        bar.set_clip_rect(transport.intersect(child.clip_rect()));
        super::shell::mobile_full_transport(app,&mut bar);
        child.add_space(12.0);
        child.separator();
        child.add_space(6.0);
        let title=child.label(egui::RichText::new(crate::tr!("ui-up-next")).font(theme::bold(20.0)).color(theme::text()));
        let jump=child.data(|d|d.get_temp::<bool>(egui::Id::unique("mha-scroll-queue"))).unwrap_or(false);
        if jump{title.scroll_to_me(Some(egui::Align::Min));child.data_mut(|d|d.insert_temp(egui::Id::unique("mha-scroll-queue"),false));}
        super::shell::queue_list(app,child,"android-player-scroll");
        child.add_space(20.0);
        });
        return;''')
# Only use the desktop fallback on tiny or landscape windows where the fixed
# transport is still present; the normal portrait path is entirely scrollable.
s = change(s, '    if content.height()<120.0 || (content.width()>content.height()*1.65 && app.np_tab==NpTab::Art){', '    if !app.mobile_inline_player() && (content.height()<120.0 || (content.width()>content.height()*1.65 && app.np_tab==NpTab::Art)){')
np.write_text(s)

# Music Mha: native media lifecycle and folder selection
MHA_ACTIVITY = "package com.hacktex.ytmrs.port;\nimport android.app.*;\nimport android.content.*;\nimport android.net.Uri;\nimport android.os.*;\nimport android.os.storage.*;\nimport android.provider.*;\nimport java.io.*;\nimport java.nio.file.*;\nimport org.json.JSONObject;\n\npublic class MhaActivity extends NativeActivity {\n    private final Handler handler=new Handler(Looper.getMainLooper());\n    private boolean visible=false, picking=false;\n    static volatile boolean closing=false;\n    static synchronized void closeTask(Context c){\n        if(closing)return;closing=true;\n        MhaMediaService.diag(c,\"explicit_task_close\");\n        // Journal is persisted on every queue transition. Never remove it on close.\n        File dir=c.getFilesDir();\n        new File(dir,\"mha-media.json\").delete();\n        new File(dir,\"mha-download-state.json\").delete();\n        File commands=new File(dir,\"mha-media-commands\");\n        File[] pending=commands.listFiles();if(pending!=null)for(File p:pending)if(p.getName().endsWith(\".cmd\"))p.delete();\n        c.stopService(new Intent(c,MhaMediaService.class));c.stopService(new Intent(c,MhaDownloadService.class));\n        NotificationManager nm=c.getSystemService(NotificationManager.class);if(nm!=null)nm.cancelAll();\n        // NativeActivity and Rust share this process. Stop the remaining native audio\n        // thread as well; a new launch must create a fresh engine, not reuse an orphan.\n        new Handler(Looper.getMainLooper()).postDelayed(()->{if(closing)android.os.Process.killProcess(android.os.Process.myPid());},150);\n    }\n    @Override protected void onCreate(Bundle state){\n        closing=false;\n        File dir=getFilesDir();new File(dir,\"mha-media.json\").delete();new File(dir,\"mha-download-state.json\").delete();\n        File[] stale=new File(dir,\"mha-media-commands\").listFiles();if(stale!=null)for(File p:stale)if(p.getName().endsWith(\".cmd\"))p.delete();\n        super.onCreate(state);MhaMediaService.diag(this,\"activity_create_fresh\");\n    }\n    private static final int PICK=715, ALL=716, EXPORT=717;\n    private File pending;\n    private File file(String n){return new File(getFilesDir(),n);}\n    private void result(String path,String error){\n        try {\n            JSONObject o=new JSONObject().put(\"path\",path).put(\"error\",error);\n            MhaMediaService.atomic(file(\"mha-folder-result.json\"),o.toString());\n        }catch(Exception e){android.util.Log.e(\"MusicMha\",\"Folder result\",e);}\n    }\n    private boolean writable(File dir){\n        try{\n            if(!dir.isDirectory())return false;\n            File test=File.createTempFile(\"mha-probe-\", \".m4a\",dir);\n            try(FileOutputStream out=new FileOutputStream(test)){out.write(0);out.getFD().sync();}\n            return test.delete();\n        }catch(Exception e){return false;}\n    }\n    private File pathFor(Uri uri)throws Exception{\n        if(!\"com.android.externalstorage.documents\".equals(uri.getAuthority()))throw new IOException(\"Selecciona una carpeta local del teléfono, SD o USB.\");\n        String id=DocumentsContract.getTreeDocumentId(uri);\n        int colon=id.indexOf(':');\n        if(colon<0)throw new IOException(\"Ubicación no compatible.\");\n        String volume=id.substring(0,colon), rel=id.substring(colon+1);\n        if(rel.isEmpty())throw new IOException(\"Selecciona una subcarpeta, no la raíz.\");\n        File base=null;\n        if(\"primary\".equalsIgnoreCase(volume))base=Environment.getExternalStorageDirectory();\n        else if(Build.VERSION.SDK_INT>=30){\n            StorageManager sm=getSystemService(StorageManager.class);\n            for(StorageVolume v:sm.getStorageVolumes())if(volume.equalsIgnoreCase(v.getUuid())){base=v.getDirectory();break;}\n        }else base=new File(\"/storage\",volume);\n        if(base==null)throw new IOException(\"El almacenamiento no está disponible.\");\n        File dest=new File(base,rel).getCanonicalFile();\n        String root=base.getCanonicalPath(), p=dest.getPath();\n        if(!p.startsWith(root+\"/\")||p.startsWith(root+\"/Android/data\")||p.startsWith(root+\"/Android/obb\"))\n            throw new IOException(\"Android protege esa ubicación.\");\n        return dest;\n    }\n    private void chosen(File dir){\n        if(writable(dir)){result(dir.getPath(),\"\");pending=null;return;}\n        if(Build.VERSION.SDK_INT>=30&&!Environment.isExternalStorageManager()){\n            pending=dir;\n            new AlertDialog.Builder(this).setTitle(\"Permiso para guardar música\")\n                .setMessage(\"El selector de Android no concede acceso directo a archivos en esta carpeta. Si deseas utilizarla con el reproductor actual, puedes autorizar el acceso a todos los archivos en Ajustes. Es opcional; Music Mha solo usará la carpeta que seleccionaste.\")\n                .setNegativeButton(\"Cancelar\",(d,w)->{pending=null;result(\"\",\"No se cambió la carpeta.\");})\n                .setPositiveButton(\"Abrir ajustes\",(d,w)->{\n                    try{startActivityForResult(new Intent(Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION,Uri.parse(\"package:\"+getPackageName())),ALL);}\n                    catch(Exception e){pending=null;result(\"\",\"No se pudo abrir el permiso.\");}\n                }).setOnCancelListener(d->{pending=null;result(\"\",\"No se cambió la carpeta.\");}).show();\n        }else result(\"\",\"Android no permite escribir directamente en esa carpeta. Selecciona otra.\");\n    }\n    private void pick(){\n        if(picking)return;\n        picking=true;\n        try{\n            Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE);\n            i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION|Intent.FLAG_GRANT_WRITE_URI_PERMISSION|Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION|Intent.FLAG_GRANT_PREFIX_URI_PERMISSION);\n            String last=getPreferences(0).getString(\"tree\",null);\n            if(last!=null&&Build.VERSION.SDK_INT>=26)i.putExtra(DocumentsContract.EXTRA_INITIAL_URI,Uri.parse(last));\n            startActivityForResult(i,PICK);\n        }catch(Exception e){picking=false;result(\"\",\"No se pudo abrir el selector de carpetas.\");}\n    }\n    @Override protected void onActivityResult(int req,int code,Intent data){\n        super.onActivityResult(req,code,data);\n        if(req==PICK){\n            picking=false;\n            if(code!=RESULT_OK||data==null||data.getData()==null){result(\"\",\"\");return;}\n            try{\n                Uri uri=data.getData();\n                int flags=data.getFlags()&(Intent.FLAG_GRANT_READ_URI_PERMISSION|Intent.FLAG_GRANT_WRITE_URI_PERMISSION);\n                getContentResolver().takePersistableUriPermission(uri,flags);\n                getPreferences(0).edit().putString(\"tree\",uri.toString()).apply();\n                chosen(pathFor(uri));\n            }catch(Exception e){result(\"\",e.getMessage()==null?\"Carpeta no compatible.\":e.getMessage());}\n        }else if(req==EXPORT&&code==RESULT_OK&&data!=null&&data.getData()!=null){\n            try(InputStream in=new FileInputStream(file(\"mha-export-log.txt\"));OutputStream out=getContentResolver().openOutputStream(data.getData())){if(out!=null){byte[] b=new byte[8192];int n;while((n=in.read(b))!=-1)out.write(b,0,n);}}catch(Exception e){android.widget.Toast.makeText(this,\"No se pudo exportar\",0).show();}\n        }else if(req==ALL&&pending!=null){\n            File dir=pending;pending=null;\n            if(writable(dir))result(dir.getPath(),\"\");else result(\"\",\"Permiso no concedido o carpeta inaccesible.\");\n        }\n    }\n    private boolean askedNotifications=false;\n    private void ensureDownloads(){\n        if(closing)return;\n        try{\n            JSONObject s=MhaMediaService.read(file(\"mha-download-state.json\"));\n            if(s!=null&&s.optInt(\"active\")+s.optInt(\"pending\")>0){\n                if(Build.VERSION.SDK_INT>=33&&!askedNotifications&&checkSelfPermission(\"android.permission.POST_NOTIFICATIONS\")!=android.content.pm.PackageManager.PERMISSION_GRANTED&&visible){\n                    askedNotifications=true;requestPermissions(new String[]{\"android.permission.POST_NOTIFICATIONS\"},718);\n                }\n                if(!MhaDownloadService.running)startForegroundService(new Intent(this,MhaDownloadService.class));\n            }\n        }catch(Exception e){MhaMediaService.diag(this,\"download_service_start_failed\");}\n    }\n    private void handleLaunch(Intent i){\n        if(i!=null&&i.getBooleanExtra(\"mhaDownloads\",false)){\n            MhaMediaService.sendCommand(this,\"open_downloads\");\n            i.removeExtra(\"mhaDownloads\");\n        }\n    }\n    @Override protected void onNewIntent(Intent i){super.onNewIntent(i);setIntent(i);handleLaunch(i);}\n    private void ensureService(){\n        if(closing)return;\n        try{\n            JSONObject s=MhaMediaService.read(file(\"mha-media.json\"));\n            if(s!=null&&s.optBoolean(\"active\")&&System.currentTimeMillis()-s.optLong(\"updated\")<15000&&!MhaMediaService.foreground)\n                startForegroundService(new Intent(this,MhaMediaService.class));\n        }catch(Exception e){android.util.Log.w(\"MusicMha\",\"Media service start\",e);}\n    }\n    private final Runnable poll=new Runnable(){public void run(){\n        if(!visible)return;\n        ensureService();\n        ensureDownloads();\n        if(file(\"mha-pick-folder\").delete())pick();\n        if(file(\"mha-export-request\").delete()){\n            Intent i=new Intent(Intent.ACTION_CREATE_DOCUMENT).setType(\"text/plain\").addCategory(Intent.CATEGORY_OPENABLE).putExtra(Intent.EXTRA_TITLE,\"Music-Mha-diagnostico.txt\");\n            try{startActivityForResult(i,EXPORT);}catch(Exception ignored){}\n        }\n        handler.postDelayed(this,250);\n    }};\n    @Override protected void onResume(){super.onResume();MhaMediaService.diag(this,\"activity_resume\");handleLaunch(getIntent());file(\"mha-background\").delete();visible=true;handler.removeCallbacks(poll);handler.post(poll);}\n    @Override protected void onPause(){ensureService();ensureDownloads();MhaMediaService.diag(this,\"activity_pause\");try{file(\"mha-background\").createNewFile();}catch(Exception ignored){}visible=false;handler.removeCallbacks(poll);super.onPause();}\n    @Override protected void onDestroy(){handler.removeCallbacks(poll);if(isFinishing()&&!isChangingConfigurations()){MhaMediaService.diag(this,\"activity_finished\");closeTask(this);}super.onDestroy();}\n}\n"
MHA_SERVICE = "package com.hacktex.ytmrs.port;\nimport android.app.*;\nimport android.content.*;\nimport android.graphics.*;\nimport android.media.session.*;\nimport android.media.AudioManager;\nimport android.media.AudioAttributes;\nimport android.media.AudioFocusRequest;\nimport android.media.AudioDeviceCallback;\nimport android.media.AudioDeviceInfo;\nimport android.service.media.MediaBrowserService;\nimport android.media.browse.MediaBrowser;\nimport android.media.MediaDescription;\nimport android.net.Uri;\nimport java.util.*;\nimport org.json.JSONArray;\nimport android.os.*;\nimport java.io.*;\nimport java.net.*;\nimport java.nio.charset.StandardCharsets;\nimport java.nio.file.*;\nimport java.util.concurrent.*;\nimport org.json.JSONObject;\n\npublic class MhaMediaService extends MediaBrowserService {\n    static volatile boolean running=false,foreground=false;\n    static final int ID=7151;\n    static final String CHANNEL=\"mha_playback\";\n    private final Handler h=new Handler(Looper.getMainLooper());\n    private final ExecutorService artwork=Executors.newSingleThreadExecutor();\n    private MediaSession session;\n    private PowerManager.WakeLock wake;\n    private String track=\"\", artUrl=\"\";\n    private Bitmap cover;\n    private JSONObject current;\n    private boolean lastPlaying=false, started=false;\n    private long pausedSince=0, lastUpdate=0;\n    private final String commandToken=UUID.randomUUID().toString();\n    static void atomic(File file,String s)throws Exception{\n        File tmp=new File(file.getParentFile(),file.getName()+\".tmp\");\n        Files.write(tmp.toPath(),s.getBytes(StandardCharsets.UTF_8));\n        Files.move(tmp.toPath(),file.toPath(),StandardCopyOption.REPLACE_EXISTING,StandardCopyOption.ATOMIC_MOVE);\n    }\n    static JSONObject read(File f){try{return new JSONObject(new String(Files.readAllBytes(f.toPath()),StandardCharsets.UTF_8));}catch(Exception e){return null;}}\n    static synchronized void diag(Context context,String event){\n        try{\n            File f=new File(context.getFilesDir(),\"mha-android-log.txt\");\n            if(f.length()>256*1024)f.delete();\n            try(FileOutputStream out=new FileOutputStream(f,true)){out.write((System.currentTimeMillis()+\" UTC-ms | \"+event+\"\\n\").getBytes(StandardCharsets.UTF_8));}\n        }catch(Exception ignored){}\n    }\n    private void command(String c){sendCommand(this,c);}\n    static void sendCommand(Context context,String c){\n        try{\n            File dir=new File(context.getFilesDir(),\"mha-media-commands\");dir.mkdirs();\n            atomic(new File(dir,String.format(java.util.Locale.ROOT,\"%019d.cmd\",System.nanoTime())),c);\n        }catch(Exception e){android.util.Log.e(\"MusicMha\",\"Media command\",e);}\n    }\n    private PendingIntent control(String cmd,int id){\n        return PendingIntent.getService(this,id,new Intent(this,MhaMediaService.class).setAction(cmd).putExtra(\"mhaToken\",commandToken),PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);\n    }\n    private PendingIntent launch(){\n        return PendingIntent.getActivity(this,0,new Intent(this,MhaActivity.class).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP|Intent.FLAG_ACTIVITY_CLEAR_TOP),PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);\n    }\n    private AudioManager audio;\n    private AudioFocusRequest focus;\n    private boolean focusHeld=false, focusPending=false;\n    private final AudioDeviceCallback devices=new AudioDeviceCallback(){\n        @Override public void onAudioDevicesAdded(AudioDeviceInfo[] ds){\n            for(AudioDeviceInfo d:ds)if(d.isSink()){diag(MhaMediaService.this,\"output_added type=\"+d.getType());command(\"route_changed\");break;}\n        }\n        @Override public void onAudioDevicesRemoved(AudioDeviceInfo[] ds){\n            for(AudioDeviceInfo d:ds)if(d.isSink())diag(MhaMediaService.this,\"output_removed type=\"+d.getType());\n        }\n    };\n    private void requestFocus(){\n        if(focusHeld||focusPending||audio==null)return;\n        int result=audio.requestAudioFocus(focus);\n        diag(this,\"focus_request result=\"+result);\n        focusHeld=result==AudioManager.AUDIOFOCUS_REQUEST_GRANTED;\n        focusPending=result==AudioManager.AUDIOFOCUS_REQUEST_DELAYED;\n        if(!focusHeld)command(focusPending?\"focus_transient\":\"focus_loss\");\n    }\n    @Override public void onCreate(){\n        super.onCreate();running=true;\n        getSystemService(NotificationManager.class).createNotificationChannel(new NotificationChannel(CHANNEL,\"Music Mha · Reproducción\",NotificationManager.IMPORTANCE_LOW));\n        audio=getSystemService(AudioManager.class);\n        AudioAttributes attrs=new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build();\n        focus=new AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN).setAudioAttributes(attrs).setAcceptsDelayedFocusGain(true).setWillPauseWhenDucked(true)\n            .setOnAudioFocusChangeListener(change->{\n                diag(this,\"audio_focus change=\"+change);\n                if(change==AudioManager.AUDIOFOCUS_GAIN){focusHeld=true;focusPending=false;command(\"focus_gain\");}\n                else if(change==AudioManager.AUDIOFOCUS_LOSS){focusHeld=false;focusPending=false;command(\"focus_loss\");}\n                else{focusHeld=false;focusPending=true;command(\"focus_transient\");}\n            },h).build();\n        audio.registerAudioDeviceCallback(devices,h);\n        session=new MediaSession(this,\"Music Mha\");\n        session.setPlaybackToLocal(attrs);\n        session.setSessionActivity(launch());\n        session.setFlags(MediaSession.FLAG_HANDLES_MEDIA_BUTTONS|MediaSession.FLAG_HANDLES_TRANSPORT_CONTROLS);\n        session.setCallback(new MediaSession.Callback(){\n            @Override public void onPlay(){command(\"play\");}\n            @Override public void onPause(){command(\"pause\");}\n            @Override public void onSkipToNext(){command(\"next\");}\n            @Override public void onSkipToPrevious(){command(\"prev\");}\n            @Override public void onSeekTo(long at){command(\"seek:\"+Math.max(0,at));}\n            @Override public void onStop(){command(\"pause\");}\n            @Override public void onPlayFromMediaId(String id,Bundle extras){if(id!=null&&(id.startsWith(\"list:\")||id.startsWith(\"track:\")))command(id);}\n            @Override public void onPlayFromSearch(String query,Bundle extras){if(query!=null)command(\"search:\"+query);}\n        });\n        setSessionToken(session.getSessionToken());\n        session.setActive(true);\n        diag(this,\"media_session_created\");\n        session.setPlaybackState(new PlaybackState.Builder().setActions(PlaybackState.ACTION_PLAY|PlaybackState.ACTION_PLAY_FROM_MEDIA_ID|PlaybackState.ACTION_PLAY_FROM_SEARCH).setState(PlaybackState.STATE_STOPPED,0,0f).build());\n        wake=getSystemService(PowerManager.class).newWakeLock(PowerManager.PARTIAL_WAKE_LOCK,\"MusicMha:playback\");wake.setReferenceCounted(false);\n        h.post(idlePoll);\n    }\n    private Notification notification(){\n        String title=current==null?\"Music Mha\":current.optString(\"title\",\"Music Mha\");\n        String artist=current==null?\"\":current.optString(\"artist\",\"\");\n        boolean play=current!=null&&current.optBoolean(\"playing\");\n        Notification.Builder b=new Notification.Builder(this,CHANNEL).setSmallIcon(android.R.drawable.ic_media_play)\n            .setContentTitle(title).setContentText(artist).setContentIntent(launch()).setOnlyAlertOnce(true).setVisibility(Notification.VISIBILITY_PUBLIC)\n            .setCategory(Notification.CATEGORY_TRANSPORT).setOngoing(play)\n            .addAction(android.R.drawable.ic_media_previous,\"Anterior\",control(\"prev\",1))\n            .addAction(play?android.R.drawable.ic_media_pause:android.R.drawable.ic_media_play,play?\"Pausar\":\"Reproducir\",control(play?\"pause\":\"play\",2))\n            .addAction(android.R.drawable.ic_media_next,\"Siguiente\",control(\"next\",3))\n            .setStyle(new Notification.MediaStyle().setMediaSession(session.getSessionToken()).setShowActionsInCompactView(0,1,2));\n        if(cover!=null)b.setLargeIcon(cover);\n        return b.build();\n    }\n    private void metadata(){\n        if(current==null)return;\n        android.media.MediaMetadata.Builder b=new android.media.MediaMetadata.Builder()\n            .putString(android.media.MediaMetadata.METADATA_KEY_TITLE,current.optString(\"title\"))\n            .putString(android.media.MediaMetadata.METADATA_KEY_ARTIST,current.optString(\"artist\"))\n            .putString(android.media.MediaMetadata.METADATA_KEY_ALBUM,current.optString(\"album\"))\n            .putString(android.media.MediaMetadata.METADATA_KEY_MEDIA_ID,current.optString(\"id\"))\n            .putLong(android.media.MediaMetadata.METADATA_KEY_DURATION,current.optLong(\"duration\"));\n        if(cover!=null)b.putBitmap(android.media.MediaMetadata.METADATA_KEY_ALBUM_ART,cover);\n        session.setMetadata(b.build());\n    }\n    private void loadCover(String url){\n        if(url.equals(artUrl))return;\n        artUrl=url;cover=null;\n        if(!url.startsWith(\"https://\"))return;\n        artwork.submit(()->{\n            Bitmap bm=null;\n            try{\n                URLConnection c=new URL(url).openConnection();c.setConnectTimeout(5000);c.setReadTimeout(5000);\n                try(InputStream in=c.getInputStream()){bm=BitmapFactory.decodeStream(in);}\n                if(bm!=null&&(bm.getWidth()>512||bm.getHeight()>512))bm=Bitmap.createScaledBitmap(bm,512,512,true);\n            }catch(Exception ignored){}\n            final Bitmap got=bm;\n            h.post(()->{if(running&&url.equals(artUrl)){cover=got;metadata();getSystemService(NotificationManager.class).notify(ID,notification());}});\n        });\n    }\n    private final Runnable idlePoll=new Runnable(){public void run(){\n        if(!running)return;\n        if(MhaActivity.closing)return;\n        if(!started){\n            JSONObject s=read(new File(getFilesDir(),\"mha-media.json\"));\n            if(s!=null&&s.optBoolean(\"active\")&&System.currentTimeMillis()-s.optLong(\"updated\")<15000){\n                try{startForegroundService(new Intent(MhaMediaService.this,MhaMediaService.class));}\n                catch(Exception e){android.util.Log.w(\"MusicMha\",\"Cannot start car playback foreground service\",e);}\n            }\n        }\n        h.postDelayed(this,500);\n    }};\n    private final Runnable tick=new Runnable(){public void run(){\n        if(!running)return;\n        JSONObject s=read(new File(getFilesDir(),\"mha-media.json\"));\n        long now=System.currentTimeMillis();\n        if(MhaActivity.closing||s==null||!s.optBoolean(\"active\")){\n            diag(MhaMediaService.this,s==null?\"media_stop_missing_state\":!s.optBoolean(\"active\")?\"media_stop_no_track\":\"media_stop_stale_state\");\n            session.setPlaybackState(new PlaybackState.Builder().setActions(PlaybackState.ACTION_PLAY|PlaybackState.ACTION_PLAY_FROM_MEDIA_ID|PlaybackState.ACTION_PLAY_FROM_SEARCH).setState(PlaybackState.STATE_STOPPED,0,0f).build());stopForeground(STOP_FOREGROUND_REMOVE);started=false;foreground=false;if(wake.isHeld())wake.release();stopSelf();return;}\n        current=s;\n        boolean play=s.optBoolean(\"playing\"), buffering=s.optBoolean(\"buffering\");\n        if(play){requestFocus();pausedSince=0;if(!wake.isHeld())wake.acquire(10*60*1000L);}\n        else{if(focusHeld&&!focusPending){audio.abandonAudioFocusRequest(focus);focusHeld=false;}if(wake.isHeld())wake.release();if(pausedSince==0)pausedSince=now;}\n        boolean change=!track.equals(s.optString(\"id\"));\n        if(now-s.optLong(\"updated\")>20000&&now-lastUpdate>20000){diag(MhaMediaService.this,\"media_state_delayed\");lastUpdate=now;}\n        if(change){track=s.optString(\"id\");loadCover(s.optString(\"cover\"));metadata();}\n        long update=s.optLong(\"updated\");\n        if(update!=lastUpdate){\n            session.setPlaybackState(new PlaybackState.Builder()\n                .setActions(PlaybackState.ACTION_PLAY|PlaybackState.ACTION_PAUSE|PlaybackState.ACTION_PLAY_PAUSE|PlaybackState.ACTION_SKIP_TO_NEXT|PlaybackState.ACTION_SKIP_TO_PREVIOUS|PlaybackState.ACTION_SEEK_TO|PlaybackState.ACTION_STOP|PlaybackState.ACTION_PLAY_FROM_MEDIA_ID|PlaybackState.ACTION_PLAY_FROM_SEARCH)\n                .setState(buffering?PlaybackState.STATE_BUFFERING:play?PlaybackState.STATE_PLAYING:PlaybackState.STATE_PAUSED,s.optLong(\"position\"),play&&!buffering?1f:0f,SystemClock.elapsedRealtime()).build());\n            lastUpdate=update;\n        }\n        if(change||play!=lastPlaying){getSystemService(NotificationManager.class).notify(ID,notification());lastPlaying=play;}\n        h.postDelayed(this,350);\n    }};\n    @Override public int onStartCommand(Intent i,int flags,int startId){\n        if(!started){current=read(new File(getFilesDir(),\"mha-media.json\"));startForeground(ID,notification());started=true;foreground=true;h.post(tick);}\n        if(i!=null&&i.getAction()!=null&&commandToken.equals(i.getStringExtra(\"mhaToken\")))command(i.getAction());\n        return START_NOT_STICKY;\n    }\n    @Override public void onTaskRemoved(Intent root){diag(this,\"media_task_removed\");MhaActivity.closeTask(this);super.onTaskRemoved(root);}\n    private boolean trusted(String pkg,int uid){\n        if(pkg==null)return false;\n        String[] ps=getPackageManager().getPackagesForUid(uid);\n        if(ps==null||!Arrays.asList(ps).contains(pkg))return false;\n        if(uid==android.os.Process.myUid()||uid==1000)return true;\n        if(!pkg.equals(\"com.google.android.projection.gearhead\")&&!pkg.equals(\"com.google.android.googlequicksearchbox\")&&!pkg.equals(\"com.google.android.gms\")&&!pkg.equals(\"com.android.systemui\"))return false;\n        return getPackageManager().checkSignatures(pkg,\"com.google.android.gms\")==android.content.pm.PackageManager.SIGNATURE_MATCH ||\n            getPackageManager().checkSignatures(pkg,\"android\")==android.content.pm.PackageManager.SIGNATURE_MATCH;\n    }\n    @Override public BrowserRoot onGetRoot(String pkg,int uid,Bundle hints){\n        if(!trusted(pkg,uid))return null;\n        if(\"com.google.android.projection.gearhead\".equals(pkg)){diag(this,\"android_auto_connected\");command(\"route_changed\");}\n        return new BrowserRoot(\"root\",null);\n    }\n    private MediaBrowser.MediaItem item(String id,String title,String artist,String cover,boolean browse){\n        MediaDescription.Builder b=new MediaDescription.Builder().setMediaId(id).setTitle(title).setSubtitle(artist);\n        if(cover!=null&&cover.startsWith(\"https://\"))b.setIconUri(Uri.parse(cover));\n        return new MediaBrowser.MediaItem(b.build(),browse?MediaBrowser.MediaItem.FLAG_BROWSABLE:MediaBrowser.MediaItem.FLAG_PLAYABLE);\n    }\n    @Override public void onLoadChildren(String parent,Result<List<MediaBrowser.MediaItem>> result){\n        List<MediaBrowser.MediaItem> out=new ArrayList<>();\n        JSONObject data=read(new File(getFilesDir(),\"mha-car.json\"));\n        if(parent.equals(\"root\")){\n            out.add(item(\"downloads\",\"Descargas\",\"\",\"\",true));\n            out.add(item(\"favorites\",\"Favoritos\",\"\",\"\",true));\n            out.add(item(\"lists\",\"Listas de reproducción\",\"\",\"\",true));\n        }else if(data!=null){\n            JSONArray groups=data.optJSONArray(\"lists\");\n            if(parent.equals(\"lists\")&&groups!=null){\n                for(int i=0;i<groups.length();i++){JSONObject p=groups.optJSONObject(i);if(p!=null)out.add(item(p.optString(\"id\"),p.optString(\"title\"),\"\",p.optString(\"cover\"),true));}\n            }else{\n                JSONArray songs=data.optJSONArray(parent);\n                if(songs==null&&groups!=null)for(int i=0;i<groups.length();i++){JSONObject p=groups.optJSONObject(i);if(p!=null&&parent.equals(p.optString(\"id\"))){songs=p.optJSONArray(\"tracks\");break;}}\n                if(songs!=null&&songs.length()>0){\n                    out.add(item(\"list:\"+parent,\"Reproducir todo\",\"\",\"\",false));\n                    for(int i=0;i<Math.min(songs.length(),1000);i++){JSONObject t=songs.optJSONObject(i);if(t!=null)out.add(item(\"track:\"+parent+\"|\"+t.optString(\"id\"),t.optString(\"title\"),t.optString(\"artist\"),t.optString(\"cover\"),false));}\n                }\n            }\n        }\n        result.sendResult(out);\n    }\n    @Override public void onDestroy(){diag(this,\"media_service_destroyed\");running=false;foreground=false;if(audio!=null){audio.unregisterAudioDeviceCallback(devices);if(focus!=null)audio.abandonAudioFocusRequest(focus);}h.removeCallbacksAndMessages(null);artwork.shutdownNow();if(wake!=null&&wake.isHeld())wake.release();if(session!=null){session.setActive(false);session.release();}stopForeground(STOP_FOREGROUND_REMOVE);super.onDestroy();}\n\n}\n"
MHA_NATIVE_RUST = "// Android lifecycle bridge: files are private to this application UID.\nuse super::*;\nuse std::path::PathBuf;\nuse std::time::{Duration,Instant,SystemTime,UNIX_EPOCH};\n\npub(super) fn request_folder() {\n    let _=std::fs::write(crate::data_dir().join(\"mha-pick-folder\"),b\"1\");\n}\npub(super) fn poll_folder(app:&mut App){\n    let file=crate::data_dir().join(\"mha-folder-result.json\");\n    let Ok(bytes)=std::fs::read(&file) else{return};\n    let _=std::fs::remove_file(&file);\n    let Ok(v)=serde_json::from_slice::<serde_json::Value>(&bytes) else{return};\n    let err=v[\"error\"].as_str().unwrap_or(\"\");\n    if !err.is_empty(){app.toast(err.to_owned());return;}\n    let p=v[\"path\"].as_str().unwrap_or(\"\");\n    if p.is_empty(){return;}\n    let dest=PathBuf::from(p);\n    if let Err(e)=crate::downloads::select_shared_folder(dest){\n        app.toast(format!(\"No se pudo cambiar la carpeta: {e}\"));\n    }else{app.toast(\"Carpeta de descargas actualizada.\".to_owned());}\n}\npub(super) fn tick(app:&mut App,ctx:&egui::Context){\n    poll_folder(app);\n    if let Some(msg)=crate::downloads::migration_result(){app.toast(msg);}\n    let base=crate::data_dir();\n    let poll_id=egui::Id::new(\"mha-command-poll\");\n    let poll_now=Instant::now();\n    let last_poll=ctx.data(|d|d.get_temp::<Instant>(poll_id));\n    if last_poll.is_some_and(|t|poll_now.duration_since(t)<Duration::from_millis(75)){return;}\n    ctx.data_mut(|d|d.insert_temp(poll_id,poll_now));\n    let mut commands=std::fs::read_dir(base.join(\"mha-media-commands\")).into_iter().flatten()\n        .filter_map(Result::ok).map(|e|e.path()).filter(|p|p.extension().is_some_and(|e|e==\"cmd\")).collect::<Vec<_>>();\n    commands.sort();\n    for p in commands{\n        if let Ok(cmd)=std::fs::read_to_string(&p){\n            let age=std::fs::metadata(&p).ok().and_then(|m|m.modified().ok()).and_then(|t|SystemTime::now().duration_since(t).ok()).map(|d|d.as_millis()).unwrap_or(0);\n            let _=std::fs::remove_file(&p);\n            let kind=cmd.split(':').next().unwrap_or(\"\");\n            crate::mha_diag::event(\"media_command\",&format!(\"kind={kind} latency_ms={age}\"));\n            match cmd.as_str(){\n                \"play\" if !app.playing()=>app.toggle(),\n                \"pause\" if app.playing()=>app.toggle(),\n                \"prev\"=>app.prev(),\"next\"=>app.next(),\n                _=>if let Some(ms)=cmd.strip_prefix(\"seek:\").and_then(|s|s.parse::<u64>().ok()){\n                    app.seek_to(Duration::from_millis(ms));\n                }\n            }\n        }\n    }\n    ctx.request_repaint_after(Duration::from_millis(100));\n    let id=egui::Id::unique(\"mha-native-media-publish\");\n    let now=Instant::now();\n    let last=ctx.data(|d|d.get_temp::<Instant>(id));\n    if last.is_some_and(|at|now.duration_since(at)<Duration::from_millis(300)){return;}\n    ctx.data_mut(|d|d.insert_temp(id,now));\n    let track=app.playing_track().or_else(||app.current());\n    if track.is_some(){ctx.request_repaint_after(Duration::from_millis(500));}\n    let position=app.resume_at.unwrap_or_else(||app.audio.status.position());\n    let duration=app.audio.status.stream_duration(app.generation).or_else(||track.and_then(|t|t.duration.map(|s|Duration::from_secs(s as u64)))).unwrap_or_default();\n    let state=serde_json::json!({\n        \"active\":track.is_some()&&!app.ended,\n        \"playing\":app.playing()||app.buffering,\n        \"buffering\":app.buffering,\n        \"id\":track.map(|t|t.id.as_str()).unwrap_or(\"\"),\n        \"title\":track.map(|t|t.title.as_str()).unwrap_or(\"\"),\n        \"artist\":track.map(|t|t.artist_line()).unwrap_or_default(),\n        \"album\":track.and_then(|t|t.album.as_ref()).map(|a|a.name.as_str()).unwrap_or(\"\"),\n        \"cover\":track.and_then(|t|crate::model::pick_thumb(&t.thumbs,256)).map(|t|t.url.as_str()).unwrap_or(\"\"),\n        \"position\":position.as_millis() as u64,\n        \"duration\":duration.as_millis() as u64,\n        \"updated\":SystemTime::now().duration_since(UNIX_EPOCH).unwrap_or_default().as_millis() as u64\n    });\n    let tmp=base.join(\"mha-media.tmp\");\n    if std::fs::write(&tmp,state.to_string()).is_ok(){let _=std::fs::rename(&tmp,base.join(\"mha-media.json\"));}\n}\n"
MHA_MIGRATE = "\n#[cfg(target_os=\"android\")]\nfn shared_folder_path(path:&Path)->bool{\n    let Ok(p)=path.canonicalize() else{return false};\n    let text=p.to_string_lossy();\n    (text.starts_with(\"/storage/\")||text.starts_with(\"/mnt/media_rw/\"))\n      && !text.contains(\"/Android/data\")&&!text.contains(\"/Android/obb\")\n      && p.is_dir()\n}\n#[cfg(target_os=\"android\")]\nfn selected_shared_folder()->Option<PathBuf>{\n    let s=std::fs::read_to_string(crate::data_dir().join(\"mha-shared-folder.txt\")).ok()?;\n    let p=PathBuf::from(s);\n    let name=p.to_string_lossy();\n    ((name.starts_with(\"/storage/\")||name.starts_with(\"/mnt/media_rw/\"))&&!name.contains(\"/Android/data\")&&!name.contains(\"/Android/obb\")&&!p.components().any(|c|matches!(c,std::path::Component::ParentDir))).then_some(p)\n}\n#[cfg(target_os=\"android\")]\npub fn select_shared_folder(path:PathBuf)->anyhow::Result<()>{\n    let path=path.canonicalize()?;\n    if !shared_folder_path(&path){anyhow::bail!(\"Ubicación no compatible\");}\n    let tmp=crate::data_dir().join(\"mha-shared-folder.tmp\");\n    std::fs::write(&tmp,path.to_string_lossy().as_bytes())?;\n    std::fs::rename(tmp,crate::data_dir().join(\"mha-shared-folder.txt\"))?;\n    set_folder(path);\n    Ok(())\n}\n#[cfg(target_os=\"android\")]\nstatic MIGRATING:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(false);\n#[cfg(target_os=\"android\")]\nstatic MIGRATE_RESULT:std::sync::Mutex<Option<String>>=std::sync::Mutex::new(None);\n#[cfg(target_os=\"android\")]\npub fn migrating()->bool{MIGRATING.load(std::sync::atomic::Ordering::Acquire)}\n#[cfg(target_os=\"android\")]\npub fn migration_result()->Option<String>{MIGRATE_RESULT.lock().unwrap().take()}\n#[cfg(target_os=\"android\")]\npub fn move_existing(){\n    use std::sync::atomic::Ordering;\n    if MIGRATING.swap(true,Ordering::AcqRel){return}\n    std::thread::spawn(||{\n        let result=move_existing_inner();\n        *MIGRATE_RESULT.lock().unwrap()=Some(match result{\n            Ok((n,skip))=>format!(\"{n} archivos trasladados. {skip} archivos no disponibles.\"),\n            Err(e)=>format!(\"Traslado interrumpido: {e:#}. Se conservaron los originales no confirmados.\")\n        });\n        MIGRATING.store(false,Ordering::Release);\n    });\n}\n#[cfg(target_os=\"android\")]\nfn move_existing_inner()->anyhow::Result<(usize,usize)>{\n    use std::io::{Read,Write};\n    let _save=MHA_SAVE_ONE.lock().unwrap_or_else(|e|e.into_inner());\n    let _writing=WRITING.lock().unwrap_or_else(|e|e.into_inner());\n    let root=folder();\n    let entries=STATE.read().unwrap().index.clone();\n    let mut moved=0;\n    let mut skipped=0;\n    let mut done=std::collections::HashSet::<PathBuf>::new();\n    for e in entries.values(){\n        let old=&e.path;\n        if old.starts_with(&root)||!done.insert(old.clone()){continue;}\n        if !old.is_file(){skipped+=1;continue;}\n        let (artist,album)=e.track.as_ref().or(e.song.as_ref()).map(|t|(\n            safe_name(t.artists.first().map(|a|a.name.as_str()).unwrap_or(\"Artista desconocido\"),90),\n            safe_name(t.album.as_ref().map(|a|a.name.as_str()).unwrap_or(\"Sin álbum\"),90)\n        )).unwrap_or_else(||(\"Artista desconocido\".to_owned(),\"Sin álbum\".to_owned()));\n        let dir=if per_list(){folder_for_artist_album(&root,&artist,&album)}else{root.clone()};\n        std::fs::create_dir_all(&dir)?;\n        let name=old.file_stem().unwrap_or_default().to_string_lossy();\n        let ext=old.extension().unwrap_or_default().to_string_lossy();\n        let mut i=1;\n        let (dest,mut output)=loop{\n            let file=dir.join(if i==1{format!(\"{name}.{ext}\")}else{format!(\"{name} ({i}).{ext}\")});\n            match std::fs::OpenOptions::new().write(true).create_new(true).open(&file){\n                Ok(f)=>break(file,f),\n                Err(e) if e.kind()==std::io::ErrorKind::AlreadyExists=>{i+=1;}\n                Err(e)=>return Err(e.into())\n            }\n        };\n        let copy=(||->anyhow::Result<()>{\n            let mut input=std::fs::File::open(old)?;\n            let size=input.metadata()?.len();\n            let actual=std::io::copy(&mut input,&mut output)?;\n            output.flush()?;output.sync_all()?;\n            if actual!=size{anyhow::bail!(\"Copia incompleta\");}\n            Ok(())\n        })();\n        drop(output);\n        if let Err(e)=copy{let _=std::fs::remove_file(&dest);return Err(e);}\n        // Commit the index before deleting the source; all aliases move together.\n        let commit=(||->anyhow::Result<()>{\n            let _index=MHA_INDEX_ONE.lock().unwrap_or_else(|e|e.into_inner());\n            let mut st=STATE.write().unwrap();\n            let mut updated=st.index.clone();\n            let mut count=0;\n            for entry in updated.values_mut(){if entry.path==*old{entry.path=dest.clone();count+=1;}}\n            if count==0{anyhow::bail!(\"La biblioteca cambió durante el traslado\");}\n            let tmp=st.file.with_extension(\"mha-move.tmp\");\n            std::fs::write(&tmp,serde_json::to_vec(&updated)?)?;\n            std::fs::File::open(&tmp)?.sync_all()?;\n            std::fs::rename(tmp,&st.file)?;\n            st.index=updated;\n            st.relink();\n            LOOKS.fetch_add(1,std::sync::atomic::Ordering::Relaxed);\n            Ok(())\n        })();\n        if let Err(e)=commit{let _=std::fs::remove_file(&dest);return Err(e);}\n        if let Err(e)=std::fs::remove_file(old){log::warn!(\"Music Mha: copied but could not remove old file: {e}\");}\n        moved+=1;\n    }\n    Ok((moved,skipped))\n}\n\n#[cfg(target_os=\"android\")]\npub fn select_private_folder()->anyhow::Result<()> {\n    let p=default_folder();std::fs::create_dir_all(&p)?;\n    let marker=crate::data_dir().join(\"mha-shared-folder.txt\");\n    if marker.exists(){std::fs::remove_file(marker)?;}\n    set_folder(p);Ok(())\n}\n"
MHA_EFRAME = "\"\"\"Patch the exact resolved eframe crate to run logic without a surface.\"\"\"\nimport os,sys,shutil,tomllib\nfrom pathlib import Path\nroot=Path(sys.argv[1]).resolve()\nlock=tomllib.loads((root/\"Cargo.lock\").read_text())\nversion=next(p[\"version\"] for p in lock[\"package\"] if p[\"name\"]==\"eframe\")\ncargo=Path(os.environ.get(\"CARGO_HOME\",str(Path.home()/\".cargo\")))\nmatches=list((cargo/\"registry/src\").glob(\"*/eframe-\"+version))\nassert len(matches)==1,matches\ndest=root/\"vendor/eframe-mha\"\nshutil.copytree(matches[0],dest)\ndef patch(file,before,after):\n    p=dest/\"src/native\"/file\n    s=p.read_text()\n    assert s.count(before)==1,(file,before,s.count(before))\n    p.write_text(s.replace(before,after,1))\npatch(\"winit_integration.rs\",\"pub trait WinitApp {\",'''pub trait WinitApp {\n    #[cfg(target_os = \"android\")]\n    fn mha_background_tick(&mut self) {}\n''')\nfor file in (\"wgpu_integration.rs\",\"glow_integration.rs\"):\n    patch(file,\"    fn suspended(&mut self, _: &ActiveEventLoop) -> crate::Result<EventResult> {\",'''    #[cfg(target_os = \"android\")]\n    fn mha_background_tick(&mut self) {\n        if let Some(running) = &mut self.running {\n            let mut raw = egui::RawInput::default();\n            raw.focused = false;\n            if let Some(info) = raw.viewports.get_mut(&egui::ViewportId::ROOT) {\n                info.minimized = Some(true);\n                info.focused = Some(false);\n            }\n            let _ = running.integration.update_logic_only(running.app.as_mut(), raw);\n            running.integration.maybe_autosave(running.app.as_mut(), None);\n        }\n    }\n\n    fn suspended(&mut self, _: &ActiveEventLoop) -> crate::Result<EventResult> {''')\npatch(\"run.rs\",\"impl<T: WinitApp> ApplicationHandler<UserEvent> for WinitAppWrapper<T> {\",'''#[cfg(target_os = \"android\")]\nfn mha_is_background(event_loop: &ActiveEventLoop) -> bool {\n    use winit::platform::android::ActiveEventLoopExtAndroid as _;\n    event_loop.android_app().internal_data_path().is_some_and(|p| p.join(\"mha-background\").exists())\n}\nimpl<T: WinitApp> ApplicationHandler<UserEvent> for WinitAppWrapper<T> {\n    #[cfg(target_os = \"android\")]\n    fn about_to_wait(&mut self, event_loop: &ActiveEventLoop) {\n        if (mha_is_background(event_loop) || self.winit_app.window_id_from_viewport_id(egui::ViewportId::ROOT).is_none()) {\n            event_loop_context::with_event_loop_context(event_loop, || self.winit_app.mha_background_tick());\n            event_loop.set_control_flow(ControlFlow::WaitUntil(Instant::now() + Duration::from_millis(100)));\n        }\n    }\n''')\npatch(\"run.rs\",\"    fn new_events(&mut self, event_loop: &ActiveEventLoop, cause: winit::event::StartCause) {\",'''    fn new_events(&mut self, event_loop: &ActiveEventLoop, cause: winit::event::StartCause) {\n        #[cfg(target_os = \"android\")]\n        if matches!(cause, winit::event::StartCause::ResumeTimeReached { .. } | winit::event::StartCause::WaitCancelled { .. }) &&\n            (mha_is_background(event_loop) || self.winit_app.window_id_from_viewport_id(egui::ViewportId::ROOT).is_none()) {\n            event_loop_context::with_event_loop_context(event_loop, || self.winit_app.mha_background_tick());\n        }''') if (dest/\"src/native/run.rs\").read_text().count(\"    fn new_events(&mut self, event_loop: &ActiveEventLoop, cause: winit::event::StartCause) {\")==1 else patch(\"run.rs\",\"        if let winit::event::StartCause::ResumeTimeReached { .. } = cause {\\n            log::trace!\",'''        #[cfg(target_os = \"android\")]\n        if matches!(cause, winit::event::StartCause::ResumeTimeReached { .. } | winit::event::StartCause::WaitCancelled { .. }) &&\n            (mha_is_background(event_loop) || self.winit_app.window_id_from_viewport_id(egui::ViewportId::ROOT).is_none()) {\n            event_loop_context::with_event_loop_context(event_loop, || self.winit_app.mha_background_tick());\n        }\n        if let winit::event::StartCause::ResumeTimeReached { .. } = cause {\n            log::trace!''')\np=root/\"Cargo.toml\";s=p.read_text();assert s.count(\"[patch.crates-io]\")==1\np.write_text(s.replace(\"[patch.crates-io]\",\"[patch.crates-io]\\neframe = { path = \\\"vendor/eframe-mha\\\" }\",1))\n"
MHA_REPACK = "\"\"\"Rebuild the cargo-apk resource package with Java activity/service and dex.\"\"\"\nimport os,sys,subprocess,zipfile,xml.etree.ElementTree as ET\nfrom pathlib import Path\nroot=Path(sys.argv[1]).resolve()\ntarget=root/\"target\"\nsdk=Path(os.environ[\"ANDROID_HOME\"])\ntools=sdk/\"build-tools/35.0.0\"\njar=sdk/\"platforms/android-35/android.jar\"\napk=list(target.rglob(\"ytm-rs-android-port.apk\"))\nassert len(apk)==1,apk\napk=apk[0]\nmanifest=apk.parent/\"AndroidManifest.xml\"\nif not manifest.exists():\n    manifests=[p for p in target.rglob(\"AndroidManifest.xml\") if \"com.hacktex.ytmrs.port\" in p.read_text(errors=\"ignore\")]\n    assert len(manifests)==1,manifests\n    manifest=manifests[0]\nwork=target/\"mha-native-package\";work.mkdir(exist_ok=True)\nns=\"http://schemas.android.com/apk/res/android\";ET.register_namespace(\"android\",ns)\na=lambda n:\"{\"+ns+\"}\"+n\ntree=ET.parse(manifest);m=tree.getroot();app=m.find(\"application\");assert app is not None\nactivity=app.find(\"activity\");assert activity is not None\napp.set(a(\"hasCode\"),\"true\")\nactivity.set(a(\"name\"),\"com.hacktex.ytmrs.port.MhaActivity\")\nactivity.set(a(\"launchMode\"),\"singleTop\")\nfor permission in [\"FOREGROUND_SERVICE\",\"FOREGROUND_SERVICE_MEDIA_PLAYBACK\",\"WAKE_LOCK\",\"MANAGE_EXTERNAL_STORAGE\",\"FOREGROUND_SERVICE_DATA_SYNC\",\"POST_NOTIFICATIONS\"]:\n    name=\"android.permission.\"+permission\n    if not any(e.get(a(\"name\"))==name for e in m.findall(\"uses-permission\")):\n        elem=ET.Element(\"uses-permission\",{a(\"name\"):name});m.insert(list(m).index(app),elem)\nsvc=ET.SubElement(app,\"service\",{a(\"name\"):\"com.hacktex.ytmrs.port.MhaMediaService\",a(\"exported\"):\"true\",a(\"foregroundServiceType\"):\"mediaPlayback\"})\nintent=ET.SubElement(svc,\"intent-filter\")\nET.SubElement(intent,\"action\",{a(\"name\"):\"android.media.browse.MediaBrowserService\"})\nET.SubElement(app,\"meta-data\",{a(\"name\"):\"com.google.android.gms.car.application\",a(\"resource\"):\"@xml/automotive_app_desc\"})\nres=root/\"android-res\"/\"xml\";res.mkdir(parents=True,exist_ok=True)\n(res/\"automotive_app_desc.xml\").write_text('<automotiveApp><uses name=\"media\"/></automotiveApp>')\nET.SubElement(app,\"service\",{a(\"name\"):\"com.hacktex.ytmrs.port.MhaDownloadService\",a(\"exported\"):\"false\",a(\"foregroundServiceType\"):\"dataSync\"})\ntree.write(work/\"AndroidManifest.xml\",encoding=\"utf-8\",xml_declaration=True)\nclasses=work/\"classes\";classes.mkdir(exist_ok=True)\ndex=work/\"dex\";dex.mkdir(exist_ok=True)\njava=list((root/\"mha-native\").glob(\"*.java\"));assert len(java)==3\nsubprocess.run([\"javac\",\"-source\",\"8\",\"-target\",\"8\",\"-classpath\",str(jar),\"-d\",str(classes),*[str(p) for p in java]],check=True)\nsubprocess.run([str(tools/\"d8\"),\"--lib\",str(jar),\"--min-api\",\"26\",\"--output\",str(dex),*[str(p) for p in classes.rglob(\"*.class\")]],check=True)\nunsigned=work/\"unsigned.apk\"\nsubprocess.run([str(tools/\"aapt\"),\"package\",\"-f\",\"-F\",str(unsigned),\"-M\",str(work/\"AndroidManifest.xml\"),\"-I\",str(jar),\"-S\",str(root/\"android-res\")],check=True)\nwith zipfile.ZipFile(apk) as original,zipfile.ZipFile(unsigned,\"a\") as out:\n    for entry in original.infolist():\n        if entry.filename.startswith((\"lib/\",\"assets/\")) and not entry.is_dir():\n            out.writestr(entry,original.read(entry))\n    out.write(dex/\"classes.dex\",\"classes.dex\")\naligned=work/\"aligned.apk\"\nsubprocess.run([str(tools/\"zipalign\"),\"-P\",\"16\",\"-f\",\"4\",str(unsigned),str(aligned)],check=True)\n# Use the same debug keystore cargo-apk uses on this runner, if present.\nkey=Path.home()/\".android/debug.keystore\"\nif not key.exists():\n    key.parent.mkdir(exist_ok=True)\n    subprocess.run([\"keytool\",\"-genkeypair\",\"-noprompt\",\"-keystore\",str(key),\"-storepass\",\"android\",\"-keypass\",\"android\",\"-alias\",\"androiddebugkey\",\"-keyalg\",\"RSA\",\"-keysize\",\"2048\",\"-validity\",\"10000\",\"-dname\",\"CN=Android Debug,O=Android,C=US\"],check=True)\nsubprocess.run([str(tools/\"apksigner\"),\"sign\",\"--ks\",str(key),\"--ks-key-alias\",\"androiddebugkey\",\"--ks-pass\",\"pass:android\",\"--key-pass\",\"pass:android\",\"--out\",str(apk),str(aligned)],check=True)\nsubprocess.run([str(tools/\"apksigner\"),\"verify\",\"--verbose\",str(apk)],check=True)\nwith zipfile.ZipFile(apk) as z:\n    assert \"classes.dex\" in z.namelist()\n    assert any(n.startswith(\"lib/arm64-v8a/\") and n.endswith(\".so\") for n in z.namelist())\n"

# Native Android integration: keep the original Rust player and private index.
native=root/"mha-native"
native.mkdir(exist_ok=True)
(native/"MhaActivity.java").write_text(MHA_ACTIVITY)
(native/"MhaMediaService.java").write_text(MHA_SERVICE)
(native/"patch_eframe.py").write_text(MHA_EFRAME)
(native/"repackage.py").write_text(MHA_REPACK)
(root/"src/ui/mha_native.rs").write_text(MHA_NATIVE_RUST)
mod=root/"src/ui/mod.rs"
s=mod.read_text()
s=change(s,'mod mobile_stats;','mod mobile_stats;\n#[cfg(target_os="android")]\nmod mha_native;')
s=change(s,'pub struct App {\n    mobile_stats:', 'pub struct App {\n    mha_np_was_open: bool,\n    mha_reset_scroll: bool,\n    mobile_stats:')
s=change(s,'        let mut app = Self {\n            mobile_stats,','        let mut app = Self {\n            mha_np_was_open: false,\n            mha_reset_scroll: false,\n            mobile_stats,')
s=change(s,'        self.pump(ctx, now);\n        #[cfg(target_os = "android")]','        self.pump(ctx, now);\n        #[cfg(target_os="android")]\n        mha_native::tick(self,ctx);\n        #[cfg(target_os = "android")]')
s=change(s,'        self.shortcuts(&ctx);\n        // Full screen','''        self.shortcuts(&ctx);
        if cfg!(target_os="android") {
            if self.np_open && !self.mha_np_was_open {
                self.np_tab=NpTab::Art;
                self.mha_reset_scroll=true;
                ctx.data_mut(|d|d.insert_temp(egui::Id::unique("mha-scroll-queue"),false));
            }
            self.mha_np_was_open=self.np_open;
        }
        // Full screen''')
mod.write_text(s)
np=root/"src/ui/nowplaying.rs"
s=np.read_text()
s=change(s,'        egui::ScrollArea::vertical().id_salt("mha-player-scroll").auto_shrink(false).show(&mut child,|child|{','''        let mut scroll=egui::ScrollArea::vertical().id_salt("mha-player-scroll").auto_shrink(false);
        if std::mem::take(&mut app.mha_reset_scroll){scroll=scroll.vertical_scroll_offset(0.0);}
        scroll.show(&mut child,|child|{''')
np.write_text(s)

downloads=root/"src/downloads.rs"
s=downloads.read_text()
s=change(s,'    if !allowed_folder(&st.folder) { st.folder = default_folder(); }','''    if let Some(p)=selected_shared_folder(){st.folder=p;}
    else if !allowed_folder(&st.folder) { st.folder=default_folder(); }''')
s=change(s,'fn write_index() {\n    static ONE: std::sync::Mutex<()> = std::sync::Mutex::new(());\n    let _one = ONE.lock().unwrap_or_else(|e| e.into_inner());','''static MHA_INDEX_ONE:std::sync::Mutex<()>=std::sync::Mutex::new(());
fn write_index() {
    let _one=MHA_INDEX_ONE.lock().unwrap_or_else(|e|e.into_inner());''')
s=change(s,'    // and two lists of the same name the same folder.\n    static ONE: std::sync::Mutex<()> = std::sync::Mutex::new(());\n    let _one = ONE.lock().unwrap_or_else(|e| e.into_inner());','''    // and two lists of the same name the same folder.
    let _one=MHA_SAVE_ONE.lock().unwrap_or_else(|e|e.into_inner());''')
s+='\nstatic MHA_SAVE_ONE:std::sync::Mutex<()>=std::sync::Mutex::new(());\n'+MHA_MIGRATE
downloads.write_text(s)
pages=root/"src/ui/pages.rs"
s=pages.read_text()
a=s.index('    let folder_id=egui::Id::unique("mha-folder-draft");')
b=s.index('    divider(ui);\n    let mut limit=',a)
s=s[:a]+'''    ui.label("Carpeta de descargas");
    ui.label(egui::RichText::new(current.display().to_string()).size(12.0).color(theme::text_dim()));
    if ui.button("Seleccionar carpeta…").clicked(){super::mha_native::request_folder();}
    if ui.button("Usar carpeta privada").clicked(){if let Err(e)=crate::downloads::select_private_folder(){app.toast(format!("No se pudo cambiar: {e}"));}}
    ui.label("Navega por el explorador de Android y elige una carpeta local. El cambio se conserva.");
    let busy=crate::downloads::migrating();
    if ui.add_enabled(!busy&&!app.playing()&&!app.buffering,egui::Button::new("Mover descargas existentes")).clicked(){
        crate::downloads::move_existing();
    }
    if busy{ui.spinner();ui.label("Trasladando archivos…");ui.ctx().request_repaint_after(std::time::Duration::from_millis(250));}
    else{ui.label(egui::RichText::new("Pausa la música para trasladar los archivos sin volver a descargarlos.").size(12.0).color(theme::text_dim()));}
'''+s[b:]
pages.write_text(s)

# Local library, persistent video preference and Android Auto
MHA_LOCAL_LIBRARY = "\nuse crate::model::{Track,Thumb};\nuse std::sync::{Mutex,OnceLock};\nuse serde::{Serialize,Deserialize};\npub const TOP:&str=\"mha:top100\";\n#[derive(Clone,Default,Serialize,Deserialize)]\npub struct Playlist {pub id:String,pub title:String,pub tracks:Vec<Track>,#[serde(default)]pub thumbs:Vec<Thumb>,#[serde(default)]pub source:Option<String>}\n#[derive(Clone,Default,Serialize,Deserialize)]\npub struct Library{pub favorites:Vec<Track>,pub lists:Vec<Playlist>,#[serde(default)] pub seq:u64}\nstatic STATE:OnceLock<Mutex<Library>>=OnceLock::new();\nstatic REV:std::sync::atomic::AtomicU64=std::sync::atomic::AtomicU64::new(1);\nfn path()->std::path::PathBuf{crate::data_dir().join(\"mha-local-library.json\")}\nfn state()->&'static Mutex<Library>{\n    STATE.get_or_init(||Mutex::new(std::fs::read(path()).ok().and_then(|v|serde_json::from_slice(&v).ok()).unwrap_or_default()))\n}\npub fn snapshot()->Library{state().lock().unwrap().clone()}\npub fn favorite_ids()->Vec<String>{state().lock().unwrap().favorites.iter().map(|t|t.id.clone()).collect()}\npub fn revision()->u64{REV.load(std::sync::atomic::Ordering::Relaxed)}\npub fn change<R>(f:impl FnOnce(&mut Library)->R)->anyhow::Result<R>{\n    let mut guard=state().lock().unwrap();\n    let mut copy=guard.clone();\n    let value=f(&mut copy);\n    let bytes=serde_json::to_vec(&copy)?;\n    let p=path();let tmp=p.with_extension(\"tmp\");\n    std::fs::write(&tmp,bytes)?;\n    std::fs::rename(tmp,p)?;\n    *guard=copy;\n    REV.fetch_add(1,std::sync::atomic::Ordering::Relaxed);\n    Ok(value)\n}\npub fn like(tracks:&[Track],on:bool)->anyhow::Result<()>{\n    change(|s|for t in tracks{\n        s.favorites.retain(|x|x.id!=t.id);\n        if on{s.favorites.insert(0,t.clone());}\n    })\n}\npub fn create(title:&str,tracks:Vec<Track>)->anyhow::Result<String>{\n    change(|s|{\n        s.seq+=1;let id=format!(\"mha:local:{}\",s.seq);\n        let thumbs=tracks.first().map(|t|t.thumbs.clone()).unwrap_or_default();\n        s.lists.push(Playlist{id:id.clone(),title:title.into(),tracks,thumbs,source:None});id\n    })\n}\npub fn register(source:&str,title:&str,tracks:Vec<Track>,thumbs:Vec<Thumb>)->anyhow::Result<()>{\n    if source.starts_with(\"mha:\"){return Ok(())}\n    change(|s|{\n        let id=format!(\"mha:download:{source}\");\n        let prior=s.lists.iter().find(|x|x.id==id);\n        let thumbs=if !thumbs.is_empty(){thumbs}else{prior.map(|x|x.thumbs.clone()).filter(|t|!t.is_empty()).or_else(||tracks.first().map(|t|t.thumbs.clone())).unwrap_or_default()};\n        if let Some(p)=s.lists.iter_mut().find(|x|x.id==id){p.title=title.into();p.tracks=tracks;p.thumbs=thumbs;}\n        else{s.lists.push(Playlist{id,title:title.into(),tracks,thumbs,source:Some(source.into())});}\n    })\n}\npub fn add(id:&str,tracks:&[Track])->anyhow::Result<()>{\n    change(|s|if let Some(p)=s.lists.iter_mut().find(|x|x.id==id){\n        for t in tracks{if !p.tracks.iter().any(|x|x.id==t.id){p.tracks.push(t.clone());}}\n        if p.thumbs.is_empty(){p.thumbs=p.tracks.first().map(|t|t.thumbs.clone()).unwrap_or_default();}\n    })\n}\npub fn remove(id:&str,rows:&[usize])->anyhow::Result<()>{\n    change(|s|if let Some(p)=s.lists.iter_mut().find(|x|x.id==id){\n        let mut i=0;p.tracks.retain(|_|{let keep=!rows.contains(&i);i+=1;keep});\n    })\n}\npub fn move_row(id:&str,from:usize,gap:usize,track:&str)->anyhow::Result<()>{\n    change(|s|if let Some(p)=s.lists.iter_mut().find(|x|x.id==id){\n        if p.tracks.get(from).is_some_and(|t|t.id==track){\n            let t=p.tracks.remove(from);let at=if gap>from{gap-1}else{gap};let at=at.min(p.tracks.len());p.tracks.insert(at,t);\n        }\n    })\n}\npub fn rename(id:&str,title:&str)->anyhow::Result<()>{change(|s|if let Some(p)=s.lists.iter_mut().find(|x|x.id==id){p.title=title.into();})}\npub fn delete(id:&str)->anyhow::Result<()>{change(|s|s.lists.retain(|p|p.id!=id))}\n"
MHA_LOCAL_UI = "\nuse super::*;\nuse crate::mha_library::{self as local,Playlist,TOP};\nuse crate::model::{Track,Target};\npub(super) enum Edit {Pick(Vec<Track>),Create(String,Vec<Track>),Rename(String,String),Delete(String,String)}\npub(super) fn playlist(app:&App,id:&str)->Option<Playlist>{\n    if id==TOP {\n        let mut tracks=app.mobile_stats.top.clone();\n        for t in &mut tracks{t.plays=Some(app.mobile_stats.count(&t.id));}\n        let thumbs=tracks.first().map(|t|t.thumbs.clone()).unwrap_or_default();\n        return Some(Playlist{id:TOP.into(),title:\"Top 100 más escuchadas\".into(),tracks,thumbs,source:None})\n    }\n    if id.starts_with(\"mha:artist:\")||id.starts_with(\"mha:album:\"){return local::groups(id.starts_with(\"mha:artist:\")).into_iter().find(|p|p.id==id);}\n    local::snapshot().lists.into_iter().find(|p|p.id==id)\n}\npub(super) fn list_id(app:&App)->Option<String>{\n    match &app.page{Page::Playlist(id) if id.starts_with(\"mha:\")=>Some(id.clone()),_=>None}\n}\npub(super) fn action(app:&mut App,a:&Action)->bool{\n    let result:Option<anyhow::Result<()>>=match a{\n        Action::Like(t,on) if !app.logged_in||local::snapshot().favorites.iter().any(|x|x.id==t.id)=>{\n            let r=local::like(std::slice::from_ref(t),*on);\n            if r.is_ok(){if *on{app.liked.insert(t.id.clone());}else{app.liked.remove(&t.id);}}\n            Some(r)\n        }\n        Action::LikeMany(ts,on) if !app.logged_in=>{\n            let r=local::like(ts,*on);\n            if r.is_ok(){for t in ts{if *on{app.liked.insert(t.id.clone());}else{app.liked.remove(&t.id);}}}\n            Some(r)\n        }\n        Action::LikeHeard{like,video_id,generation} if !app.logged_in=>{\n            if *generation!=app.generation||app.playing_id()!=Some(video_id.as_str()){return true}\n            if let Some(t)=app.current().cloned(){app.apply(Action::Like(t,*like));}\n            return true\n        }\n        Action::RemoveLike(t) if !app.logged_in=>{app.apply(Action::Like(t.clone(),false));return true}\n        Action::NewPlaylist(ts)=>{app.mha_edit=Some(Edit::Create(String::new(),ts.clone()));return true}\n        Action::AddToPlaylist(ts)=>{app.mha_edit=Some(Edit::Pick(ts.clone()));return true}\n        Action::PlayCollection(Target::Playlist(id),shuffle) if id.starts_with(\"mha:\")=>{\n            if let Some(p)=playlist(app,id){if !p.tracks.is_empty(){if *shuffle{app.apply(Action::Shuffle(p.tracks));}else{app.play_list(p.tracks,0);}}}\n            return true\n        }\n        Action::RemoveFromPlaylist(rows) if list_id(app).is_some()=>{\n            let id=list_id(app).unwrap();if id==TOP{return true}\n            app.selection.clear();Some(local::remove(&id,rows))\n        }\n        Action::PlaylistMove{from,gap,id} if list_id(app).is_some()=>{\n            let list=list_id(app).unwrap();if list==TOP{return true}\n            app.selection.clear();Some(local::move_row(&list,*from,*gap,id))\n        }\n        Action::EditPlaylist if list_id(app).is_some()=>{\n            if let Some(p)=list_id(app).and_then(|id|playlist(app,&id)).filter(|p|p.id!=TOP){app.mha_edit=Some(Edit::Rename(p.id,p.title));}return true\n        }\n        Action::DeletePlaylist if list_id(app).is_some()=>{\n            if let Some(p)=list_id(app).and_then(|id|playlist(app,&id)).filter(|p|p.id!=TOP){app.mha_edit=Some(Edit::Delete(p.id,p.title));}return true\n        }\n        _=>None\n    };\n    if let Some(r)=result{if let Err(e)=r{app.toast(format!(\"No se pudo guardar: {e}\"));}return true}\n    false\n}\npub(super) fn dialog(app:&mut App,ctx:&egui::Context){\n    let Some(mut edit)=app.mha_edit.take() else{return};\n    let mut keep=true;let mut next=None;\n    egui::Window::new(\"Listas locales\").id(egui::Id::new(\"mha-local-dialog\")).collapsible(false).resizable(false)\n        .anchor(egui::Align2::CENTER_CENTER,egui::Vec2::ZERO).max_width((ctx.content_rect().width()-36.0).min(400.0)).show(ctx,|ui|{\n        match &mut edit{\n            Edit::Pick(tracks)=>{\n                if ui.button(\"Crear lista nueva\").clicked(){next=Some(Edit::Create(String::new(),tracks.clone()));keep=false;}\n                egui::ScrollArea::vertical().max_height(300.0).show(ui,|ui|{\n                    for p in local::snapshot().lists{\n                        if ui.button(p.title.as_str()).clicked(){match local::add(&p.id,tracks){Ok(())=>{app.toast(\"Canciones agregadas\".to_owned());keep=false;},Err(e)=>app.toast(e.to_string())}}\n                    }\n                });\n                if app.logged_in&&ui.button(\"Agregar a una lista de mi cuenta\").clicked(){app.dialog=Some(Dialog::PickPlaylist{tracks:tracks.clone(),query:String::new()});keep=false;}\n            }\n            Edit::Create(title,tracks)=>{\n                ui.label(\"Nombre de la lista\");ui.text_edit_singleline(title);\n                if ui.add_enabled(!title.trim().is_empty(),egui::Button::new(\"Crear\")).clicked(){\n                    match local::create(title.trim(),tracks.clone()){Ok(id)=>{app.go(Page::Playlist(id));keep=false;},Err(e)=>app.toast(e.to_string())}\n                }\n                if app.logged_in&&ui.button(\"Crear en mi cuenta\").clicked(){app.dialog=Some(Dialog::NewPlaylist{title:title.clone(),tracks:tracks.clone()});keep=false;}\n            }\n            Edit::Rename(id,title)=>{\n                ui.text_edit_singleline(title);\n                if ui.add_enabled(!title.trim().is_empty(),egui::Button::new(\"Guardar\")).clicked(){match local::rename(id,title.trim()){Ok(())=>keep=false,Err(e)=>app.toast(e.to_string())}}\n            }\n            Edit::Delete(id,title)=>{\n                ui.label(format!(\"¿Eliminar la lista {title}? Las canciones descargadas permanecerán.\"));\n                if ui.button(\"Eliminar lista\").clicked(){match local::delete(id){Ok(())=>{app.go(Page::Library(LibTab::Playlists));keep=false;},Err(e)=>app.toast(e.to_string())}}\n            }\n        }\n        if ui.button(\"Cancelar\").clicked(){keep=false;next=None;}\n    });\n    app.mha_edit=next.or_else(||keep.then_some(edit));\n}\npub(super) fn video_tick(app:&mut App){\n    let Some(t)=app.current().cloned()else{app.mha_video_attempt=None;return};\n    if app.mha_video_attempt.as_deref().is_some_and(|id|id!=t.id){app.mha_video_attempt=None;}\n    if !app.show_video||app.jam.active()||t.has_video()||app.playing_as().is_some()||app.buffering||!app.playing(){return}\n    if app.mha_video_attempt.as_deref()==Some(t.id.as_str()){return}\n    if app.song_video().is_some(){app.mha_video_attempt=Some(t.id);app.play_music_video();}\n}\n"
MHA_LOCAL_PAGES = "\n#[cfg(target_os=\"android\")]\nfn mha_library_cards(app:&mut App,ui:&mut Ui){\n    let mut lists=crate::mha_library::snapshot().lists;\n    if let Some(top)=super::mha_local::playlist(app,crate::mha_library::TOP){lists.insert(0,top);}\n    ui.horizontal_wrapped(|ui|{\n        if pill(ui,\"Nueva lista\",Some(icon::LIST_PLUS),true).clicked(){app.actions.push(Action::NewPlaylist(Vec::new()));}\n    });\n    let w=((ui.available_width()-22.0)/2.0).floor().max(56.0);\n    for line in lists.chunks(2){\n        ui.horizontal(|ui|{\n            ui.spacing_mut().item_spacing.x=10.0;\n            for p in line{\n                let n=p.tracks.len();\n                let done=n-crate::downloads::not_listed(&p.tracks).len();\n                let status=if n>0&&done==n{\"Descargada\".to_owned()}else if done>0{format!(\"{done}/{n} descargadas\")}else{\"Local\".into()};\n                let c=Card{title:p.title.clone(),subtitle:format!(\"{n} canciones · {status}\"),thumbs:p.thumbs.clone(),target:Target::Playlist(p.id.clone()),round:false,links:Vec::new()};\n                let old=ui.ctx().data(|d|d.get_temp::<std::sync::Arc<Vec<(String,f32)>>>(egui::Id::unique(\"download-progress\")));\n                let mut progress=old.as_ref().map(|x|x.as_ref().clone()).unwrap_or_default();\n                let running=progress.iter().any(|(id,_)|id==&p.id||p.source.as_ref()==Some(id));\n                if running||done>0&&done<n{\n                    progress.retain(|(id,_)|id!=&p.id);\n                    progress.push((p.id.clone(),done as f32/n.max(1) as f32));\n                }\n                ui.ctx().data_mut(|d|d.insert_temp(egui::Id::unique(\"download-progress\"),std::sync::Arc::new(progress)));\n                card(ui,&c,w,false,None,&mut app.actions);\n                if let Some(old)=old{ui.ctx().data_mut(|d|d.insert_temp(egui::Id::unique(\"download-progress\"),old));}\n            }\n        });\n        ui.add_space(8.0);\n    }\n    if app.logged_in{\n        if let Some(lib)=&app.library{\n            ui.add_space(16.0);ui.label(RichText::new(\"Listas de tu cuenta\").font(theme::bold(21.0)));\n            ui.horizontal_wrapped(|ui|{\n                ui.spacing_mut().item_spacing=vec2(10.0,12.0);\n                for c in &lib.playlists{card(ui,c,w,false,None,&mut app.actions);}\n            });\n        }\n    }\n}\n#[cfg(target_os=\"android\")]\nfn mha_local_collection(app:&mut App,ui:&mut Ui,id:&str,now:f64){\n    let Some(p)=super::mha_local::playlist(app,id)else{ui.label(\"Lista no disponible\");return};\n    let top=id==crate::mha_library::TOP;\n    let readonly=top||id.starts_with(\"mha:artist:\")||id.starts_with(\"mha:album:\");\n    let rows=Rows::new(app,now);\n    let n=p.tracks.len();\n    let done=n-crate::downloads::not_listed(&p.tracks).len();\n    let side=(ui.available_width()*0.68).min(225.0);\n    ui.vertical_centered(|ui|{\n        let (r,_)=ui.allocate_exact_size(Vec2::splat(side),Sense::hover());\n        let art=if p.thumbs.is_empty(){p.tracks.first().map(crate::mha_art::track_thumbs).unwrap_or_default()}else{p.thumbs.clone()};\n        widgets::paint_cover(ui,r,&art,12.0,1.0);\n        ui.label(RichText::new(&p.title).font(theme::bold(25.0)));\n        ui.label(RichText::new(format!(\"{n} canciones · {done} descargadas\")).color(theme::text_dim()));\n    });\n    ui.add_space(8.0);\n    ui.horizontal(|ui|{\n        widgets::compact_begin(ui,if readonly{3}else{5});\n        if pill(ui,\"Reproducir\",Some(icon::PLAY),true).clicked()&&n>0{app.actions.push(Action::Play(p.tracks.clone(),0));}\n        if pill(ui,\"Aleatorio\",Some(icon::SHUFFLE),false).clicked()&&n>0{app.actions.push(Action::Shuffle(p.tracks.clone()));}\n        let dl=pill(ui,if n>0&&n==done{\"Descargada\"}else{\"Descargar\"},Some(icon::DOWNLOAD),false);\n        if n>0&&done==n{widgets::icon_at(ui,dl.rect.center(),icon::DOWNLOAD,19.0,app.accent_color());}\n        else if dl.clicked()&&n>0{app.actions.push(Action::DownloadMany(Some(Target::Playlist(id.to_owned())),p.title.clone(),Some(p.tracks.clone())));}\n        if !readonly{\n            if pill(ui,\"Editar\",Some(icon::SETTINGS),false).clicked(){app.actions.push(Action::EditPlaylist);}\n            if pill(ui,\"Eliminar\",Some(icon::TRASH_2),false).clicked(){app.actions.push(Action::DeletePlaylist);}\n        }\n        widgets::compact_end(ui);\n    });\n    find_field(ui,&mut app.find,&mut app.selection,&app.page,&p.tracks);\n    ui.add_space(12.0);\n    if n==0{ui.label(if top{\"Escucha canciones durante 20 segundos para crear tu Top 100.\"}else{\"Agrega canciones desde su menú.\"});return;}\n    list(ui,&rows,&app.liked,&p.tracks,true,|i,_|Some(i+1),ListCtx{sel:&mut app.selection,find:&mut app.find,drag:&mut app.row_drag,movable:!readonly,page:&app.page,own:!readonly},&mut app.actions);\n}\n#[cfg(target_os=\"android\")]\nfn mha_favorites(app:&mut App,ui:&mut Ui,now:f64){\n    let mut tracks=crate::mha_library::snapshot().favorites;\n    if app.logged_in{\n        if let Some(o)=app.opened(super::LIKED_MUSIC){\n            let ids:HashSet<_>=tracks.iter().map(|t|t.id.clone()).collect();\n            tracks.extend(o.c.tracks.iter().filter(|t|!ids.contains(&t.id)).cloned());\n        }\n    }\n    let rows=Rows::new(app,now);\n    if tracks.is_empty(){ui.label(\"Marca canciones con el corazón para guardarlas aquí.\");return;}\n    ui.horizontal(|ui|{\n        widgets::compact_begin(ui,2);\n        if pill(ui,\"Reproducir\",Some(icon::PLAY),true).clicked(){app.actions.push(Action::Play(tracks.clone(),0));}\n        if pill(ui,\"Aleatorio\",Some(icon::SHUFFLE),false).clicked(){app.actions.push(Action::Shuffle(tracks.clone()));}\n        widgets::compact_end(ui);\n    });\n    find_field(ui,&mut app.find,&mut app.selection,&app.page,&tracks);\n    list(ui,&rows,&app.liked,&tracks,true,|_,_|None,ListCtx{sel:&mut app.selection,find:&mut app.find,drag:&mut app.row_drag,movable:false,page:&app.page,own:false},&mut app.actions);\n}\n"
MHA_CAR_RUST = "\npub(super) fn car_list(app:&App,id:&str)->Vec<crate::model::Track>{\n    match id{\n        \"downloads\"=>crate::downloads::all(),\n        \"favorites\"=>crate::mha_library::snapshot().favorites,\n        _=>super::mha_local::playlist(app,id).map(|p|p.tracks).unwrap_or_default()\n    }\n}\nfn entry(t:&crate::model::Track)->serde_json::Value{\n    serde_json::json!({\"id\":t.id,\"title\":t.title,\"artist\":t.artist_line(),\"cover\":crate::model::pick_thumb(&t.thumbs,256).map(|t|t.url.as_str()).unwrap_or(\"\")})\n}\npub(super) fn car_publish(app:&App,ctx:&egui::Context){\n    let id=egui::Id::new(\"mha-car-publish\");\n    let now=std::time::Instant::now();\n    let stamp=(crate::mha_library::revision(),crate::downloads::looks(),crate::downloads::saves(),app.mobile_stats.top.first().map(|t|t.id.clone()).unwrap_or_default(),app.mobile_stats.top.iter().map(|t|app.mobile_stats.count(&t.id)).sum::<u64>());\n    let last=ctx.data(|d|d.get_temp::<((u64,u64,usize,String,u64),std::time::Instant)>(id));\n    if last.as_ref().is_some_and(|(old,t)|old==&stamp || now.duration_since(*t)<std::time::Duration::from_secs(2)){return}\n    ctx.data_mut(|d|d.insert_temp(id,(stamp,now)));\n    let lib=crate::mha_library::snapshot();\n    let mut lists=lib.lists;\n    if let Some(p)=super::mha_local::playlist(app,crate::mha_library::TOP){lists.insert(0,p);}\n    let groups:Vec<_>=lists.iter().map(|p|serde_json::json!({\"id\":p.id,\"title\":p.title,\"cover\":crate::model::pick_thumb(&p.thumbs,256).map(|t|t.url.as_str()).unwrap_or(\"\"),\"tracks\":p.tracks.iter().map(entry).collect::<Vec<_>>()})).collect();\n    let state=serde_json::json!({\"lists\":groups,\"favorites\":lib.favorites.iter().map(entry).collect::<Vec<_>>(),\"downloads\":crate::downloads::all().iter().map(entry).collect::<Vec<_>>()});\n    let base=crate::data_dir();let tmp=base.join(\"mha-car.tmp\");\n    if std::fs::write(&tmp,state.to_string()).is_ok(){let _=std::fs::rename(tmp,base.join(\"mha-car.json\"));}\n}\npub(super) fn car_command(app:&mut App,cmd:&str)->bool{\n    if let Some(id)=cmd.strip_prefix(\"list:\"){\n        let tracks=car_list(app,id);if !tracks.is_empty(){app.play_list(tracks,0);}return true;\n    }\n    if let Some(rest)=cmd.strip_prefix(\"track:\"){\n        if let Some((list,id))=rest.split_once('|'){\n            let tracks=car_list(app,list);\n            if let Some(i)=tracks.iter().position(|t|t.id==id){app.play_list(tracks,i);}\n        }return true;\n    }\n    if let Some(q)=cmd.strip_prefix(\"search:\"){\n        let q=q.trim();if q.is_empty(){return true}\n        let lower=q.to_lowercase();\n        if lower.contains(\"top 100\"){let ts=car_list(app,crate::mha_library::TOP);if !ts.is_empty(){app.play_list(ts,0);return true}}\n        if let Some(p)=crate::mha_library::snapshot().lists.into_iter().find(|p|p.title.to_lowercase()==lower){if !p.tracks.is_empty(){app.play_list(p.tracks,0);return true}}\n        let tracks=crate::downloads::all();\n        let matches=|t:&crate::model::Track|{let text=format!(\"{} {} {}\",t.title,t.artist_line(),t.album.as_ref().map(|a|a.name.as_str()).unwrap_or(\"\")).to_lowercase();lower.split_whitespace().all(|w|text.contains(w))};\n        let found:Vec<_>=tracks.into_iter().filter(matches).collect();\n        if !found.is_empty(){app.play_list(found,0);}\n        else{app.mha_car_search=Some(q.to_owned());app.backend.request(crate::backend::Req::Search(q.to_owned()));}\n        return true;\n    }\n    false\n}\n"

# Music Mha: persistent local playlists, video preference and car browsing.
(root/"src/mha_library.rs").write_text(MHA_LOCAL_LIBRARY)
(root/"src/ui/mha_local.rs").write_text(MHA_LOCAL_UI)
main=root/"src/main.rs";s=main.read_text()
s=change(s,'mod downloads;','mod downloads;\nmod mha_library;')
main.write_text(s)
mod=root/"src/ui/mod.rs";s=mod.read_text()
s=change(s,'mod mha_native;','mod mha_native;\n#[cfg(target_os="android")]\nmod mha_local;')
s=change(s,'    mha_np_was_open: bool,','''    #[cfg(target_os="android")]
    mha_edit: Option<mha_local::Edit>,
    #[cfg(target_os="android")]
    mha_car_search: Option<String>,
    #[cfg(target_os="android")]
    mha_video_attempt: Option<String>,
    mha_np_was_open: bool,''')
s=change(s,'            mha_np_was_open: false,','''            #[cfg(target_os="android")]
            mha_edit: None,
            #[cfg(target_os="android")]
            mha_car_search: None,
            #[cfg(target_os="android")]
            mha_video_attempt: None,
            mha_np_was_open: false,''')
s=change(s,'        mha_native::tick(self,ctx);','''        {
            mha_native::tick(self,ctx);
            mha_native::car_publish(self,ctx);
            mha_local::video_tick(self);
            self.liked.extend(crate::mha_library::favorite_ids());
        }''')
s=change(s,'        self.draw_dialog(&ctx);','        self.draw_dialog(&ctx);\n        #[cfg(target_os="android")]\n        mha_local::dialog(self,&ctx);')
s=change(s,'            Page::Album(id) | Page::Playlist(id) => {\n                self.visit_list','            Page::Playlist(id) if cfg!(target_os="android") && id.starts_with("mha:") => None,\n            Page::Album(id) | Page::Playlist(id) => {\n                self.visit_list')
s=change(s,'            Page::Album(id) | Page::Playlist(id) => self.opened(id).is_some(),','            Page::Playlist(id) if cfg!(target_os="android") && id.starts_with("mha:") => true,\n            Page::Album(id) | Page::Playlist(id) => self.opened(id).is_some(),')
s=change(s,'        let liked_out = matches!(self.page, Page::Library(LibTab::Songs | LibTab::Saved)) && !self.logged_in;','''        if cfg!(target_os="android") && matches!(&self.page,Page::Playlist(id) if id.starts_with("mha:")) {return;}
        let liked_out = matches!(self.page, Page::Library(LibTab::Songs | LibTab::Saved)) && !self.logged_in;''')
# Local list IDs never go to remote playlist-loading functions.
s=change(s,'            Page::Album(id) | Page::Playlist(id) => Some(id),','            Page::Playlist(id) if cfg!(target_os="android") && id.starts_with("mha:") => None,\n            Page::Album(id) | Page::Playlist(id) => Some(id),')
s=change(s,'Page::Library(t) if !logged_in && !matches!(t, LibTab::Downloads|LibTab::Top100) => Page::Home,','Page::Library(t) if !logged_in && !matches!(t, LibTab::Downloads|LibTab::Top100|LibTab::Playlists|LibTab::Songs) => Page::Home,')
mod.write_text(s)

actions=root/"src/ui/actions.rs";s=actions.read_text()
s=change(s,'    pub(super) fn apply(&mut self, a: Action) {','''    pub(super) fn apply(&mut self, a: Action) {
        #[cfg(target_os="android")]
        if super::mha_local::action(self,&a){return;}''')
# Remember the user preference even if a video is missing. Explicit audio/video
# selection is separate from the current actual playback representation.
s=change(s,'            Action::ToggleVideo => {\n                self.show_video = !self.show_video;','''            Action::ToggleVideo => {
                #[cfg(target_os="android")]
                {self.mha_video_attempt=None;}
                self.show_video = !self.show_video;''')
s=change(s,'            Action::SongVideo(video) => {\n                self.show_video = video;','''            Action::SongVideo(video) => {
                #[cfg(target_os="android")]
                {self.mha_video_attempt=None;}
                self.show_video = video;''')
# Save the exact playlist artwork before backend handles a full download.
s=change(s,'            Action::DownloadMany(target, title, tracks) => {\n                self.backend.request','''            Action::DownloadMany(target, title, tracks) => {
                #[cfg(target_os="android")]
                if let Some(Target::Playlist(id))=&target {
                    if !id.starts_with("mha:") {
                        if let Some(o)=self.opened(id).filter(|o|o.complete){
                            let _=crate::mha_library::register(id,&o.c.title,o.c.tracks.clone(),o.c.thumbs.clone());
                        }
                    }
                }
                self.backend.request''')
actions.write_text(s)

backend=root/"src/backend.rs";s=backend.read_text()
s=change(s,'        // Each song once. Looking for their files is disk work.','''        #[cfg(target_os="android")]
        let mha_original=tracks.clone();
        // Each song once. Looking for their files is disk work.''')
s=change(s,'        let skipped = listed.len() - todo.len();','''        #[cfg(target_os="android")]
        if let Some(Target::Playlist(id))=&target {
            if let Err(e)=crate::mha_library::register(id,&title,mha_original,Vec::new()){log::warn!("Music Mha playlist snapshot: {e}");}
        }
        let skipped = listed.len() - todo.len();''')
backend.write_text(s)

responses=root/"src/ui/responses.rs";s=responses.read_text()
s=change(s,'            Resp::Search(r) => {','''            Resp::Search(r) => {
                #[cfg(target_os="android")]
                if self.mha_car_search.as_ref()==Some(&r.query){
                    self.mha_car_search=None;
                    if !r.tracks.is_empty(){self.play_list(r.tracks.clone(),0);}
                }''')
responses.write_text(s)
playback=root/"src/ui/playback.rs";s=playback.read_text()
s=change(s,'        (self.show_video || self.playing_as().is_some()).then_some(t)','        (self.show_video || (!cfg!(target_os="android") && self.playing_as().is_some())).then_some(t)')
playback.write_text(s)

pages=root/"src/ui/pages.rs";s=pages.read_text()
s=change(s,'            Page::Album(id) | Page::Playlist(id) => collection(app, ui, id, now),','''            #[cfg(target_os="android")]
            Page::Playlist(id) if id.starts_with("mha:")=>mha_local_collection(app,ui,id,now),
            Page::Album(id) | Page::Playlist(id) => collection(app, ui, id, now),''')
s=change(s,'    // Downloads are on this computer; the rest is the account\'s.','''    #[cfg(target_os="android")]
    if tab==LibTab::Playlists{mha_library_cards(app,ui);return;}
    #[cfg(target_os="android")]
    if tab==LibTab::Songs{mha_favorites(app,ui,now);return;}
    // Downloads are on this computer; the rest is the account's.''')
s=change(s,'LibTab::ALL.into_iter().filter(|t|app.show_podcasts||*t!=LibTab::Podcasts)','LibTab::ALL.into_iter().filter(|t|*t!=LibTab::Top100&&(app.show_podcasts||*t!=LibTab::Podcasts))')
s=change(s,'                        pill(ui, crate::tr!("ui-downloaded"), Some(icon::CHECK), false).on_hover_text(tip);','''                        let r=pill(ui, crate::tr!("ui-downloaded"), Some(if cfg!(target_os="android"){icon::DOWNLOAD}else{icon::CHECK}), false).on_hover_text(tip);
                        if cfg!(target_os="android"){widgets::icon_at(ui,r.rect.center(),icon::DOWNLOAD,19.0,rows.accent);}''')
pages.write_text(s+MHA_LOCAL_PAGES)

np=root/"src/ui/nowplaying.rs";s=np.read_text()
s=change(s,'    let items=[(icon::HEART,liked),(icon::DOWNLOAD,downloaded),(icon::LINK,false),(icon::LIST_MUSIC,app.np_tab==NpTab::UpNext)];','''    let listed_video=app.current().is_some_and(|t|t.has_video());
    let available=listed_video||app.song_video().is_some()||app.shown_video().is_some();
    let video_on=app.shown_video().is_some();
    let items=[(icon::HEART,liked),(icon::DOWNLOAD,downloaded),(icon::MUSIC,!video_on),(icon::PICTURE_IN_PICTURE,video_on),(icon::LINK,false),(icon::LIST_MUSIC,false)];''')
s=change(s,'w/4.0,r.center().y),vec2((w/4.0-8.0).min(54.0),36.0)','w/6.0,r.center().y),vec2((w/6.0-5.0).min(48.0),36.0)')
s=change(s,'        widgets::icon_at(ui,cell.center(),glyph,20.0,if active{app.accent_color()}else{theme::text()});\n        if resp.clicked(){','''        let enabled=i!=3||available;
        let ink=if !enabled{theme::text_dim().gamma_multiply(0.45)}else if active{app.accent_color()}else{theme::text()};
        if i==3{
            let c=cell.center();
            let body=Rect::from_center_size(c-vec2(3.0,0.0),vec2(14.0,12.0));
            ui.painter().rect_stroke(body,3.0,egui::Stroke::new(1.7,ink),egui::StrokeKind::Inside);
            ui.painter().add(egui::Shape::line(vec![pos2(body.right(),c.y-3.0),c+vec2(11.0,-7.0),c+vec2(11.0,7.0),pos2(body.right(),c.y+3.0)],egui::Stroke::new(1.7,ink)));
        }else{widgets::icon_at(ui,cell.center(),glyph,20.0,ink);}
        if resp.clicked()&&enabled{''')
s=change(s,'                2=>app.actions.push(Action::Share(crate::model::Target::Song(heard.clone()))),','''                2=>{if app.show_video||video_on{
                    if listed_video{app.actions.push(Action::ToggleVideo);}else{app.actions.push(Action::SongVideo(false));}
                }},
                3=>{if !video_on{
                    if listed_video {if !app.show_video{app.actions.push(Action::ToggleVideo);}else{app.play_listed_upload();}}
                    else{app.actions.push(Action::SongVideo(true));}
                }else{app.show_video=true;}},
                4=>app.actions.push(Action::Share(crate::model::Target::Song(heard.clone()))),''')
# Retain the same scrollable controls when a real video is showing, not the
# desktop-only early-return video stage.
s=change(s,'    if let Some(video)=video{\n        if app.np_tab==NpTab::Art {video_stage(app,ui,content,video);return;}\n    }else if app.video.take().is_some(){app.video_frame=None;app.glow=None;app.restore_art();}','''    if video.is_none() && app.video.take().is_some(){app.video_frame=None;app.glow=None;app.restore_art();}''')
s=change(s,'            let (art,_)=ui.allocate_exact_size(Vec2::splat(side),Sense::hover());','''            let size=if video.is_some(){vec2(w.max(1.0),w*9.0/16.0)}else{Vec2::splat(side)};
            let (art,_)=ui.allocate_exact_size(size,Sense::hover());''')
s=change(s,'            if let Some((tex,shown))=cover_clip(app,ui.ctx(),track,px,now){','''            if let Some(v)=video{
                if let Some(tex)=video_frame(app,ui.ctx(),v){egui::Image::from_texture(&tex).corner_radius(12.0).paint_at(ui,art);}
            }else if let Some((tex,shown))=cover_clip(app,ui.ctx(),track,px,now){''')
np.write_text(s)
mod=root/"src/ui/mod.rs";s=mod.read_text()
s=change(s,' && self.np_tab != NpTab::Lyrics && self.shown_video().is_none()',' && self.np_tab != NpTab::Lyrics')
mod.write_text(s)
native=root/"src/ui/mha_native.rs";s=native.read_text()
s=change(s,'            match cmd.as_str(){','            if car_command(app,&cmd){continue;}\n            match cmd.as_str(){')
native.write_text(s+MHA_CAR_RUST)

# Music Mha reliability release
MHA_DIAGNOSTICS = "\nuse std::{io::Write,sync::Mutex,time::{SystemTime,UNIX_EPOCH}};\nstatic LOCK:Mutex<()>=Mutex::new(());\npub fn path()->std::path::PathBuf{crate::data_dir().join(\"mha-diagnostic.txt\")}\npub fn event(kind:&str,detail:&str){\n    if !cfg!(target_os=\"android\"){return;}\n    let _lock=LOCK.lock().unwrap_or_else(|e|e.into_inner());\n    let p=path();\n    if std::fs::metadata(&p).is_ok_and(|m|m.len()>512*1024){\n        let _=std::fs::remove_file(p.with_extension(\"old\"));\n        let _=std::fs::rename(&p,p.with_extension(\"old\"));\n    }\n    let time=SystemTime::now().duration_since(UNIX_EPOCH).unwrap_or_default().as_millis();\n    // Only caller-provided event categories, IDs, counters and state; never raw network errors or URLs.\n    let clean:String=detail.chars().filter(|c|!c.is_control()).take(240).collect();\n    if let Ok(mut file)=std::fs::OpenOptions::new().create(true).append(true).open(p){let _=writeln!(file,\"{time} UTC-ms | {kind} | {clean}\");}\n}\npub fn read()->String{\n    let _lock=LOCK.lock().unwrap_or_else(|e|e.into_inner());\n    let p=path();\n    let mut out=std::fs::read_to_string(p.with_extension(\"old\")).unwrap_or_default();\n    out.push_str(&std::fs::read_to_string(p).unwrap_or_default());\n    out.push_str(\"\\n--- Android ---\\n\");\n    out.push_str(&std::fs::read_to_string(crate::data_dir().join(\"mha-android-log.txt\")).unwrap_or_default());\n    out\n}\npub fn clear(){\n    let _lock=LOCK.lock().unwrap_or_else(|e|e.into_inner());\n    let p=path();let _=std::fs::remove_file(p.with_extension(\"old\"));let _=std::fs::remove_file(p);\n    let _=std::fs::remove_file(crate::data_dir().join(\"mha-android-log.txt\"));\n}\n"
MHA_DOWNLOAD_SERVICE = "package com.hacktex.ytmrs.port;\nimport android.app.*;\nimport android.content.*;\nimport android.os.*;\nimport java.io.*;\nimport org.json.JSONObject;\npublic class MhaDownloadService extends Service {\n    static volatile boolean running=false;\n    private static final int ID=7152;\n    private static final String CHANNEL=\"mha_downloads\";\n    private final Handler handler=new Handler(Looper.getMainLooper());\n    private PowerManager.WakeLock wake;\n    private long emptySince=0;\n    private String previous=\"\";\n    private Notification notification(JSONObject s,boolean done){\n        int total=s.optInt(\"total\"), finished=s.optInt(\"done\"), failed=s.optInt(\"failed\"), pending=s.optInt(\"pending\"), active=s.optInt(\"active\");\n        boolean paused=s.optBoolean(\"paused\");\n        PendingIntent open=PendingIntent.getActivity(this,7152,new Intent(this,MhaActivity.class).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP|Intent.FLAG_ACTIVITY_CLEAR_TOP).putExtra(\"mhaDownloads\",true),PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);\n        Notification.Builder b=new Notification.Builder(this,CHANNEL).setSmallIcon(android.R.drawable.stat_sys_download)\n            .setContentTitle((done?(failed>0?\"Con errores · Reintentar\":\"Completadas\"):paused?\"Pausadas\":\"Music Mha · Descargas\")+\" · \"+Math.max(0,finished-failed)+\"/\"+total)\n            .setContentText(Math.max(0,finished-failed)+\" completadas · \"+pending+\" pendientes · \"+failed+\" errores\")\n            .setStyle(new Notification.BigTextStyle().bigText(finished+\" de \"+total+\" procesadas · \"+active+\" activas · \"+pending+\" pendientes · \"+failed+\" errores\"))\n            .setProgress(Math.max(1,total),Math.min(total,Math.max(0,finished-failed)),total==0&&!done)\n            .setContentIntent(open).setOnlyAlertOnce(true).setOngoing(!done).setAutoCancel(done);\n        if(done&&failed>0)b.addAction(android.R.drawable.ic_popup_sync,\"Reintentar\",control(\"downloads_retry\",3));\n        if(!done){\n            String action=paused?\"downloads_resume\":\"downloads_pause\";\n            b.addAction(paused?android.R.drawable.ic_media_play:android.R.drawable.ic_media_pause,paused?\"Reanudar\":\"Pausar\",control(action,1));\n            b.addAction(android.R.drawable.ic_menu_close_clear_cancel,\"Cancelar pendientes\",control(\"downloads_cancel\",2));\n        }\n        return b.build();\n    }\n    private PendingIntent control(String action,int id){\n        return PendingIntent.getService(this,7200+id,new Intent(this,MhaDownloadService.class).setAction(action),PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);\n    }\n    @Override public void onCreate(){\n        super.onCreate();running=true;\n        getSystemService(NotificationManager.class).createNotificationChannel(new NotificationChannel(CHANNEL,\"Music Mha · Descargas\",NotificationManager.IMPORTANCE_LOW));\n        wake=getSystemService(PowerManager.class).newWakeLock(PowerManager.PARTIAL_WAKE_LOCK,\"MusicMha:downloads\");wake.setReferenceCounted(false);\n    }\n    private JSONObject state(){JSONObject s=MhaMediaService.read(new File(getFilesDir(),\"mha-download-state.json\"));return s==null?new JSONObject():s;}\n    private final Runnable tick=new Runnable(){public void run(){\n        if(!running)return;\n        if(MhaActivity.closing){stopForeground(STOP_FOREGROUND_REMOVE);stopSelf();return;}\n        JSONObject s=state();long now=System.currentTimeMillis();\n        boolean active=s.optInt(\"active\")+s.optInt(\"pending\")>0;\n        if(active){\n            emptySince=0;if(!wake.isHeld())wake.acquire(10*60*1000L);\n            String key=s.optInt(\"total\")+\":\"+s.optInt(\"done\")+\":\"+s.optInt(\"failed\")+\":\"+s.optInt(\"active\")+\":\"+s.optInt(\"pending\")+\":\"+s.optBoolean(\"paused\");\n            if(!key.equals(previous)){previous=key;getSystemService(NotificationManager.class).notify(ID,notification(s,false));}\n        }else{\n            if(emptySince==0)emptySince=now;\n            if(now-emptySince>2000){\n                stopForeground(STOP_FOREGROUND_REMOVE);\n                if(s.optInt(\"total\")>0)getSystemService(NotificationManager.class).notify(ID,notification(s,true));\n                stopSelf();return;\n            }\n        }\n        handler.postDelayed(this,700);\n    }};\n    @Override public int onStartCommand(Intent i,int flags,int id){\n        if(i!=null&&i.getAction()!=null&&i.getAction().startsWith(\"downloads_\"))MhaMediaService.sendCommand(this,i.getAction());\n        startForeground(ID,notification(state(),false));handler.removeCallbacks(tick);handler.post(tick);return START_NOT_STICKY;\n    }\n    @Override public void onTaskRemoved(Intent root){MhaActivity.closeTask(this);super.onTaskRemoved(root);}\n    @Override public void onDestroy(){running=false;handler.removeCallbacksAndMessages(null);if(wake!=null&&wake.isHeld())wake.release();super.onDestroy();}\n    @Override public IBinder onBind(Intent i){return null;}\n}\n"
MHA_DOWNLOAD_QUEUE = "\n#[cfg(target_os=\"android\")]\nfn mha_download_snapshot(q:&DownloadQueue){\n    let runs=&q.runs;\n    let total:usize=q.mha_completed_total+runs.iter().map(|r|r.total).sum::<usize>();\n    let done:usize=q.mha_completed_total+runs.iter().map(|r|r.done).sum::<usize>();\n    let failed:usize=q.mha_completed_failed+runs.iter().map(|r|r.failed.len()).sum::<usize>();\n    let pending=q.waiting.len();\n    let active=q.wanted.len().saturating_sub(pending);\n    let base=crate::data_dir();\n    let tmp=base.join(\"mha-download-state.tmp\");\n    let json=serde_json::json!({\"total\":total,\"done\":done,\"failed\":failed,\"active\":active,\"pending\":pending,\"paused\":MHA_DOWNLOAD_PAUSED.load(std::sync::atomic::Ordering::Relaxed)});\n    if std::fs::write(&tmp,json.to_string()).is_ok(){let _=std::fs::rename(tmp,base.join(\"mha-download-state.json\"));}\n    crate::mha_diag::event(\"downloads\",&format!(\"total={total} done={done} failed={failed} active={active} pending={pending}\"));\n}\n"

# Reliability update: typed diagnostic events, download foreground lifetime,
# local files before stale network buffers, and explicit Android audio routing.
(root/"src/mha_diag.rs").write_text(MHA_DIAGNOSTICS)
(root/"mha-native/MhaDownloadService.java").write_text(MHA_DOWNLOAD_SERVICE)
main=root/"src/main.rs";s=main.read_text()
s=change(s,'mod mha_library;','mod mha_library;\nmod mha_diag;')
main.write_text(s)
backend=root/"src/backend.rs";s=backend.read_text()
s=change(s,'        let runs = self.runs.clone();\n        self.runs.retain','        #[cfg(target_os="android")]\n        mha_download_snapshot(self);\n        let runs = self.runs.clone();\n        self.runs.retain')
# Single-song requests join the same queue on Android, so all download activity
# appears in the foreground service. Existing song/video alias logic is retained.
s=change(s,'                Req::Download { track: t, for_video } => {\n                    let (path, _) = self.download','''                Req::Download { track: t, for_video } => {
                    #[cfg(target_os="android")]
                    if for_video.is_none() && !t.music_video {
                        let _=self.queue_downloads(None,t.title.clone(),Some(vec![t.clone()]),true,me).await?;
                        return Ok(None);
                    }
                    let (path, _) = self.download''')
# The existing network throttle can wait indefinitely when the player's buffer
# is paused; use independent, bounded worker concurrency on Android instead.
s=change(s,'let ahead: Option<stream::Ahead> = behind_player.then(|| {','let ahead: Option<stream::Ahead> = (behind_player && !cfg!(target_os="android")).then(|| {')
s=change(s,'            let result = tokio::spawn(async move { this.download_listed(&song, folder).await }).await.unwrap_or_else(|e| Err(anyhow::anyhow!("{e}")));','''            let mut result = tokio::spawn(async move { this.download_listed(&song, folder).await }).await.unwrap_or_else(|e| Err(anyhow::anyhow!("{e}")));
            #[cfg(target_os="android")]
            for attempt in 1..=2 {
                if result.is_ok(){break;}
                let retry=result.as_ref().err().is_some_and(|e|{
                    let m=e.to_string().to_lowercase();
                    ["timeout","timed out","connection","network","dns","download stopped early","temporarily"].iter().any(|w|m.contains(w))
                });
                if !retry{break;}
                crate::mha_diag::event("download_retry",&format!("id={} attempt={attempt}",t.id));
                tokio::time::sleep(std::time::Duration::from_secs(3*attempt)).await;
                let f=self.batch.lock().unwrap().folder_for(&t.id);
                result=self.download_listed(&t,f).await;
            }''')
s=change(s,'        let shared = match ready {\n            Some(s) => {','''        // A file may have been saved since this network stream was prefetched.
        let local_id=video_id.clone();
        let local=tokio::task::spawn_blocking(move || crate::downloads::open(&local_id)).await?;
        let ready=if let Some(saved)=local{
            if let Some(old)=ready.as_ref(){self.cancel_if_not_current(old);}
            crate::mha_diag::event("play_source",&format!("id={video_id} source=local"));
            Some(saved)
        }else{
            crate::mha_diag::event("play_source",&format!("id={video_id} source=network_or_buffer"));
            ready
        };
        let shared = match ready {
            Some(s) => {''')
backend.write_text(s+MHA_DOWNLOAD_QUEUE)

audio=root/"src/audio.rs";s=audio.read_text()
s=change(s,'    DeviceLost,\n','    DeviceLost,\n    ReopenAndroidOutput,\n')
s=change(s,'            Ok(AudioCmd::DeviceLost) => {','''            Ok(AudioCmd::ReopenAndroidOutput) => {
                if cfg!(target_os="android") && (current!=0 || !fading.is_empty()){
                    let opened=output.open(tx.clone(),&status);
                    crate::mha_diag::event("audio_route_reopen",&format!("opened={opened} generation={current}"));
                    wake();
                }
            }
            Ok(AudioCmd::DeviceLost) => {
                crate::mha_diag::event("audio_device_lost",&format!("generation={current}"));''')
s=change(s,'                    log::info!("audio: output device gone, pausing");','''                    crate::mha_diag::event("audio_pause","output device removed");
                    log::info!("audio: output device gone, pausing");''')
s=change(s,'                log::debug!("audio: pause at {:?}", song_pos(&song_ms));','''                crate::mha_diag::event("audio_pause_command",&format!("generation={current} position_ms={}",song_pos(&song_ms).as_millis()));
                log::debug!("audio: pause at {:?}", song_pos(&song_ms));''')
s=change(s,'                log::debug!("audio: resume (generation {current})");','''                crate::mha_diag::event("audio_resume_command",&format!("generation={current}"));
                log::debug!("audio: resume (generation {current})");''')
audio.write_text(s)
playback=root/"src/ui/playback.rs";s=playback.read_text()
s=change(s,'        let reason = failure.reason;','        let reason = failure.reason;\n        crate::mha_diag::event("stream_interrupted",&format!("generation={} position_ms={}",self.generation,at.as_millis()));')
s=change(s,'    pub(super) fn toggle(&mut self) {','''    pub(super) fn toggle(&mut self) {
        #[cfg(target_os="android")]
        {self.mha_focus_resume=false;crate::mha_diag::event("toggle",&format!("was_playing={}",self.playing()));}''')
playback.write_text(s)
responses=root/"src/ui/responses.rs";s=responses.read_text()
s=change(s,'                AudioEvent::Error(e) => self.toast(e),','                AudioEvent::Error(e) => {crate::mha_diag::event("audio_error","audio engine reported error");self.toast(e);},')
s=change(s,'            Resp::Error(e) => {','            Resp::Error(e) => {\n                crate::mha_diag::event("backend_error","request failed");')
responses.write_text(s)
mod=root/"src/ui/mod.rs";s=mod.read_text()
s=change(s,'    mha_np_was_open: bool,','    mha_focus_resume: bool,\n    mha_np_was_open: bool,')
s=change(s,'            mha_np_was_open: false,','            mha_focus_resume: false,\n            mha_np_was_open: false,')
mod.write_text(s)
pages=root/"src/ui/pages.rs";s=pages.read_text()
s=change(s,'            settings_storage(app, ui);','''            settings_storage(app, ui);
            #[cfg(target_os="android")]
            settings_section(ui,"Diagnóstico",None,None,|ui|{
                ui.label("Registro local de reproducción, pausas, descargas y audio de Android.");
                if ui.button("Exportar diagnóstico (.txt)").clicked(){
                    let base=crate::data_dir();
                    if std::fs::write(base.join("mha-export-log.txt"),crate::mha_diag::read()).is_ok(){let _=std::fs::write(base.join("mha-export-request"),b"1");}
                }
                if ui.button("Copiar diagnóstico").clicked(){ui.ctx().copy_text(crate::mha_diag::read());}
                if ui.button("Limpiar registro").clicked(){crate::mha_diag::clear();}
            });''')
s=change(s,'fn search(app: &mut App, ui: &mut Ui, q: &str, now: f64) {','''fn search(app: &mut App, ui: &mut Ui, q: &str, now: f64) {
    #[cfg(target_os="android")]
    if !q.trim().is_empty() && app.search_all_shown().is_none(){
        let query=q.to_lowercase();
        let tracks:Vec<_>=crate::downloads::all().into_iter().filter(|t|{
            let text=format!("{} {} {}",t.title,t.artist_line(),t.album.as_ref().map(|a|a.name.as_str()).unwrap_or("")).to_lowercase();
            query.split_whitespace().all(|w|text.contains(w))
        }).take(40).collect();
        if !tracks.is_empty(){
            ui.label(RichText::new("Descargadas · Reproducción local").font(theme::bold(19.0)));
            let rows=Rows::new(app,now);
            for (i,t) in tracks.iter().enumerate(){
                let o=rows.opts(&app.liked,t,None,true);
                if track_row(ui,t,&o,&mut app.actions).clicked(){app.actions.push(Action::Play(tracks.clone(),i));}
            }
            ui.add_space(12.0);
        }
    }''')
pages.write_text(s)
native=root/"src/ui/mha_native.rs";s=native.read_text()
s=change(s,'            match cmd.as_str(){','''            match cmd.as_str(){
                "route_changed"=>{crate::mha_diag::event("route_changed","Android output added");app.audio.send(crate::audio::AudioCmd::ReopenAndroidOutput);},
                "focus_loss"=>{app.mha_focus_resume=false;if app.playing()||app.buffering{app.audio.send(crate::audio::AudioCmd::Pause);}},
                "focus_transient"=>{app.mha_focus_resume=app.playing()||app.buffering;if app.mha_focus_resume{app.audio.send(crate::audio::AudioCmd::Pause);}},
                "focus_gain"=>{if std::mem::take(&mut app.mha_focus_resume)&&!app.playing(){app.audio.send(crate::audio::AudioCmd::Resume);}},
                "open_downloads"=>app.go(Page::Library(LibTab::Downloads)),''')
s=change(s,'    let position=app.resume_at.unwrap_or_else(||app.audio.status.position());','''    let position=app.resume_at.unwrap_or_else(||app.audio.status.position());
    let key=(app.generation,app.playing(),app.buffering,app.ended);
    let state_id=egui::Id::new("mha-last-diagnostic-state");
    if ctx.data(|d|d.get_temp::<(u64,bool,bool,bool)>(state_id))!=Some(key){
        crate::mha_diag::event("playback_state",&format!("generation={} playing={} buffering={} ended={} position_ms={} id={}",key.0,key.1,key.2,key.3,position.as_millis(),track.map(|t|t.id.as_str()).unwrap_or("")));
        ctx.data_mut(|d|d.insert_temp(state_id,key));
    }''')
native.write_text(s)


# Background and UI performance release.
backend=root/"src/backend.rs";s=backend.read_text()
s=change(s,'    async fn download_worker(&self) {\n        loop {','''    async fn download_worker(&self) {
        loop {
            #[cfg(target_os="android")]
            while MHA_DOWNLOAD_PAUSED.load(std::sync::atomic::Ordering::Relaxed) {
                if self.batch.lock().unwrap().waiting.is_empty(){break;}
                tokio::time::sleep(std::time::Duration::from_millis(300)).await;
            }''')
s=change(s,'    pub fn cancel_downloads(&self, key: &str) {','''    #[cfg(target_os="android")]
    pub fn mha_download_control(&self,cmd:&str){
        if cmd=="downloads_cancel"{
            let keys:Vec<_>=self.batch.lock().unwrap().runs.iter().map(|r|r.key.clone()).collect();
            for key in keys{self.cancel_downloads(&key);}
            MHA_DOWNLOAD_PAUSED.store(false,std::sync::atomic::Ordering::Relaxed);
        }else{
            MHA_DOWNLOAD_PAUSED.store(cmd=="downloads_pause",std::sync::atomic::Ordering::Relaxed);
        }
        {let q=self.batch.lock().unwrap();if !q.runs.is_empty(){mha_download_snapshot(&q);}}
        self.wake();
    }
    pub fn cancel_downloads(&self, key: &str) {''')
s+='\n#[cfg(target_os="android")]\nstatic MHA_DOWNLOAD_PAUSED:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(false);\n'
backend.write_text(s)
native=root/"src/ui/mha_native.rs";s=native.read_text()
s=change(s,'            if car_command(app,&cmd){continue;}','''            if cmd.starts_with("downloads_"){app.backend.mha_download_control(&cmd);continue;}
            if car_command(app,&cmd){continue;}''')
# Pausing a notification is distinct from the toggle in the visual player.
s=change(s,'                "play" if !app.playing()=>app.toggle(),\n                "pause" if app.playing()=>app.toggle(),','''                "play" if !app.playing()&&!app.buffering=>app.toggle(),
                "pause" if app.playing()||app.buffering=>{app.mha_focus_resume=false;app.audio.send(crate::audio::AudioCmd::Pause);},''')
native.write_text(s)
mod=root/"src/ui/mod.rs";s=mod.read_text()
s=change(s,'        self.pump(ctx, now);','''        #[cfg(target_os="android")]
        let mha_pump_start=std::time::Instant::now();
        self.pump(ctx, now);
        #[cfg(target_os="android")]
        if mha_pump_start.elapsed().as_millis()>50{crate::mha_diag::event("slow_event_pump",&format!("ms={}",mha_pump_start.elapsed().as_millis()));}''')
s=change(s,'        for a in std::mem::take(&mut self.actions) {\n            self.apply(a);\n        }','''        for a in std::mem::take(&mut self.actions) {
            #[cfg(target_os="android")]
            let mha_action_at=std::time::Instant::now();
            self.apply(a);
            #[cfg(target_os="android")]
            if mha_action_at.elapsed().as_millis()>30{crate::mha_diag::event("slow_action",&format!("ms={}",mha_action_at.elapsed().as_millis()));}
        }''')
mod.write_text(s)

MHA_QUEUE_V2 = "\n#[cfg(target_os=\"android\")]\nfn mha_queue_file()->std::path::PathBuf{crate::data_dir().join(\"mha-download-queue-v2.json\")}\n#[cfg(target_os=\"android\")]\nfn mha_queue_persist(q:&DownloadQueue){\n    let p=mha_queue_file();let tmp=p.with_extension(\"tmp\");\n    match serde_json::to_vec(q).ok().and_then(|b|std::fs::write(&tmp,b).ok()).and_then(|_|std::fs::rename(&tmp,&p).ok()){\n        Some(())=>{},None=>crate::mha_diag::event(\"queue_save_error\",\"journal could not be saved\"),\n    }\n}\n#[cfg(target_os=\"android\")]\nfn mha_timeout()->u64{\n    std::fs::read_to_string(crate::data_dir().join(\"mha-download-timeout.txt\")).ok().and_then(|v|v.trim().parse::<u64>().ok()).unwrap_or(90).clamp(30,300)\n}\n#[cfg(target_os=\"android\")]\nfn mha_failure(e:&anyhow::Error)->&'static str{\n    let m=format!(\"{e:#}\").to_lowercase();\n    if m.contains(\"límite de almacenamiento\")||m.contains(\"no space\")||m.contains(\"storage full\"){ \"storage_limit\" }\n    else if m.contains(\"permission denied\")||m.contains(\"read-only\"){ \"storage_permission\" }\n    else if m.contains(\"timeout\")||m.contains(\"timed out\"){ \"timeout\" }\n    else if m.contains(\"no song version\"){ \"song_version_not_found\" }\n    else if m.contains(\"403\")||m.contains(\"429\")||m.contains(\"refused\"){ \"http_refused\" }\n    else if m.contains(\"network\")||m.contains(\"connection\")||m.contains(\"dns\"){ \"network\" }\n    else if m.contains(\"opus\"){ \"format\" }\n    else if m.contains(\"unavailable\")||m.contains(\"private\")||m.contains(\"not available\"){ \"unavailable\" }\n    else if m.contains(\"early\")||m.contains(\"invalid audio\"){ \"incomplete_audio\" }\n    else { \"other\" }\n}\n\n#[cfg(target_os=\"android\")]\nfn mha_parallel()->usize{\n    std::fs::read_to_string(crate::data_dir().join(\"mha-download-parallel.txt\")).ok().and_then(|x|x.trim().parse::<usize>().ok()).unwrap_or(1).clamp(1,3)\n}\n"
MHA_SCAN_V2 = "\n#[cfg(target_os=\"android\")]\nstatic MHA_SCANNING:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(false);\n#[cfg(target_os=\"android\")]\nstatic MHA_SCAN_RESULT:Mutex<Option<String>>=Mutex::new(None);\n#[cfg(target_os=\"android\")]\npub fn scanning()->bool{MHA_SCANNING.load(std::sync::atomic::Ordering::Relaxed)}\n#[cfg(target_os=\"android\")]\npub fn scan_result()->Option<String>{MHA_SCAN_RESULT.lock().unwrap().take()}\n#[cfg(target_os=\"android\")]\nfn mha_audio_valid(path:&Path)->bool{\n    use std::io::Read;\n    let Ok(mut f)=std::fs::File::open(path)else{return false};\n    if f.metadata().map_or(true,|m|m.len()<128){return false}\n    let mut head=[0u8;12];\n    if f.read_exact(&mut head).is_err(){return false}\n    &head[4..8]==b\"ftyp\"||&head[..4]==b\"OggS\"||head[..4]==[0x1a,0x45,0xdf,0xa3]\n}\n#[cfg(target_os=\"android\")]\nfn mha_file_id(path:&Path)->Option<String>{\n    use sha2::{Digest,Sha256};use std::io::Read;\n    let mut f=std::fs::File::open(path).ok()?;let mut hash=Sha256::new();let mut buf=[0u8;65536];\n    loop{let n=f.read(&mut buf).ok()?;if n==0{break}hash.update(&buf[..n]);}\n    Some(format!(\"mha-file:{:x}\",hash.finalize()))\n}\n#[cfg(target_os=\"android\")]\npub fn scan_existing(){\n    use std::sync::atomic::Ordering;\n    if MHA_SCANNING.swap(true,Ordering::AcqRel){return}\n    std::thread::spawn(||{\n        let result=std::panic::catch_unwind(||{\n            let root=folder();\n            mha_restore_backup(&root);\n            let mut stack=vec![root.clone()];let mut files=Vec::new();let mut inaccessible=0;\n            while let Some(dir)=stack.pop(){\n                let Ok(entries)=std::fs::read_dir(dir)else{inaccessible+=1;continue};\n                for entry in entries.flatten(){\n                    let Ok(kind)=entry.file_type()else{continue};\n                    let p=entry.path();\n                    if kind.is_dir(){stack.push(p);}\n                    else if kind.is_file()&&p.extension().is_some_and(|e|matches!(e.to_str().unwrap_or(\"\").to_ascii_lowercase().as_str(),\"m4a\"|\"opus\"|\"webm\"|\"ogg\")){\n                        files.push(p);\n                    }\n                }\n            }\n            let found=files.len();let mut imported=0;let mut known=0;let mut invalid=0;\n            let old=STATE.read().unwrap().index.clone();\n            let existing:HashMap<PathBuf,String>=old.iter().map(|(id,e)|(e.path.canonicalize().unwrap_or_else(|_|e.path.clone()),id.clone())).collect();\n            for p in files{\n                if !mha_audio_valid(&p){invalid+=1;continue}\n                let p=p.canonicalize().unwrap_or(p);\n                if let Some(id)=existing.get(&p){known+=1;if let Some(bytes)=cover(id){crate::mha_art::save(id,old.get(id).and_then(|e|e.track.as_ref().or(e.song.as_ref())).map(|t|t.thumbs.as_slice()).unwrap_or_default(),&bytes);}continue}\n                let Some(fallback)=mha_file_id(&p)else{invalid+=1;continue};\n                let mut t=from_tags(&fallback,&p);\n                // Reattach a missing indexed song only when title, artists and album agree uniquely.\n                let matches:Vec<_>=old.iter().filter(|(_,e)|!e.path.is_file()&&e.track.as_ref().or(e.song.as_ref()).is_some_and(|x|!t.artists.is_empty()&&x.title.eq_ignore_ascii_case(&t.title)&&x.artist_line().eq_ignore_ascii_case(&t.artist_line())&&x.album.as_ref().map(|a|a.name.to_lowercase())==t.album.as_ref().map(|a|a.name.to_lowercase()))).collect();\n                let (id,mut entry)=if matches.len()==1{let(id,e)=matches[0];(id.clone(),e.clone())}else{\n                    (fallback.clone(),Entry{path:p.clone(),duration_ms:mha_duration(&p),loudness_db:None,stands_for:None,videos:Vec::new(),song:None,track:None,list:None})\n                };\n                t.id=id.clone();\n                entry.path=p.clone();\n                if entry.track.is_none(){entry.track=Some(t.clone());}\n                if let Ok(tags)=read_tags(&p){if let Some(bytes)=tags.cover{crate::mha_art::save(&id,entry.track.as_ref().map(|x|x.thumbs.as_slice()).unwrap_or_default(),&bytes);}}\n                let mut st=STATE.write().unwrap();\n                if st.index.get(&id).is_some_and(|e|e.path.is_file()){known+=1;continue}\n                st.index.insert(id.clone(),entry);st.gone.remove(&id);st.saved.push(id);imported+=1;\n            }\n            {let mut st=STATE.write().unwrap();st.relink();}\n            write_index();LOOKS.fetch_add(1,Ordering::Relaxed);\n            mha_backup_mark(&root);mha_backup_now();\n            crate::mha_diag::event(\"scan_complete\",&format!(\"found={found} imported={imported} known={known} invalid={invalid} inaccessible={inaccessible}\"));\n            format!(\"Escaneo: {found} archivos, {imported} recuperados, {known} existentes, {invalid} inválidos, {inaccessible} carpetas inaccesibles.\")\n        });\n        *MHA_SCAN_RESULT.lock().unwrap()=Some(result.unwrap_or_else(|_|\"Escaneo interrumpido; no se eliminaron archivos.\".into()));\n        MHA_SCANNING.store(false,Ordering::Release);\n    });\n}\n#[cfg(target_os=\"android\")]\npub fn mha_indexed()->Vec<Track>{\n    let st=STATE.read().unwrap();\n    st.index.iter().filter(|(id,_)|!st.gone.contains(*id)).filter_map(|(id,e)|{\n        let mut t=e.track.as_ref().or(e.song.as_ref())?.clone();t.id=id.clone();t.music_video=false;t.video=false;\n        if e.duration_ms>0{t.duration=Some((e.duration_ms/1000) as u32);}\n        Some(t)\n    }).collect()\n}\n"
MHA_ART_V2 = "\nuse crate::model::{Thumb,Track};\nuse std::{path::PathBuf,sync::{Mutex,LazyLock},collections::{HashMap,HashSet}};\nuse sha2::{Sha256,Digest};\nfn key(s:&str)->String{format!(\"{:x}\",Sha256::digest(s.as_bytes()))}\nfn dir()->PathBuf{crate::data_dir().join(\"mha-covers\")}\nfn file(s:&str)->PathBuf{dir().join(format!(\"{}.png\",key(s)))}\nstatic READY:LazyLock<Mutex<HashSet<String>>>=LazyLock::new(||Mutex::new(HashSet::new()));\nstatic LOADING:LazyLock<Mutex<HashSet<String>>>=LazyLock::new(||Mutex::new(HashSet::new()));\nstatic MISS:LazyLock<Mutex<HashMap<String,std::time::Instant>>>=LazyLock::new(||Mutex::new(HashMap::new()));\npub fn save(id:&str,thumbs:&[Thumb],bytes:&[u8]){\n    if !cfg!(target_os=\"android\")||bytes.len()>16*1024*1024{return}\n    let Ok(im)=image::load_from_memory(bytes)else{return};\n    let mut out=std::io::Cursor::new(Vec::new());\n    if im.thumbnail(720,720).write_to(&mut out,image::ImageFormat::Png).is_err(){return}\n    let _=std::fs::create_dir_all(dir());\n    let keys=std::iter::once(format!(\"track:{id}\")).chain(thumbs.iter().map(|t|t.url.clone()));\n    for k in keys{\n        let p=file(&k);let tmp=p.with_extension(\"part\");\n        if std::fs::write(&tmp,out.get_ref()).is_ok()&&std::fs::rename(tmp,p).is_ok(){MISS.lock().unwrap().remove(&k);}\n    }\n}\npub fn track_file(id:&str)->PathBuf{file(&format!(\"track:{id}\"))}\npub fn track_thumbs(t:&Track)->Vec<Thumb>{\n    if !cfg!(target_os=\"android\"){return t.thumbs.clone()}\n    let mut out=t.thumbs.clone();\n    if out.is_empty(){out.push(Thumb{url:format!(\"mha-track:{}\",t.id),width:512,height:512});}\n    out\n}\npub fn track_uri(ctx:&egui::Context,id:&str)->Option<String>{\n    if !cfg!(target_os=\"android\"){return None}\n    cached(ctx,&format!(\"mha-track:{id}\"))\n}\npub fn cached(ctx:&egui::Context,base:&str)->Option<String>{\n    if !cfg!(target_os=\"android\"){return None}\n    let k=base.strip_prefix(\"mha-track:\").map(|id|format!(\"track:{id}\")).unwrap_or_else(||base.to_owned());\n    let uri=format!(\"bytes://mha-{}.png\",key(&k));\n    if READY.lock().unwrap().contains(&k){return Some(uri)}\n    if MISS.lock().unwrap().get(&k).is_some_and(|at|at.elapsed().as_secs()<30){return None}\n    if LOADING.lock().unwrap().insert(k.clone()){\n        let ctx=ctx.clone();let uri=uri.clone();\n        std::thread::spawn(move||{\n            let mut bytes=std::fs::read(file(&k)).ok();\n            if bytes.is_none(){if let Some(id)=k.strip_prefix(\"track:\"){if let Some(b)=crate::downloads::cover(id){save(id,&[],&b);bytes=std::fs::read(file(&k)).ok();}}}\n            if let Some(bytes)=bytes{ctx.include_bytes(uri,bytes);READY.lock().unwrap().insert(k.clone());ctx.request_repaint();}\n            else{MISS.lock().unwrap().insert(k.clone(),std::time::Instant::now());}\n            LOADING.lock().unwrap().remove(&k);\n        });\n    }\n    None\n}\n"
MHA_HISTORY_V2 = "\n#[derive(Clone,serde::Serialize,serde::Deserialize)]\npub struct HistoryItem{pub at:u64,pub track:Track}\nstatic HISTORY:OnceLock<Mutex<Vec<HistoryItem>>>=OnceLock::new();\nfn history_path()->std::path::PathBuf{crate::data_dir().join(\"mha-history.json\")}\nfn history_state()->&'static Mutex<Vec<HistoryItem>>{HISTORY.get_or_init(||Mutex::new(std::fs::read(history_path()).ok().and_then(|b|serde_json::from_slice(&b).ok()).unwrap_or_default()))}\npub fn history()->Vec<HistoryItem>{history_state().lock().unwrap().clone()}\nfn history_save(h:&[HistoryItem]){\n    let p=history_path();let tmp=p.with_extension(\"tmp\");\n    if let Ok(b)=serde_json::to_vec(h){if std::fs::write(&tmp,b).is_ok(){let _=std::fs::rename(tmp,p);}}\n}\npub fn record(t:Track){\n    let mut h=history_state().lock().unwrap();let at=crate::unix_secs() as u64;\n    h.insert(0,HistoryItem{at,track:t});h.truncate(10000);history_save(&h);\n}\npub fn remove_history(at:u64,id:&str){let mut h=history_state().lock().unwrap();h.retain(|x|x.at!=at||x.track.id!=id);history_save(&h);}\npub fn clear_history(){let mut h=history_state().lock().unwrap();h.clear();history_save(&h);}\n#[cfg(target_os=\"android\")]\npub fn groups(artists:bool)->Vec<Playlist>{\n    use std::collections::BTreeMap;use sha2::{Digest,Sha256};\n    let mut groups:BTreeMap<String,Playlist>=BTreeMap::new();\n    for t in crate::downloads::mha_indexed(){\n        let names:Vec<(String,String)>=if artists{\n            if t.artists.is_empty(){vec![(\"Artista desconocido\".into(),\"unknown\".into())]}else{t.artists.iter().map(|a|(a.name.clone(),a.name.trim().to_lowercase())).collect()}\n        }else{\n            let name=t.album.as_ref().map(|a|a.name.clone()).unwrap_or_else(||\"Sin álbum\".into());\n            let k=format!(\"{}|{}\",name.trim().to_lowercase(),t.artists.first().map(|a|a.name.trim().to_lowercase()).unwrap_or_default());\n            vec![(name,k)]\n        };\n        for (name,k) in names{\n            let id=format!(\"mha:{}:{:x}\",if artists{\"artist\"}else{\"album\"},Sha256::digest(k.as_bytes()));\n            let p=groups.entry(id.clone()).or_insert_with(||Playlist{id,title:name,tracks:Vec::new(),thumbs:crate::mha_art::track_thumbs(&t),source:None});\n            if !p.tracks.iter().any(|x|x.id==t.id){p.tracks.push(t.clone());}\n        }\n    }\n    let mut out:Vec<_>=groups.into_values().collect();\n    for p in &mut out{p.tracks.sort_by(|a,b|a.track_nr.cmp(&b.track_nr).then_with(||a.title.to_lowercase().cmp(&b.title.to_lowercase())));}\n    out.sort_by_key(|p|p.title.to_lowercase());out\n}\n"
MHA_PAGES_V2 = "\n#[cfg(target_os=\"android\")]\nfn mha_catalog(app:&mut App,ui:&mut Ui,artists:bool){\n    let id=egui::Id::new((\"mha-catalog\",artists));\n    let stamp=(crate::downloads::looks(),crate::downloads::saves());\n    let cached=ui.ctx().data(|d|d.get_temp::<((u64,usize),std::sync::Arc<Vec<crate::mha_library::Playlist>>)>(id));\n    let groups=match cached{Some((old,g)) if old==stamp=>g,_=>{\n        let g=std::sync::Arc::new(crate::mha_library::groups(artists));\n        ui.ctx().data_mut(|d|d.insert_temp(id,(stamp,g.clone())));g\n    }};\n    if groups.is_empty(){ui.label(\"Todavía no hay canciones descargadas.\");return}\n    let columns=if artists{5}else{4};\n    let spacing=6.0;\n    let w=((ui.available_width()-spacing*(columns-1) as f32-2.0)/columns as f32).floor().max(12.0);\n    for line in groups.chunks(columns){\n        ui.horizontal(|ui|{ui.spacing_mut().item_spacing.x=spacing;for p in line{\n            let c=Card{title:p.title.clone(),subtitle:format!(\"{} canciones descargadas\",p.tracks.len()),thumbs:p.thumbs.clone(),target:Target::Playlist(p.id.clone()),round:artists,links:Vec::new()};\n            card(ui,&c,w,false,None,&mut app.actions);\n        }});ui.add_space(8.0);\n    }\n}\n#[cfg(target_os=\"android\")]\nfn mha_history(app:&mut App,ui:&mut Ui,now:f64){\n    let entries=crate::mha_library::history();\n    if entries.is_empty(){ui.label(\"Tu historial de reproducción aparecerá aquí.\");return}\n    let confirm=egui::Id::new(\"mha-history-confirm\");\n    let pending=ui.ctx().data(|d|d.get_temp::<bool>(confirm)).unwrap_or(false);\n    if ui.button(if pending{\"Confirmar: limpiar historial\"}else{\"Limpiar historial\"}).clicked(){\n        if pending{crate::mha_library::clear_history();ui.ctx().data_mut(|d|d.insert_temp(confirm,false));return;}\n        ui.ctx().data_mut(|d|d.insert_temp(confirm,true));\n    }\n    let tracks:Vec<_>=entries.iter().map(|e|e.track.clone()).collect();\n    let rows=Rows::new(app,now);\n    let mut day=u64::MAX;\n    for (i,e) in entries.iter().take(500).enumerate(){\n        let d=e.at/86400;\n        if d!=day{\n            day=d;let ago=(crate::unix_secs() as u64/86400).saturating_sub(d);\n            ui.add_space(8.0);ui.label(RichText::new(if ago==0{\"Hoy (UTC)\".into()}else if ago==1{\"Ayer (UTC)\".into()}else{format!(\"Hace {ago} días (UTC)\")}).font(theme::bold(16.0)));\n        }\n        let o=rows.opts(&app.liked,&e.track,None,true);\n        if track_row(ui,&e.track,&o,&mut app.actions).clicked(){app.actions.push(Action::Play(tracks.clone(),i));}\n        ui.horizontal(|ui|{\n            let minute=e.at%86400/60;ui.label(format!(\"{:02}:{:02} UTC\",minute/60,minute%60));\n            if ui.small_button(\"Quitar del historial\").clicked(){crate::mha_library::remove_history(e.at,&e.track.id);}\n        });\n    }\n}\n"

# Queue recovery, local library and offline artwork release.
(root/"src/mha_art.rs").write_text(MHA_ART_V2)
main=root/"src/main.rs";s=main.read_text()
s=change(s,'mod mha_diag;','mod mha_diag;\nmod mha_art;')
main.write_text(s)
lib=root/"src/mha_library.rs";lib.write_text(lib.read_text()+MHA_HISTORY_V2)
downloads=root/"src/downloads.rs";s=downloads.read_text()
s=change(s,'#[derive(Clone, Debug, PartialEq)]\npub struct ListFolder','#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]\npub struct ListFolder')
s=change(s,'    let data = std::fs::read(&entry.path).ok()?;','    #[cfg(target_os="android")]\n    if !mha_audio_valid(&entry.path){return None;}\n    let data = std::fs::read(&entry.path).ok()?;')
s=change(s,'    let path = path(song_id)?;\n    if let Some(v) = for_video {','    let path = path(song_id)?;\n    #[cfg(target_os="android")]\n    if !mha_audio_valid(&path){return None;}\n    if let Some(v) = for_video {')
s=change(s,'    let tagged = match ext {','    #[cfg(target_os="android")]\n    if let Some(bytes)=cover.as_ref(){crate::mha_art::save(&t.id,&t.thumbs,bytes);}\n    let tagged = match ext {')
s=change(s,'    t\n}\n\n/// A song downloaded before','    #[cfg(target_os="android")]\n    {t.thumbs=crate::mha_art::track_thumbs(&t);}\n    t\n}\n\n/// A song downloaded before')
downloads.write_text(s+MHA_SCAN_V2)

backend=root/"src/backend.rs";s=backend.read_text()
s=change(s,'#[derive(Clone, Debug, Default)]\npub struct DownloadRun','#[derive(Clone, Debug, Default,serde::Serialize,serde::Deserialize)]\npub struct DownloadRun')
s=change(s,'#[derive(Default)]\nstruct DownloadQueue {','#[derive(Default,serde::Serialize,serde::Deserialize)]\n#[serde(default)]\nstruct DownloadQueue {')
s=change(s,'    workers: usize,','    #[serde(skip)]\n    workers: usize,')
s=change(s,'    saving: std::collections::HashSet<String>,','    #[serde(skip)]\n    saving: std::collections::HashSet<String>,')
s=change(s,'    selections: usize,','''    selections: usize,
    mha_inflight:std::collections::HashMap<String,Track>,
    mha_attempts:std::collections::HashMap<String,u8>,
    mha_failed:std::collections::HashMap<String,Track>,
    mha_completed_total:usize,
    mha_completed_failed:usize,
    mha_paused:bool,''')
s=change(s,'        self.runs.retain(|r| !r.finished());\n        Resp::Downloads(runs)','''        #[cfg(target_os="android")]
        {
            for r in self.runs.iter().filter(|r|r.finished()){
                self.mha_completed_total+=r.total;
                self.mha_completed_failed+=r.failed.len();
            }
        }
        self.runs.retain(|r| !r.finished());
        #[cfg(target_os="android")]
        mha_queue_persist(self);
        Resp::Downloads(runs)''')
s=change(s,'        let skipped = listed.saturating_sub(todo.len());','''        #[cfg(target_os="android")]
        if self.runs.is_empty()&&self.wanted.is_empty(){self.mha_completed_total=0;self.mha_completed_failed=0;}
        let skipped = listed.saturating_sub(todo.len());''')
s=change(s,'        for t in todo {\n            match self.wanted.get_mut(&t.id) {','''        for t in todo {
            self.mha_failed.remove(&t.id);
            match self.wanted.get_mut(&t.id) {''')
s=change(s,'        let next = self.waiting.pop_front();','''        let next = self.waiting.pop_front();
        #[cfg(target_os="android")]
        if let Some(t)=&next{self.mha_inflight.insert(t.id.clone(),t.clone());mha_queue_persist(self);}''')
s=change(s,'        for key in self.wanted.remove(&t.id).unwrap_or_default() {','''        self.mha_inflight.remove(&t.id);
        self.mha_attempts.remove(&t.id);
        if result.is_err(){self.mha_failed.insert(t.id.clone(),t.clone());}else{self.mha_failed.remove(&t.id);}
        for key in self.wanted.remove(&t.id).unwrap_or_default() {''')
# Replace the worker's old error-specific retry loop with timeout, abort, and tail retry.
a=s.index('            let mut result = tokio::spawn(async move { this.download_listed(&song, folder).await })')
b=s.index('            self.wake();',a)
s=s[:a]+'''            let mut task=tokio::spawn(async move { this.download_listed(&song, folder).await });
            #[cfg(target_os="android")]
            let result=match tokio::time::timeout(std::time::Duration::from_secs(mha_timeout()),&mut task).await{
                Ok(r)=>r.unwrap_or_else(|_|Err(anyhow::anyhow!("download worker stopped"))),
                Err(_)=>{task.abort();let _=task.await;Err(anyhow::anyhow!("download timeout"))}
            };
            #[cfg(not(target_os="android"))]
            let result=task.await.unwrap_or_else(|e|Err(anyhow::anyhow!("{e}")));
            #[cfg(target_os="android")]
            if let Err(e)=&result{
                let kind=mha_failure(e);
                let (retry,attempt,alone)={
                    let mut q=self.batch.lock().unwrap();
                    let attempt=q.mha_attempts.get(&t.id).copied().unwrap_or(0)+1;
                    let retry=attempt<3&&!matches!(kind,"storage_limit"|"storage_permission"|"unavailable"|"format")&&q.wanted.get(&t.id).is_some_and(|keys|keys.iter().any(|k|q.runs.iter().any(|r|&r.key==k&&!r.cancelled)));
                    crate::mha_diag::event("download_failed",&format!("id={} title={} cause={kind} attempt={attempt} retry={retry}",t.id,t.title));
                    if retry{
                        q.mha_attempts.insert(t.id.clone(),attempt);
                        q.mha_inflight.remove(&t.id);
                        q.waiting.push_back(t.clone());
                        mha_queue_persist(&q);mha_download_snapshot(&q);
                    }
                    (retry,attempt,q.waiting.len()<=1)
                };
                if retry{
                    if alone{tokio::time::sleep(std::time::Duration::from_secs(5*u64::from(attempt))).await;}
                    self.wake();continue;
                }
            }
            {
                let mut q=self.batch.lock().unwrap();
                q.finish(&t,&result);
                let _=self.tx.send(q.snapshot());
            }
'''+s[b:]
# Lyrics retrieval is optional; never block a saved song or the worker for it.
s=change(s,'        let found = self.lyrics_for(&song).await.sources.len();','''        let found=tokio::time::timeout(std::time::Duration::from_secs(12),self.lyrics_for(&song)).await.map(|v|v.sources.len()).unwrap_or(0);''')
s=change(s,'        if cmd=="downloads_cancel"{','''        if cmd=="downloads_retry"{
            let mut q=self.batch.lock().unwrap();
            let tracks:Vec<_>=q.mha_failed.values().cloned().collect();
            if !tracks.is_empty(){
                q.add(None,"Reintentos pendientes".into(),tracks.len(),tracks,None);
                for _ in 0..q.more_workers(){let this=self.clone();self.rt.spawn(async move{this.download_worker().await;});}
            }
            MHA_DOWNLOAD_PAUSED.store(false,std::sync::atomic::Ordering::Relaxed);
            q.mha_paused=false;
            let _=self.tx.send(q.snapshot());self.wake();return;
        }
        if cmd=="downloads_cancel"{''')
s=change(s,'        {let q=self.batch.lock().unwrap();if !q.runs.is_empty(){mha_download_snapshot(&q);}}','''        {let mut q=self.batch.lock().unwrap();q.mha_paused=MHA_DOWNLOAD_PAUSED.load(std::sync::atomic::Ordering::Relaxed);
        if cmd=="downloads_cancel"{q.mha_failed.clear();}
        mha_queue_persist(&q);if !q.runs.is_empty(){mha_download_snapshot(&q);}}''')
s=change(s,'    pub fn mha_download_control(&self,cmd:&str){','''    pub fn mha_restore_downloads(&self){
        let Ok(bytes)=std::fs::read(mha_queue_file())else{return};
        let Ok(mut restored)=serde_json::from_slice::<DownloadQueue>(&bytes)else{crate::mha_diag::event("queue_restore_error","invalid journal");return};
        for (_,t) in std::mem::take(&mut restored.mha_inflight){
            if restored.wanted.contains_key(&t.id)&&!restored.waiting.iter().any(|x|x.id==t.id){restored.waiting.push_front(t);}
        }
        let mut q=self.batch.lock().unwrap();
        if !q.wanted.is_empty(){return}
        MHA_DOWNLOAD_PAUSED.store(restored.mha_paused,std::sync::atomic::Ordering::Relaxed);
        *q=restored;
        for _ in 0..q.more_workers(){let this=self.clone();self.rt.spawn(async move{this.download_worker().await;});}
        if !q.runs.is_empty(){let _=self.tx.send(q.snapshot());}
        self.wake();
    }
    #[cfg(target_os="android")]
    pub fn mha_repair_covers(&self){
        static REPAIRING:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(false);
        if REPAIRING.swap(true,std::sync::atomic::Ordering::AcqRel){return}
        let this=self.clone();self.rt.spawn(async move{
            let tracks=crate::downloads::mha_indexed();
            let lists=crate::mha_library::snapshot().lists;
            let mut count=0;
            for t in tracks{
                if crate::mha_art::track_file(&t.id).is_file(){continue}
                let id=t.id.clone();let b=tokio::task::spawn_blocking(move||crate::downloads::cover(&id)).await.ok().flatten();
                let b=match b{
                    Some(b)=>Some(b),
                    None=>match crate::model::pick(&t.thumbs,120).map(|u|sized(u,720)){
                        Some(url)=>tokio::time::timeout(std::time::Duration::from_secs(15),async{this.http().get(url).send().await.ok()?.error_for_status().ok()?.bytes().await.ok().map(|x|x.to_vec())}).await.ok().flatten(),
                        None=>None
                    }
                };
                if let Some(b)=b{let _=tokio::task::spawn_blocking(move||crate::mha_art::save(&t.id,&t.thumbs,&b)).await;count+=1;}
            }
            for p in lists{
                if let Some(url)=crate::model::pick(&p.thumbs,120).map(|u|sized(u,720)){
                    if let Ok(Some(b))=tokio::time::timeout(std::time::Duration::from_secs(15),async{this.http().get(url).send().await.ok()?.error_for_status().ok()?.bytes().await.ok().map(|x|x.to_vec())}).await{
                        let _=tokio::task::spawn_blocking(move||crate::mha_art::save(&p.id,&p.thumbs,&b)).await;
                    }
                }
            }
            crate::mha_diag::event("art_repair",&format!("tracks={count}"));REPAIRING.store(false,std::sync::atomic::Ordering::Release);
            this.wake();
        });
    }
    #[cfg(target_os="android")]
    pub fn mha_download_control(&self,cmd:&str){''')
backend.write_text(s+MHA_QUEUE_V2)
mod=root/"src/ui/mod.rs";s=mod.read_text()
s=change(s,'        crate::lastfm::init(backend.data_dir());','        #[cfg(target_os="android")]\n        backend.mha_restore_downloads();\n        crate::lastfm::init(backend.data_dir());')
mod.write_text(s)

actions=root/"src/ui/actions.rs";s=actions.read_text()
s=change(s,'                self.toggle()\n            }\n            Action::PlayFound(tracks, i) => {','                if !self.playing()&&!self.buffering{self.toggle();}\n            }\n            Action::PlayFound(tracks, i) => {')
actions.write_text(s)

pages=root/"src/ui/pages.rs";s=pages.read_text()
s=change(s,'    } else if current.is(&t.id) {\n        Action::TogglePlay','    } else if current.is(&t.id) {\n        Action::Play(vec![t.clone()],0)')
s=change(s,'    if tab==LibTab::Songs{mha_favorites(app,ui,now);return;}','''    if tab==LibTab::Songs{mha_favorites(app,ui,now);return;}
    #[cfg(target_os="android")]
    if tab==LibTab::Artists||tab==LibTab::Albums{
        mha_catalog(app,ui,tab==LibTab::Artists);if !app.logged_in{return;}
    }
    #[cfg(target_os="android")]
    if tab==LibTab::History{mha_history(app,ui,now);return;}''')
s=change(s,'        mha_download_settings(app,ui);','''        {
            mha_download_settings(app,ui);
            if ui.add_enabled(!crate::downloads::scanning(),egui::Button::new("Escanear y recuperar canciones existentes")).clicked(){crate::downloads::scan_existing();}
            if crate::downloads::scanning(){ui.label("Escaneando archivos sin modificar originales...");}
            if ui.button("Reparar portadas offline").clicked(){app.backend.mha_repair_covers();}
            if ui.button("Reintentar todas las descargas fallidas").clicked(){app.backend.mha_download_control("downloads_retry");}
            if ui.button("Recuperar listas incompletas").clicked(){
                for p in crate::mha_library::snapshot().lists.into_iter().filter(|p|p.source.is_some()){
                    if !crate::downloads::all_listed(&p.tracks){app.actions.push(Action::DownloadMany(Some(Target::Playlist(p.id)),p.title,Some(p.tracks)));}
                }
            }
            let path=crate::data_dir().join("mha-download-timeout.txt");
            let id=egui::Id::new("mha-timeout-setting");
            let mut seconds=ui.ctx().data(|d|d.get_temp::<u64>(id)).unwrap_or_else(||std::fs::read_to_string(&path).ok().and_then(|x|x.trim().parse().ok()).unwrap_or(90));
            if ui.add(egui::Slider::new(&mut seconds,30..=300).text("Tiempo máximo por canción (s)")).changed(){let _=std::fs::write(&path,seconds.to_string());}
            ui.ctx().data_mut(|d|d.insert_temp(id,seconds));
        }''')
pages.write_text(s+MHA_PAGES_V2)

widgets=root/"src/ui/widgets.rs";s=widgets.read_text()
s=change(s,'    let want = sized(base, px);','    if let Some(local)=crate::mha_art::cached(ctx,base){return local;}\n    let want = sized(base, px);')
s=change(s,'        paint_cover(ui, img, &t.thumbs, tr, 1.0 + rl.image_zoom * h);','''        if let Some(local)=crate::mha_art::track_uri(ui.ctx(),&t.id){
            paint_remote(ui,&local,img,tr,Rect::from_min_max(pos2(0.0,0.0),pos2(1.0,1.0)),Color32::WHITE);
        }else{paint_cover(ui, img, &t.thumbs, tr, 1.0 + rl.image_zoom * h);}''')
widgets.write_text(s)

native=root/"src/ui/mha_native.rs";s=native.read_text()
s=change(s,'    poll_folder(app);','    poll_folder(app);\n    if let Some(msg)=crate::downloads::scan_result(){app.toast(msg);app.reload_downloads();}')
s=change(s,'                "route_changed"=>{crate::mha_diag::event("route_changed","Android output added");app.audio.send(crate::audio::AudioCmd::ReopenAndroidOutput);},','''                "route_changed"=>{
                    let id=egui::Id::new("mha-route-debounce");let now=Instant::now();
                    if ctx.data(|d|d.get_temp::<Instant>(id)).is_none_or(|at|now.duration_since(at)>Duration::from_secs(3)){
                        ctx.data_mut(|d|d.insert_temp(id,now));
                        if app.playing()||app.buffering{app.audio.send(crate::audio::AudioCmd::ReopenAndroidOutput);}
                        crate::mha_diag::event("route_changed","Android output added");
                    }
                },''')
s=change(s,'    let position=app.resume_at.unwrap_or_else(||app.audio.status.position());','''    let position=app.resume_at.unwrap_or_else(||app.audio.status.position());
    if app.playing()&&!app.buffering&&app.audio.status.started(app.generation){
        let id=egui::Id::new("mha-history-generation");
        if ctx.data(|d|d.get_temp::<u64>(id))!=Some(app.generation){
            if let Some(t)=track{crate::mha_library::record(t.clone());}
            ctx.data_mut(|d|d.insert_temp(id,app.generation));
        }
    }''')
s=change(s,'    }else{app.toast("Carpeta de descargas actualizada.".to_owned());}','    }else{app.toast("Carpeta actualizada. Puedes escanear canciones existentes desde Ajustes.".to_owned());}')
native.write_text(s)

# Allow the native scan completion bridge to refresh the library.
responses=root/"src/ui/responses.rs";s=responses.read_text()
s=change(s,'    fn reload_downloads(&mut self) {','    pub(super) fn reload_downloads(&mut self) {')
responses.write_text(s)

MHA_BACKUP_V3 = "\n#[cfg(target_os=\"android\")]\nfn mha_duration(path:&Path)->u64{\n    use lofty::prelude::*;\n    lofty::probe::Probe::open(path).ok().and_then(|p|p.read().ok()).map(|f|f.properties().duration().as_millis() as u64).unwrap_or(0)\n}\n#[cfg(target_os=\"android\")]\nstatic MHA_BACKUP_ROOT:Mutex<Option<PathBuf>>=Mutex::new(None);\n#[cfg(target_os=\"android\")]\nstatic MHA_BACKUP_LOCK:Mutex<()>=Mutex::new(());\n#[cfg(target_os=\"android\")]\nfn mha_backup_mark(root:&Path){*MHA_BACKUP_ROOT.lock().unwrap()=Some(root.to_owned());}\n#[cfg(target_os=\"android\")]\nfn mha_backup_path(root:&Path)->PathBuf{root.join(\".music-mha-library.json\")}\n#[cfg(target_os=\"android\")]\nfn mha_read_json(name:&str)->serde_json::Value{\n    std::fs::read(crate::data_dir().join(name)).ok().and_then(|x|serde_json::from_slice(&x).ok()).unwrap_or(serde_json::Value::Null)\n}\n#[cfg(target_os=\"android\")]\npub fn mha_backup_now(){\n    let root=folder();\n    if MHA_BACKUP_ROOT.lock().unwrap().as_ref()!=Some(&root){return}\n    let Ok(_lock)=MHA_BACKUP_LOCK.try_lock()else{return};\n    let _=std::fs::create_dir_all(&root);\n    let mut index=STATE.read().unwrap().index.clone();\n    // Paths inside the chosen folder are relative, so the backup survives migration.\n    for e in index.values_mut(){if let Ok(relative)=e.path.strip_prefix(&root){e.path=relative.to_owned();}}\n    let library=crate::mha_library::snapshot();\n    let value=serde_json::json!({\"schema\":1,\"index\":index,\"library\":library,\"history\":mha_read_json(\"mha-history.json\"),\"listening\":mha_read_json(\"mha-listening.json\")});\n    let Ok(bytes)=serde_json::to_vec(&value)else{return};\n    let path=mha_backup_path(&root);\n    if std::fs::read(&path).ok().as_deref()==Some(bytes.as_slice()){return}\n    let tmp=root.join(\".music-mha-library.tmp\");\n    if std::fs::write(&tmp,bytes).is_ok(){if std::fs::rename(tmp,path).is_err(){crate::mha_diag::event(\"library_backup_error\",\"rename failed\");}}\n    else{crate::mha_diag::event(\"library_backup_error\",\"write failed\");}\n}\n#[cfg(target_os=\"android\")]\nfn mha_restore_backup(root:&Path){\n    let Ok(_lock)=MHA_BACKUP_LOCK.lock()else{return};\n    let path=mha_backup_path(root);\n    let Ok(bytes)=std::fs::read(&path)else{return};\n    let Ok(v)=serde_json::from_slice::<serde_json::Value>(&bytes)else{crate::mha_diag::event(\"library_restore_error\",\"invalid backup\");return};\n    if v[\"schema\"].as_u64()!=Some(1){return}\n    if let Ok(entries)=serde_json::from_value::<HashMap<String,Entry>>(v[\"index\"].clone()){\n        let mut st=STATE.write().unwrap();\n        for (id,mut e) in entries{\n            if !e.path.is_absolute(){\n                if e.path.components().any(|c|matches!(c,std::path::Component::ParentDir|std::path::Component::RootDir)){continue}\n                e.path=root.join(&e.path);\n            }\n            if !mha_audio_valid(&e.path){continue}\n            if st.index.get(&id).is_some_and(|x|mha_audio_valid(&x.path)){continue}\n            st.gone.remove(&id);st.index.insert(id,e);\n        }\n        st.relink();\n    }\n    if let Ok(old)=serde_json::from_value::<crate::mha_library::Library>(v[\"library\"].clone()){\n        let _=crate::mha_library::change(|current|{\n            current.seq=current.seq.max(old.seq);\n            for p in old.lists{if !current.lists.iter().any(|x|x.id==p.id||p.source.as_ref().is_some_and(|s|x.source.as_ref()==Some(s))){current.lists.push(p);}}\n            for t in old.favorites{if !current.favorites.iter().any(|x|x.id==t.id){current.favorites.push(t);}}\n        });\n    }\n    if let Ok(old)=serde_json::from_value::<Vec<crate::mha_library::HistoryItem>>(v[\"history\"].clone()){crate::mha_library::merge_history(old);}\n    // Listening is merged on the UI thread with the live Stats instance.\n    if v[\"listening\"].is_object(){\n        let _=std::fs::write(crate::data_dir().join(\"mha-listening-recovered.json\"),v[\"listening\"].to_string());\n    }\n    crate::mha_diag::event(\"library_restore\",\"backup index and lists merged\");\n}\n#[cfg(target_os=\"android\")]\npub fn mha_prepare_backup(){\n    let root=folder();\n    if mha_backup_path(&root).is_file(){scan_existing();}\n    else{mha_backup_mark(&root);}\n}\n#[cfg(target_os=\"android\")]\npub fn mha_match_recovered(t:&Track)->bool{\n    if let Some(p)=path(&t.id){return mha_audio_valid(&p)}\n    // Only reconcile imported, unidentified files, never unrelated online IDs.\n    let Some(duration)=t.duration.filter(|v|*v>0)else{return false};\n    if t.artists.is_empty()||t.album.is_none(){return false}\n    let candidates:Vec<_>={\n        let st=STATE.read().unwrap();\n        st.index.iter().filter(|(id,e)|id.starts_with(\"mha-file:\")&&e.duration_ms>0&&e.duration_ms.abs_diff(u64::from(duration)*1000)<=2000&&e.track.as_ref().is_some_and(|x|x.title.trim().eq_ignore_ascii_case(t.title.trim())&&x.artist_line().trim().eq_ignore_ascii_case(t.artist_line().trim())&&x.album.as_ref().zip(t.album.as_ref()).is_some_and(|(a,b)|a.name.trim().eq_ignore_ascii_case(b.name.trim())))).map(|(id,e)|(id.clone(),e.clone())).collect()\n    };\n    if candidates.len()!=1{return false}\n    let (id,e)=&candidates[0];if !mha_audio_valid(&e.path){return false}\n    {\n        let mut st=STATE.write().unwrap();\n        if st.index.get(&t.id).is_some_and(|x|mha_audio_valid(&x.path)){return true}\n        let Some(mut e)=st.index.remove(id)else{return false};\n        if !e.videos.contains(id){e.videos.push(id.clone());}\n        e.track=Some(t.clone());st.gone.remove(id);st.gone.remove(&t.id);\n        st.index.insert(t.id.clone(),e);st.relink();LOOKS.fetch_add(1,std::sync::atomic::Ordering::Relaxed);\n    }\n    write_index();crate::mha_diag::event(\"recovered_alias\",&format!(\"id={} imported={id}\",t.id));true\n}\n"

# Unified individual/batch download path, lifecycle, compact catalogs and recovery.
backend=root/"src/backend.rs";s=backend.read_text()
s=change(s,'        let start = DOWNLOADS_AT_ONCE.min(self.workers + self.waiting.len()).saturating_sub(self.workers);','''        #[cfg(target_os="android")]
        let limit=mha_parallel();
        #[cfg(not(target_os="android"))]
        let limit=DOWNLOADS_AT_ONCE;
        let start=limit.min(self.workers+self.waiting.len()).saturating_sub(self.workers);''')
s=change(s,'                    if for_video.is_none() && !t.music_video {','                    if for_video.is_none() {')
s=change(s,'                        let _=self.queue_downloads(None,t.title.clone(),Some(vec![t.clone()]),true,me).await?;','''                        crate::mha_diag::event("download_request",&format!("mode=manual id={} title={}",t.id,t.title));
                        let _=self.queue_downloads(None,t.title.clone(),Some(vec![t.clone()]),true,me).await?;''')
s=change(s,'        let mha_original=tracks.clone();','''        let mha_original=tracks.clone();
        #[cfg(target_os="android")]
        crate::mha_diag::event("download_request",&format!("mode={} count={} title={}",if target.is_some(){"list"}else{"selection"},tracks.len(),title));''')
s=change(s,'        let (song, for_video) = match t.music_video {','''        #[cfg(target_os="android")]
        {
            crate::mha_diag::event("download_direct",&format!("id={} title={} method=individual",t.id,t.title));
            if crate::downloads::mha_match_recovered(t){return Ok(false)}
            let (_,saved)=self.download(t,None,false,folder).await?;
            if !crate::downloads::mha_valid_track(t){anyhow::bail!("invalid audio after save")}
            let (this,song)=(self.clone(),t.clone());
            tokio::spawn(async move{let _=tokio::time::timeout(std::time::Duration::from_secs(12),this.lyrics_for(&song)).await;});
            return Ok(saved)
        }
        #[cfg(not(target_os="android"))]
        {
        let (song, for_video) = match t.music_video {''')
s=change(s,'        log::info!("download {}: lyrics from {found} source(s) kept", song.id);\n        Ok(true)\n    }','        log::info!("download {}: lyrics from {found} source(s) kept", song.id);\n        Ok(true)\n        }\n    }')
s=change(s,'    crate::downloads::path(&t.id).is_some() || (t.music_video && crate::downloads::song_for(&t.id).is_some())','''    #[cfg(target_os="android")]
    {return crate::downloads::mha_valid_track(t)||crate::downloads::mha_match_recovered(t);}
    #[cfg(not(target_os="android"))]
    {crate::downloads::path(&t.id).is_some() || (t.music_video && crate::downloads::song_for(&t.id).is_some())}''')
# Do not allow a slow metadata request to consume the song's transfer timeout.
s=change(s,'Some(url) => async { self.http().get(url).send().await?.error_for_status()?.bytes().await }.await.ok().map(|b| b.to_vec()),','Some(url) => tokio::time::timeout(std::time::Duration::from_secs(8),async { self.http().get(url).send().await?.error_for_status()?.bytes().await }).await.ok().and_then(Result::ok).map(|b| b.to_vec()),')
# Optional play count remains as upstream; direct route and bounded worker enforce timeout.
backend.write_text(s)

downloads=root/"src/downloads.rs";s=downloads.read_text()
s=change(s,'    STATE.read().unwrap().index.get(video_id).map(|e| e.path.clone()).filter(|p| p.is_file())','''    let st=STATE.read().unwrap();
    st.index.get(video_id).or_else(||{
        if video_id.starts_with("mha-file:"){st.by_video.get(video_id).and_then(|ids|ids.first()).and_then(|id|st.index.get(id))}else{None}
    }).map(|e|e.path.clone()).filter(|p|p.is_file())''')
s=change(s,'(st.index.contains_key(&t.id) && !st.gone.contains(&t.id)) || (t.music_video && videos.contains(t.id.as_str()))','(st.index.contains_key(&t.id) && !st.gone.contains(&t.id)) || (t.music_video && videos.contains(t.id.as_str())) || (t.id.starts_with("mha-file:")&&st.by_video.get(&t.id).is_some_and(|ids|ids.iter().any(|id|!st.gone.contains(id))))')
s=change(s,'    st.index.get_key_value(&t.id).and_then(here).or_else(|| match t.music_video {','    st.index.get_key_value(&t.id).and_then(here).or_else(|| match t.music_video||t.id.starts_with("mha-file:") {')
s=change(s,'    let entry = STATE.read().unwrap().index.get(video_id).cloned()?;','''    let entry={
        let st=STATE.read().unwrap();
        st.index.get(video_id).or_else(||if video_id.starts_with("mha-file:"){st.by_video.get(video_id).and_then(|ids|ids.first()).and_then(|id|st.index.get(id))}else{None}).cloned()?
    };''')
s+='''
#[cfg(target_os="android")]
pub fn mha_valid_track(t:&Track)->bool{file_for(t).is_some_and(|p|mha_audio_valid(&p))}
'''
downloads.write_text(s+MHA_BACKUP_V3)

lib=root/"src/mha_library.rs";s=lib.read_text()
s+='''
pub fn merge_history(old:Vec<HistoryItem>){
    let mut h=history_state().lock().unwrap();
    let mut seen:std::collections::HashSet<_>=h.iter().map(|x|(x.at,x.track.id.clone())).collect();
    for x in old{if seen.insert((x.at,x.track.id.clone())){h.push(x);}}
    h.sort_by_key(|x|std::cmp::Reverse(x.at));h.truncate(10000);history_save(&h);
}
'''
lib.write_text(s)
mod=root/"src/ui/mod.rs";s=mod.read_text()
s=change(s,'        backend.mha_restore_downloads();','        {crate::downloads::mha_prepare_backup();backend.mha_restore_downloads();}')
mod.write_text(s)

pages=root/"src/ui/pages.rs";s=pages.read_text()
s=change(s,'            let path=crate::data_dir().join("mha-download-timeout.txt");','''            let parallel_path=crate::data_dir().join("mha-download-parallel.txt");
            let parallel_id=egui::Id::new("mha-download-parallel-setting");
            let mut parallel=ui.ctx().data(|d|d.get_temp::<usize>(parallel_id)).unwrap_or_else(||std::fs::read_to_string(&parallel_path).ok().and_then(|x|x.trim().parse().ok()).unwrap_or(1));
            if ui.add(egui::Slider::new(&mut parallel,1..=3).text("Descargas simultáneas")).changed(){let _=std::fs::write(&parallel_path,parallel.to_string());}
            ui.ctx().data_mut(|d|d.insert_temp(parallel_id,parallel));
            ui.label("1 recomendada para estabilidad. El cambio aplica a los siguientes trabajos.");
            let path=crate::data_dir().join("mha-download-timeout.txt");''')
s=change(s,'        mha_catalog(app,ui,tab==LibTab::Artists);if !app.logged_in{return;}','        mha_catalog(app,ui,tab==LibTab::Artists);return;')
pages.write_text(s)
native=root/"src/ui/mha_native.rs";s=native.read_text()
s=change(s,'    if let Some(msg)=crate::downloads::scan_result(){app.toast(msg);app.reload_downloads();}','''    if let Some(msg)=crate::downloads::scan_result(){
        app.mobile_stats.merge_recovered();app.liked.extend(crate::mha_library::favorite_ids());
        app.toast(msg);app.reload_downloads();
    }
    let bid=egui::Id::new("mha-backup-tick");let bn=Instant::now();
    if ctx.data(|d|d.get_temp::<Instant>(bid)).is_none_or(|at|bn.duration_since(at)>Duration::from_secs(15)){
        ctx.data_mut(|d|d.insert_temp(bid,bn));std::thread::spawn(crate::downloads::mha_backup_now);
    }''')
s=change(s,'    }else{app.toast("Carpeta actualizada. Puedes escanear canciones existentes desde Ajustes.".to_owned());}','    }else{crate::downloads::scan_existing();app.toast("Carpeta actualizada. Recuperando biblioteca existente.".to_owned());}')
native.write_text(s)


# Music Mha 0.4.1: unattended download rounds and local collection cleanup.
p=root/"Cargo.toml";s=p.read_text()
s=change(s,"version = \"0.4.0\"","version = \"0.4.1\"")
p.write_text(s)
p=root/"src/backend.rs";s=p.read_text()
s=change(s,"    pub cancelled: bool,\n    /// The album's","    pub cancelled: bool,\n    /// Number of permanently failed songs removed from the local download collection.\n    #[serde(default)]\n    pub mha_removed: usize,\n    /// The album's")
s=change(s,"        self.done >= self.total","        self.done >= self.total && (!cfg!(target_os=\"android\") || self.failed_ids.is_empty() || self.cancelled)")
s=change(s,"    mha_paused:bool,","    mha_paused:bool,\n    mha_retry_round:u32,\n    mha_retry_progress:usize,")
s=change(s,"        #[cfg(target_os=\"android\")]\n        mha_download_snapshot(self);\n        let runs = self.runs.clone();","        #[cfg(target_os=\"android\")]\n        {\n            self.mha_advance_round();\n            mha_download_snapshot(self);\n        }\n        let runs = self.runs.clone();")
s=change(s,"        let skipped = listed.saturating_sub(todo.len());","        #[cfg(target_os=\"android\")]\n        if todo.iter().any(|t|!self.wanted.contains_key(&t.id)){\n            // A newly requested song must get an initial pass of its own.\n            self.mha_retry_round=0;self.mha_retry_progress=0;\n        }\n        let skipped = listed.saturating_sub(todo.len());")
s=change(s,"        self.mha_inflight.remove(&t.id);\n        self.mha_attempts.remove(&t.id);\n        if result.is_err(){self.mha_failed.insert(t.id.clone(),t.clone());}else{self.mha_failed.remove(&t.id);}","        self.mha_inflight.remove(&t.id);\n        self.mha_attempts.remove(&t.id);\n        let requested=self.wanted.get(&t.id).is_some_and(|keys|keys.iter().any(|k|self.runs.iter().any(|r|&r.key==k&&!r.cancelled)));\n        if result.is_err()&&requested{self.mha_failed.insert(t.id.clone(),t.clone());}\n        else{\n            self.mha_failed.remove(&t.id);\n            #[cfg(target_os=\"android\")]\n            if result.is_ok(){\n                if requested&&self.mha_retry_round>0{self.mha_retry_progress+=1;}\n                // A new request can share an ID that failed in another list earlier\n                // in the same batch. Resolve every such membership, without saving twice.\n                for r in self.runs.iter_mut().filter(|r|!r.cancelled){\n                    for n in (0..r.failed_ids.len()).rev(){\n                        if r.failed_ids[n]==t.id{\n                            r.failed_ids.remove(n);r.failed.remove(n);r.skipped+=1;\n                        }\n                    }\n                }\n                crate::mha_library::mha_download_succeeded(&t.id);\n            }\n        }")
s=change(s,"            #[cfg(target_os=\"android\")]\n            if let Err(e)=&result{\n                let kind=mha_failure(e);\n                let (retry,attempt,alone)={\n                    let mut q=self.batch.lock().unwrap();\n                    let attempt=q.mha_attempts.get(&t.id).copied().unwrap_or(0)+1;\n                    let retry=attempt<3&&!matches!(kind,\"storage_limit\"|\"storage_permission\"|\"unavailable\"|\"format\")&&q.wanted.get(&t.id).is_some_and(|keys|keys.iter().any(|k|q.runs.iter().any(|r|&r.key==k&&!r.cancelled)));\n                    crate::mha_diag::event(\"download_failed\",&format!(\"id={} title={} cause={kind} attempt={attempt} retry={retry}\",t.id,t.title));\n                    if retry{\n                        q.mha_attempts.insert(t.id.clone(),attempt);\n                        q.mha_inflight.remove(&t.id);\n                        q.waiting.push_back(t.clone());\n                        mha_queue_persist(&q);mha_download_snapshot(&q);\n                    }\n                    (retry,attempt,q.waiting.len()<=1)\n                };\n                if retry{\n                    if alone{tokio::time::sleep(std::time::Duration::from_secs(5*u64::from(attempt))).await;}\n                    self.wake();continue;\n                }\n            }","            #[cfg(target_os=\"android\")]\n            let result=if result.is_err()&&is_downloaded(&t){Ok(false)}else{result};\n            #[cfg(target_os=\"android\")]\n            if let Err(e)=&result{\n                crate::mha_diag::event(\"download_failed\",&format!(\"id={} cause={}\",t.id,mha_failure(e)));\n            }")
s=change(s,"        for _ in 0..q.more_workers() {\n            let this = self.clone();\n            tokio::spawn(async move { this.download_worker().await });\n        }\n        let _ = self.tx.send(q.snapshot());","        let _ = self.tx.send(q.snapshot());\n        for _ in 0..q.more_workers() {\n            let this = self.clone();\n            tokio::spawn(async move { this.download_worker().await });\n        }")
s=change(s,"        *q=restored;\n        for _ in 0..q.more_workers(){let this=self.clone();self.rt.spawn(async move{this.download_worker().await;});}\n        if !q.runs.is_empty(){let _=self.tx.send(q.snapshot());}","        *q=restored;\n        // Older versions discarded finished run metadata and left a manual retry list.\n        // Restore those orphaned jobs exactly once, without dropping the active journal.\n        let legacy:Vec<_>=q.mha_failed.values().filter(|t|!q.wanted.contains_key(&t.id)&&!q.runs.iter().any(|r|r.failed_ids.contains(&t.id))).cloned().collect();\n        if !legacy.is_empty(){\n            let idle=q.wanted.is_empty()&&q.runs.is_empty();\n            q.add(None,\"Reintentos recuperados\".into(),legacy.len(),legacy,None);\n            if idle{q.mha_retry_round=1;q.mha_retry_progress=0;}\n        }\n        let _=self.tx.send(q.snapshot());\n        for _ in 0..q.more_workers(){let this=self.clone();self.rt.spawn(async move{this.download_worker().await;});}")
s=change(s,"        if cmd==\"downloads_retry\"{\n            let mut q=self.batch.lock().unwrap();\n            let tracks:Vec<_>=q.mha_failed.values().cloned().collect();\n            if !tracks.is_empty(){\n                q.add(None,\"Reintentos pendientes\".into(),tracks.len(),tracks,None);\n                for _ in 0..q.more_workers(){let this=self.clone();self.rt.spawn(async move{this.download_worker().await;});}\n            }\n            MHA_DOWNLOAD_PAUSED.store(false,std::sync::atomic::Ordering::Relaxed);\n            q.mha_paused=false;\n            let _=self.tx.send(q.snapshot());self.wake();return;\n        }\n        if cmd==\"downloads_cancel\"{\n            let keys:Vec<_>=self.batch.lock().unwrap().runs.iter().map(|r|r.key.clone()).collect();\n            for key in keys{self.cancel_downloads(&key);}\n            MHA_DOWNLOAD_PAUSED.store(false,std::sync::atomic::Ordering::Relaxed);\n        }else{\n            MHA_DOWNLOAD_PAUSED.store(cmd==\"downloads_pause\",std::sync::atomic::Ordering::Relaxed);\n        }\n        {let mut q=self.batch.lock().unwrap();q.mha_paused=MHA_DOWNLOAD_PAUSED.load(std::sync::atomic::Ordering::Relaxed);\n        if cmd==\"downloads_cancel\"{q.mha_failed.clear();}\n        mha_queue_persist(&q);if !q.runs.is_empty(){mha_download_snapshot(&q);}}\n        self.wake();","        let mut q=self.batch.lock().unwrap();\n        match cmd{\n            \"downloads_cancel\"=>{\n                let keys:Vec<_>=q.runs.iter().map(|r|r.key.clone()).collect();\n                for key in keys{q.cancel(&key);}\n                q.mha_failed.clear();q.mha_retry_round=0;q.mha_retry_progress=0;\n                MHA_DOWNLOAD_PAUSED.store(false,std::sync::atomic::Ordering::Relaxed);\n            }\n            \"downloads_pause\"=>MHA_DOWNLOAD_PAUSED.store(true,std::sync::atomic::Ordering::Relaxed),\n            \"downloads_resume\"=>MHA_DOWNLOAD_PAUSED.store(false,std::sync::atomic::Ordering::Relaxed),\n            _=>return,\n        }\n        q.mha_paused=MHA_DOWNLOAD_PAUSED.load(std::sync::atomic::Ordering::Relaxed);\n        let _=self.tx.send(q.snapshot());\n        for _ in 0..q.more_workers(){let this=self.clone();self.rt.spawn(async move{this.download_worker().await;});}\n        drop(q);self.wake();")
s=change(s,"    let pending=q.waiting.len();\n    let active=q.wanted.len().saturating_sub(pending);","    let failed_pending:std::collections::HashSet<_>=q.runs.iter().filter(|r|!r.cancelled).flat_map(|r|r.failed_ids.iter()).collect();\n    let pending=q.waiting.len()+failed_pending.len();\n    let active=q.wanted.len().saturating_sub(q.waiting.len());")
s=change(s,"\"pending\":pending,\"paused\":MHA_DOWNLOAD_PAUSED.load","\"pending\":pending,\"round\":q.mha_retry_round,\"paused\":MHA_DOWNLOAD_PAUSED.load")
s+="\n#[cfg(target_os=\"android\")]\nimpl DownloadQueue {\n    /// Invoked with the queue mutex held, before emitting any UI/service state.\n    /// A round only ends once all workers have reported all requested tracks.\n    fn mha_advance_round(&mut self){\n        if !self.waiting.is_empty()||!self.wanted.is_empty()||self.mha_paused{return}\n        use std::collections::{HashMap,HashSet};\n        let ids:HashSet<String>=self.runs.iter().filter(|r|!r.cancelled).flat_map(|r|r.failed_ids.iter().cloned()).collect();\n        // A timed-out or interrupted task can have saved the file just before its error.\n        // Never purge an actual playable file or its collection membership.\n        let recovered:HashSet<String>=ids.iter().filter(|id|self.mha_failed.get(*id).is_some_and(|t|is_downloaded(t))).cloned().collect();\n        if !recovered.is_empty(){\n            for r in self.runs.iter_mut().filter(|r|!r.cancelled){\n                for n in (0..r.failed_ids.len()).rev(){\n                    if recovered.contains(&r.failed_ids[n]){\n                        r.failed_ids.remove(n);r.failed.remove(n);r.skipped+=1;\n                    }\n                }\n            }\n            for id in &recovered{\n                self.mha_failed.remove(id);\n                crate::mha_library::mha_download_succeeded(id);\n            }\n            if self.mha_retry_round>0{self.mha_retry_progress+=recovered.len();}\n        }\n        let ids:HashSet<String>=ids.difference(&recovered).cloned().collect();\n        if ids.is_empty(){\n            self.mha_failed.clear();self.mha_retry_round=0;self.mha_retry_progress=0;\n            return\n        }\n        // Initial pass always earns a retry; subsequent passes require at least one\n        // resolved unique song. Every pending ID is attempted once in the next pass.\n        if self.mha_retry_round==0||self.mha_retry_progress>0{\n            let mut jobs:HashMap<String,Vec<String>>=HashMap::new();\n            for r in self.runs.iter_mut().filter(|r|!r.cancelled){\n                for n in (0..r.failed_ids.len()).rev(){\n                    let id=&r.failed_ids[n];\n                    if self.mha_failed.contains_key(id){\n                        jobs.entry(id.clone()).or_default().push(r.key.clone());\n                        r.failed_ids.remove(n);r.failed.remove(n);\n                        r.done=r.done.saturating_sub(1);\n                    }\n                }\n            }\n            if !jobs.is_empty(){\n                self.mha_retry_round=self.mha_retry_round.saturating_add(1);\n                self.mha_retry_progress=0;\n                let mut ordered:Vec<_>=jobs.into_iter().collect();\n                ordered.sort_by(|a,b|a.0.cmp(&b.0));\n                for (id,keys) in ordered{\n                    if let Some(t)=self.mha_failed.remove(&id){\n                        self.wanted.insert(id,keys);\n                        self.waiting.push_back(t);\n                    }\n                }\n                crate::mha_diag::event(\"download_round\",&format!(\"round={} pending={}\",self.mha_retry_round,self.waiting.len()));\n                return\n            }\n        }\n        // No progress after a full retry. Remove only unavailable local references,\n        // never audio files, listening history or the user's remote account playlists.\n        let terminal:HashSet<String>=ids.into_iter().filter(|id|self.mha_failed.contains_key(id)).collect();\n        let cleaned=crate::mha_library::mha_prune_failed(&terminal);\n        if let Err(e)=&cleaned{log::warn!(\"Music Mha local download cleanup: {e:#}\");}\n        for r in self.runs.iter_mut().filter(|r|!r.cancelled){\n            if cleaned.is_ok(){\n                for n in (0..r.failed_ids.len()).rev(){\n                    if terminal.contains(&r.failed_ids[n]){\n                        r.failed_ids.remove(n);r.failed.remove(n);r.mha_removed+=1;\n                        r.done=r.done.saturating_sub(1);r.total=r.total.saturating_sub(1);\n                    }\n                }\n            }\n            // Any cleanup error is retained in the final summary, not requeued endlessly.\n            r.failed_ids.clear();\n        }\n        crate::mha_diag::event(\"download_round_end\",&format!(\"round={} discarded={} cleanup_ok={}\",self.mha_retry_round,terminal.len(),cleaned.is_ok()));\n        self.mha_failed.clear();self.mha_retry_round=0;self.mha_retry_progress=0;\n    }\n}\n"
p.write_text(s)
p=root/"src/mha_library.rs";s=p.read_text()
s=change(s,"pub seq:u64}","pub seq:u64,#[serde(default)] pub mha_discarded:std::collections::HashSet<String>}")
s+="\n#[cfg(target_os=\"android\")]\npub fn mha_prune_failed(ids:&std::collections::HashSet<String>)->anyhow::Result<()>{\n    if ids.is_empty(){return Ok(())}\n    change(|s|{\n        s.mha_discarded.extend(ids.iter().cloned());\n        let mut empty=std::collections::HashSet::new();\n        for p in &mut s.lists{\n            let before=p.tracks.len();\n            p.tracks.retain(|t|!ids.contains(&t.id));\n            if before>0&&p.tracks.is_empty()&&p.source.is_some(){empty.insert(p.id.clone());}\n        }\n        // Do not erase unrelated or deliberately empty user-created playlists.\n        s.lists.retain(|p|!empty.contains(&p.id));\n    })\n}\n#[cfg(target_os=\"android\")]\npub fn mha_download_succeeded(id:&str){\n    if state().lock().unwrap().mha_discarded.contains(id){\n        if let Err(e)=change(|s|{s.mha_discarded.remove(id);}){log::warn!(\"Music Mha clear discarded marker: {e:#}\");}\n    }\n}\n#[cfg(target_os=\"android\")]\npub fn mha_top_visible(t:&Track)->bool{\n    !state().lock().unwrap().mha_discarded.contains(&t.id)||crate::downloads::mha_valid_track(t)\n}\n"
s=change(s,"    for t in crate::downloads::mha_indexed(){","    for t in crate::downloads::mha_indexed().into_iter().filter(crate::downloads::mha_valid_track){")
p.write_text(s)
p=root/"src/downloads.rs";s=p.read_text()
s=change(s,"            current.seq=current.seq.max(old.seq);\n            for p in old.lists{if !current.lists.iter().any(|x|x.id==p.id||p.source.as_ref().is_some_and(|s|x.source.as_ref()==Some(s))){current.lists.push(p);}}","            current.seq=current.seq.max(old.seq);\n            current.mha_discarded.extend(old.mha_discarded.into_iter().filter(|id|!crate::downloads::path(id).is_some()));\n            for mut p in old.lists{\n                p.tracks.retain(|t|!current.mha_discarded.contains(&t.id)||mha_valid_track(t));\n                if p.source.is_some()&&p.tracks.is_empty(){continue}\n                if !current.lists.iter().any(|x|x.id==p.id||p.source.as_ref().is_some_and(|s|x.source.as_ref()==Some(s))){current.lists.push(p);}\n            }")
p.write_text(s)
p=root/"src/ui/mha_local.rs";s=p.read_text()
s=change(s,"        let mut tracks=app.mobile_stats.top.clone();","        let mut tracks:Vec<_>=app.mobile_stats.top.iter().filter(|t|local::mha_top_visible(t)).cloned().collect();")
p.write_text(s)
p=root/"src/ui/pages.rs";s=p.read_text()
s=change(s,"            if ui.button(\"Reintentar todas las descargas fallidas\").clicked(){app.backend.mha_download_control(\"downloads_retry\");}\n","")
p.write_text(s)
p=root/"src/ui/responses.rs";s=p.read_text()
s=change(s,"    let songs = crate::tr!(\"status-songs\", count = r.saved);","    #[cfg(target_os=\"android\")]\n    if r.mha_removed>0&&!r.cancelled{\n        return format!(\"Descarga finalizada{}: {} descargadas, {} existentes, {} descartadas automáticamente\",name,r.saved,r.skipped,r.mha_removed);\n    }\n    let songs = crate::tr!(\"status-songs\", count = r.saved);")
p.write_text(s)
p=root/"mha-native/MhaDownloadService.java";s=p.read_text()
s=change(s,"            .setContentTitle((done?(failed>0?\"Con errores · Reintentar\":\"Completadas\"):paused?\"Pausadas\":\"Music Mha · Descargas\")+\" · \"+Math.max(0,finished-failed)+\"/\"+total)","            .setContentTitle((paused?\"Pausadas\":s.optInt(\"round\")>0?\"Music Mha · Reintento \"+s.optInt(\"round\"):\"Music Mha · Descargas\")+\" · \"+Math.max(0,finished-failed)+\"/\"+total)")
s=change(s,"        if(done&&failed>0)b.addAction(android.R.drawable.ic_popup_sync,\"Reintentar\",control(\"downloads_retry\",3));\n","")
s=change(s,"                if(s.optInt(\"total\")>0)getSystemService(NotificationManager.class).notify(ID,notification(s,true));","                getSystemService(NotificationManager.class).cancel(ID);")
s=change(s,"    @Override public void onDestroy(){running=false;handler.removeCallbacksAndMessages(null);if(wake!=null&&wake.isHeld())wake.release();super.onDestroy();}","    @Override public void onDestroy(){running=false;handler.removeCallbacksAndMessages(null);stopForeground(STOP_FOREGROUND_REMOVE);getSystemService(NotificationManager.class).cancel(ID);if(wake!=null&&wake.isHeld())wake.release();super.onDestroy();}")
s=change(s,"+\":\"+s.optBoolean(\"paused\");","+\":\"+s.optBoolean(\"paused\")+\":\"+s.optInt(\"round\");")
p.write_text(s)

p=root/"mha-native/MhaActivity.java";s=p.read_text()
s=change(s,"                if(!MhaDownloadService.running)startForegroundService(new Intent(this,MhaDownloadService.class));\n            }","                if(!MhaDownloadService.running)startForegroundService(new Intent(this,MhaDownloadService.class));\n            }else if(!MhaDownloadService.running){\n                getSystemService(NotificationManager.class).cancel(7152);\n            }")
p.write_text(s)


# Music Mha 0.4.2: mobile network settings and explicit proxy test.
p=root/"Cargo.toml";s=p.read_text()
s=change(s,"version = \"0.4.1\"","version = \"0.4.2\"")
p.write_text(s)
p=root/"src/ui/pages.rs";s=p.read_text()
s=change(s,"fn network(app: &mut App, ui: &mut Ui) {\n    use crate::proxy::{self, Setting};","fn network(app: &mut App, ui: &mut Ui) {\n    #[cfg(target_os=\"android\")]\n    {mha_mobile_network(app,ui);}\n    #[cfg(not(target_os=\"android\"))]\n    {desktop_network(app,ui);}\n}\n#[cfg(not(target_os=\"android\"))]\nfn desktop_network(app: &mut App, ui: &mut Ui) {\n    use crate::proxy::{self, Setting};")
s+="\n#[cfg(target_os=\"android\")]\nfn mha_mobile_network(app:&mut App,ui:&mut Ui){\n    use crate::proxy::{self,Setting};\n    use std::time::{Duration,Instant};\n    if !filter_show(ui,\"Proxy Red conexión dirección HTTP HTTPS SOCKS5 SOCKS5H probar guardar respaldo stream network\"){return}\n    let ctx=ui.ctx().clone();\n    let popup=egui::Id::new(\"mha-proxy-test-popup\");\n    let began=egui::Id::new(\"mha-proxy-test-began\");\n    let paste=egui::Id::new(\"mha-proxy-paste-began\");\n    let base=crate::data_dir();\n    let pending=matches!(*app.proxy_test.lock().unwrap(),Some(None));\n    let width=ui.available_width().max(1.0);\n    let wrap=|ui:&mut Ui,t:&str|{ui.add(egui::Label::new(t).wrap());};\n    let note=|ui:&mut Ui,t:&str|{ui.add(egui::Label::new(RichText::new(t).color(theme::text_dim()).font(theme::regular(13.0))).wrap());};\n    let button=|ui:&mut Ui,t:&str|ui.add_sized([ui.available_width().max(1.0),44.0],egui::Button::new(t));\n    let label=tr!(\"settings-backup-stream\");\n    ui.heading(label);\n    wrap(ui,tr!(\"settings-backup-stream-desc\"));\n    let response=toggle(ui,&mut app.backup_stream,label);\n    if response.changed(){app.backend.set_backup_stream(app.backup_stream);}\n    if std::mem::take(&mut app.reveal_backup_setting){response.scroll_to_me(Some(egui::Align::Center));}\n    divider(ui);\n    ui.heading(\"Proxy\");\n    note(ui,\"Configura un servidor intermediario para las conexiones de Music Mha.\");\n    let mut pick=None;\n    ui.add_enabled_ui(!pending,|ui|{\n        if ui.radio(matches!(&app.proxy_mode,Setting::System),\"Sistema\").clicked(){pick=Some(Setting::System);}\n        if ui.radio(matches!(&app.proxy_mode,Setting::Off),\"Desactivado (conexión directa)\").clicked(){pick=Some(Setting::Off);}\n        if ui.radio(matches!(&app.proxy_mode,Setting::Custom(_)),\"Personalizado\").clicked(){pick=Some(Setting::Custom(app.proxy_url.trim().to_owned()));}\n    });\n    if let Some(mode)=pick{\n        app.proxy_mode=mode.clone();app.proxy_error=None;\n        *app.proxy_test.lock().unwrap()=None;\n        if !matches!(mode,Setting::Custom(_)){\n            match proxy::save(app.backend.data_dir(),&mode){\n                Ok(())=>app.proxy_saved=mode,\n                Err(e)=>app.proxy_error=Some(format!(\"{e:#}\")),\n            }\n        }\n    }\n    if matches!(&app.proxy_mode,Setting::System){\n        note(ui,if proxy::system().is_some(){\"Se utilizará el proxy del entorno.\"}else{\"No se detectó un proxy del entorno. Conexión directa.\"});\n    }\n    if matches!(&app.proxy_mode,Setting::Custom(_)){\n        ui.add_space(8.0);\n        ui.label(RichText::new(\"Dirección del proxy\").strong());\n        // Android clipboard is accessed explicitly on the Activity's UI thread.\n        // The native response is private, consumed once, and never logged.\n        let reply=base.join(\"mha-proxy-paste-result.json\");\n        if let Some(at)=ctx.data(|d|d.get_temp::<Instant>(paste)){\n            if let Ok(bytes)=std::fs::read(&reply){\n                let _=std::fs::remove_file(&reply);\n                ctx.data_mut(|d|d.remove::<Instant>(paste));\n                if let Ok(v)=serde_json::from_slice::<serde_json::Value>(&bytes){\n                    if let Some(t)=v[\"text\"].as_str().filter(|x|!x.trim().is_empty()){\n                        app.proxy_url=t.trim().to_owned();app.proxy_error=None;\n                        *app.proxy_test.lock().unwrap()=None;\n                    }else{app.proxy_error=Some(v[\"error\"].as_str().unwrap_or(\"No hay texto en el portapapeles.\").to_owned());}\n                }else{app.proxy_error=Some(\"No se pudo leer el portapapeles.\".into());}\n            }else if at.elapsed()>Duration::from_secs(5){\n                ctx.data_mut(|d|d.remove::<Instant>(paste));\n                let _=std::fs::remove_file(base.join(\"mha-proxy-paste-request\"));\n                app.proxy_error=Some(\"No se pudo acceder al portapapeles. Vuelve a copiar la dirección y pulsa Pegar.\".into());\n            }else{ctx.request_repaint_after(Duration::from_millis(100));}\n        }\n        ui.add_enabled_ui(!pending,|ui|{\n            let edit=ui.add(egui::TextEdit::multiline(&mut app.proxy_url).desired_width(width).desired_rows(2).hint_text(\"socks5h://servidor:1080\"));\n            if edit.changed(){app.proxy_error=None;*app.proxy_test.lock().unwrap()=None;}\n            if button(ui,\"Pegar dirección\").clicked(){\n                edit.surrender_focus();\n                let _=std::fs::remove_file(&reply);\n                match std::fs::write(base.join(\"mha-proxy-paste-request\"),b\"1\"){\n                    Ok(())=>{ctx.data_mut(|d|d.insert_temp(paste,Instant::now()));ctx.request_repaint();}\n                    Err(_)=>app.proxy_error=Some(\"No se pudo solicitar el portapapeles.\".into()),\n                }\n            }\n            if button(ui,\"Limpiar dirección\").clicked(){\n                app.proxy_url.clear();app.proxy_error=None;*app.proxy_test.lock().unwrap()=None;\n                ctx.data_mut(|d|d.remove::<Instant>(paste));\n                let _=std::fs::remove_file(base.join(\"mha-proxy-paste-request\"));\n                let _=std::fs::remove_file(&reply);\n            }\n        });\n        note(ui,\"Ejemplos: http://servidor:8080 o socks5h://servidor:1080.\");\n        note(ui,\"Si requiere autenticación, usa usuario:contraseña@servidor:puerto. La dirección se guarda en el almacenamiento privado de la aplicación. No compartas tus credenciales.\");\n        let custom=Setting::Custom(app.proxy_url.trim().to_owned());\n        let saved=app.proxy_saved==custom;\n        ui.add_enabled_ui(!pending&&!saved,|ui|{\n            if button(ui,if saved{\"Dirección guardada\"}else{\"Guardar configuración\"}).clicked(){\n                match proxy::save(app.backend.data_dir(),&custom){\n                    Ok(())=>{app.proxy_saved=custom;app.proxy_error=None;}\n                    Err(e)=>app.proxy_error=Some(format!(\"{e:#}\")),\n                }\n            }\n        });\n    }\n    if app.proxy_saved!=*proxy::active(){note(ui,\"Configuración guardada. Cierra completamente Music Mha y vuelve a abrirla para aplicar los cambios.\");}\n    if let Some(e)=&app.proxy_error{\n        ui.add(egui::Label::new(RichText::new(e).color(theme::RED)).wrap());\n    }\n    divider(ui);\n    ui.heading(\"Probar conexión\");\n    note(ui,\"Verifica la dirección seleccionada sin guardarla, usando una solicitud sin iniciar sesión a YouTube Music.\");\n    let result=app.proxy_test.lock().unwrap().clone();\n    if let Some(Some((ok,msg)))=&result{\n        ui.add(egui::Label::new(RichText::new(msg).color(if *ok{Color32::from_rgb(65,190,110)}else{theme::RED})).wrap());\n        if button(ui,\"Ver resultado\").clicked(){ctx.data_mut(|d|d.insert_temp(popup,true));}\n    }\n    if ui.add_enabled(!pending,egui::Button::new(if pending{\"Probando conexión…\"}else{\"Probar conexión\"}).min_size(vec2(width,48.0))).clicked(){\n        let mode=match &app.proxy_mode{\n            Setting::Custom(_)=>Setting::Custom(app.proxy_url.trim().to_owned()),\n            other=>other.clone(),\n        };\n        let (slot,b)=(app.proxy_test.clone(),app.backend.clone());\n        *slot.lock().unwrap()=Some(None);\n        ctx.data_mut(|d|{d.insert_temp(popup,true);d.insert_temp(began,Instant::now());});\n        let repaint=ctx.clone();\n        app.backend.spawn(async move{\n            let out=match tokio::time::timeout(Duration::from_secs(25),proxy::mha_test(&mode)).await{\n                Ok(Ok(t))=>(true,format!(\"Conexión correcta con YouTube Music. Tiempo de respuesta: {} ms.\",t.as_millis())),\n                Ok(Err(e))=>(false,format!(\"No se pudo conectar: {e:#}\")),\n                Err(_)=>(false,\"Tiempo de espera agotado (25 s). Comprueba el servidor, puerto y conexión a Internet.\".into()),\n            };\n            *slot.lock().unwrap()=Some(Some(out));b.wake();repaint.request_repaint();\n        });\n        ctx.request_repaint();\n    }\n    if ctx.data(|d|d.get_temp::<bool>(popup)).unwrap_or(false){\n        let status=app.proxy_test.lock().unwrap().clone();\n        let mut close=false;\n        let w=(ctx.content_rect().width()-48.0).clamp(180.0,380.0);\n        egui::Modal::new(egui::Id::new(\"mha-proxy-test-dialog\")).show(&ctx,|ui|{\n            ui.set_width(w);ui.set_max_width(w);\n            ui.heading(\"Prueba de conexión\");\n            ui.add_space(8.0);\n            match status{\n                Some(None)=>{\n                    ui.horizontal(|ui|{ui.spinner();ui.label(\"Conectando…\");});\n                    let elapsed=ctx.data(|d|d.get_temp::<Instant>(began)).map(|t|t.elapsed().as_secs()).unwrap_or(0);\n                    wrap(ui,\"Comprobando el servidor y el acceso a YouTube Music.\");\n                    ui.add(egui::ProgressBar::new((elapsed as f32/25.0).min(1.0)).text(format!(\"{elapsed} / 25 s\")));\n                    ctx.request_repaint_after(Duration::from_millis(200));\n                }\n                Some(Some((ok,msg)))=>{\n                    ui.add(egui::Label::new(RichText::new(if ok{\"Conexión exitosa\"}else{\"Conexión fallida\"}).strong().color(if ok{Color32::from_rgb(65,190,110)}else{theme::RED})).wrap());\n                    egui::ScrollArea::vertical().max_height(180.0).show(ui,|ui|{wrap(ui,&msg);});\n                    if ok{note(ui,\"La prueba no descarga audio. Guarda la configuración y reinicia para usarla.\");}\n                    else{note(ui,\"Puedes corregir la dirección o intentar otro proxy.\");}\n                    ui.add_space(8.0);\n                    if button(ui,\"Cerrar\").clicked(){close=true;}\n                }\n                None=>{wrap(ui,\"Todavía no hay un resultado.\");if button(ui,\"Cerrar\").clicked(){close=true;}}\n            }\n        });\n        if close{ctx.data_mut(|d|d.insert_temp(popup,false));}\n    }\n}\n"
p.write_text(s)
p=root/"src/proxy.rs";s=p.read_text()
s+="\n#[cfg(target_os=\"android\")]\npub async fn mha_test(s:&Setting)->anyhow::Result<Duration>{\n    // Unlike the general client builder, an invalid custom proxy must never\n    // silently fall back to direct Internet for a connection test.\n    let builder=reqwest::Client::builder().connect_timeout(Duration::from_secs(8)).timeout(Duration::from_secs(12));\n    let http=match s{\n        Setting::Custom(u)=>{\n            anyhow::ensure!(!u.trim().is_empty(),\"Escribe una dirección de proxy.\");\n            anyhow::ensure!(!u.trim().chars().any(char::is_whitespace),\"La dirección contiene espacios o saltos de línea.\");\n            let p=parse(u)?;\n            let proxy=reqwest::Proxy::all(p.as_str()).map_err(|_|anyhow::anyhow!(\"Dirección de proxy no compatible.\"))?;\n            builder.no_proxy().proxy(proxy).build()?\n        }\n        _=>apply_with(builder,s).build()?,\n    };\n    let t0=Instant::now();\n    let res=http.get(\"https://music.youtube.com/generate_204\").send().await.map_err(|e|anyhow::anyhow!(\"{}\",plain(e.without_url(),s.resolve().as_ref())))?;\n    anyhow::ensure!(res.status().as_u16()==204,\"El servidor respondió HTTP {} en lugar de la respuesta esperada de YouTube Music.\",res.status().as_u16());\n    let latency=t0.elapsed();\n    anyhow::ensure!(crate::ytmapi::offered_through(&http).await,\"El proxy responde, pero no se pudo confirmar el acceso a YouTube Music. Prueba otro servidor.\");\n    Ok(latency)\n}\n"
p.write_text(s)
p=root/"mha-native/MhaActivity.java";s=p.read_text()
s=change(s,"        super.onCreate(state);MhaMediaService.diag(this,\"activity_create_fresh\");","        file(\"mha-proxy-paste-request\").delete();\n        file(\"mha-proxy-paste-result.json\").delete();\n        super.onCreate(state);MhaMediaService.diag(this,\"activity_create_fresh\");")
s=change(s,"    private final Runnable poll=new Runnable(){public void run(){","    private void proxyPaste(){\n        if(!hasWindowFocus()||!file(\"mha-proxy-paste-request\").delete())return;\n        String text=\"\",error=\"\";\n        try{\n            android.content.ClipboardManager cm=getSystemService(android.content.ClipboardManager.class);\n            ClipData data=cm==null?null:cm.getPrimaryClip();\n            if(data!=null&&data.getItemCount()>0){\n                CharSequence v=data.getItemAt(0).getText();\n                if(v!=null)text=v.toString().trim();\n            }\n            if(text.isEmpty())error=\"No hay una dirección de texto en el portapapeles.\";\n            if(text.length()>2048){text=\"\";error=\"El texto copiado es demasiado largo.\";}\n        }catch(Exception e){error=\"Android no permitió acceder al portapapeles.\";}\n        try{MhaMediaService.atomic(file(\"mha-proxy-paste-result.json\"),new JSONObject().put(\"text\",text).put(\"error\",error).toString());}\n        catch(Exception ignored){}\n    }\n    private final Runnable poll=new Runnable(){public void run(){")
s=change(s,"        ensureDownloads();\n        if(file(\"mha-pick-folder\").delete())pick();","        ensureDownloads();\n        proxyPaste();\n        if(file(\"mha-pick-folder\").delete())pick();")
p.write_text(s)


# Music Mha 0.4.3: proxy parity and private diagnostics.
p=root/"Cargo.toml";s=p.read_text()
s=change(s,"version = \"0.4.2\"","version = \"0.4.3\"")
s=change(s,"features = [\"default-tls\", \"gzip\", \"json\", \"socks\"]","features = [\"default-tls\", \"rustls-tls-webpki-roots\", \"gzip\", \"json\", \"socks\"]")
p.write_text(s)
p=root/"src/proxy.rs";s=p.read_text()
s=change(s,"static ACTIVE: OnceLock<Setting> = OnceLock::new();","static ACTIVE: std::sync::RwLock<Option<Setting>> = std::sync::RwLock::new(None);")
s=change(s,"    let _ = ACTIVE.set(s);","    *ACTIVE.write().unwrap()=Some(s);\n    #[cfg(target_os=\"android\")]\n    mha_note(\"proxy_startup\", &active(), \"TLS=rustls/webpki\");")
s=change(s,"pub fn active() -> &'static Setting {\n    ACTIVE.get_or_init(Setting::default)\n}","pub fn active() -> Setting {\n    ACTIVE.read().unwrap().clone().unwrap_or_default()\n}")
s=change(s,"    apply_with(b, active())","    apply_with(b, &active())")
s=change(s,"            parse(u)?;\n            crate::vault::set(VAULT, data_dir, u.trim().as_bytes())?;","            let p=parse(u)?;\n            #[cfg(target_os=\"android\")]\n            {let _=mha_client(&Setting::Custom(p.to_string()))?;}\n            crate::vault::set(VAULT, data_dir, u.trim().as_bytes())?;")
s=change(s,"    std::fs::write(data_dir.join(\"proxy\"), mode)?;\n    Ok(())","    std::fs::write(data_dir.join(\"proxy\"), mode)?;\n    #[cfg(target_os=\"android\")]\n    {\n        *ACTIVE.write().unwrap()=Some(s.clone());\n        CIRCUIT.store(0,std::sync::atomic::Ordering::Relaxed);\n        *HTTP.write().unwrap()=None;\n        mha_note(\"proxy_apply\",s,\"new connections use saved setting; existing streams may finish\");\n    }\n    Ok(())")
s=change(s,"pub fn can_switch_exit() -> bool {\n    active().resolve().is_some_and(|p| p.scheme().starts_with(\"socks\") && p.username().is_empty())\n}","pub fn can_switch_exit() -> bool {\n    active().resolve().is_some_and(|p| p.scheme().starts_with(\"socks\") && p.username().is_empty() && (!cfg!(target_os=\"android\") || (matches!(p.host_str(),Some(\"127.0.0.1\"|\"localhost\"|\"::1\")) && matches!(p.port(),Some(9050|9150)))))\n}")
s=change(s,"    let Some(p) = active().resolve().or_else(env_proxy) else {","    let Some(p) = active().resolve().or_else(||if matches!(active(),Setting::Off){None}else{env_proxy()}) else {")
s=change(s,"    b.connect_timeout(Duration::from_secs(if active().resolve().is_some() { 15 } else { 5 }))","    #[cfg(target_os=\"android\")]\n    let b=b.use_rustls_tls();\n    b.connect_timeout(Duration::from_secs(if active().resolve().is_some() { 15 } else { 5 }))")
s=change(s,"        .build()\n        .unwrap_or_default()\n}","        .build()\n        .unwrap_or_else(|e|{\n            #[cfg(target_os=\"android\")]\n            {\n                mha_note(\"proxy_client_error\",&active(),&mha_safe(&e.without_url().to_string(),&active()));\n                return reqwest::Client::builder().use_rustls_tls().no_proxy().proxy(reqwest::Proxy::all(\"http://127.0.0.1:1\").unwrap()).build().expect(\"fallback client\");\n            }\n            #[cfg(not(target_os=\"android\"))]\n            {let _=e;reqwest::Client::new()}\n        })\n}")
s=change(s,"                log::warn!(\"proxy {}: {e}\", redact(&p));\n                b","                log::warn!(\"proxy configuration rejected\");\n                #[cfg(target_os=\"android\")]\n                {mha_note(\"proxy_invalid\",s,&mha_safe(&e.without_url().to_string(),s));return b.no_proxy().proxy(reqwest::Proxy::all(\"http://127.0.0.1:1\").unwrap());}\n                #[cfg(not(target_os=\"android\"))]\n                {b}")
s=s[:s.index("\n#[cfg(target_os=\"android\")]\npub async fn mha_test(")]
s+="\n#[cfg(target_os=\"android\")]\nfn mha_safe(raw:&str,s:&Setting)->String{\n    let mut v=raw.to_owned();\n    if let Some(p)=s.resolve(){\n        for secret in [p.password().unwrap_or(\"\"),p.username()]{\n            if !secret.is_empty(){v=v.replace(secret,\"[redacted]\");let decoded=percent(secret);if !decoded.is_empty(){v=v.replace(&decoded,\"[redacted]\");}}\n        }\n    }\n    v.split_whitespace().map(|w|if w.contains(\"://\")||w.contains('@')||w.contains(\"Cookie\")||w.contains(\"Bearer\")||w.contains(\"token=\"){\"[redacted]\"}else{w}).collect::<Vec<_>>().join(\" \").chars().take(420).collect()\n}\n#[cfg(target_os=\"android\")]\nfn mha_note(stage:&str,s:&Setting,detail:&str){\n    let mode=match s{Setting::System=>\"system\",Setting::Off=>\"off\",Setting::Custom(_)=>\"custom\"};\n    let endpoint=s.resolve().map(|p|format!(\"{} {}:{}\",p.scheme(),p.host_str().unwrap_or(\"?\"),p.port_or_known_default().unwrap_or(0))).unwrap_or_else(||\"direct\".into());\n    crate::mha_diag::event(stage,&format!(\"mode={mode} endpoint={endpoint} {detail}\"));\n}\n#[cfg(target_os=\"android\")]\nfn mha_chain(e:&(dyn std::error::Error+'static),s:&Setting)->String{\n    let mut parts=Vec::new();let mut next=Some(e);\n    while let Some(err)=next{\n        if let Some(r)=err.downcast_ref::<reqwest::Error>(){\n            parts.push(format!(\"reqwest connect={} timeout={} request={} status={:?} body={} decode={}\",r.is_connect(),r.is_timeout(),r.is_request(),r.status(),r.is_body(),r.is_decode()));\n        }else{parts.push(mha_safe(&err.to_string(),s));}\n        next=err.source();if parts.len()>=10{break}\n    }\n    parts.join(\" | \")\n}\n#[cfg(target_os=\"android\")]\npub fn mha_operation_error(operation:&str,e:&anyhow::Error){\n    let s=active();\n    if !matches!(s,Setting::Custom(_))&&!in_use(){return}\n    for cause in e.chain(){\n        if let Some(r)=cause.downcast_ref::<reqwest::Error>(){\n            let detail=mha_chain(r,&s);\n            for (i,chunk) in detail.as_bytes().chunks(120).enumerate(){mha_note(\"proxy_request_error\",&s,&format!(\"op={operation} part={i} {}\",String::from_utf8_lossy(chunk)));}\n            return\n        }\n        if let Some(io)=cause.downcast_ref::<std::io::Error>(){\n            mha_note(\"proxy_request_error\",&s,&format!(\"op={operation} io={:?} os={:?}\",io.kind(),io.raw_os_error()));return\n        }\n    }\n    mha_note(\"proxy_request_error\",&s,&format!(\"op={operation} non_transport_error\"));\n}\n#[cfg(target_os=\"android\")]\nfn mha_client(s:&Setting)->anyhow::Result<reqwest::Client>{\n    let b=reqwest::Client::builder().use_rustls_tls().connect_timeout(Duration::from_secs(8)).timeout(Duration::from_secs(12))\n        .user_agent(\"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36\");\n    Ok(match s{\n        Setting::Custom(u)=>{\n            anyhow::ensure!(!u.trim().is_empty(),\"Escribe una dirección de proxy.\");\n            anyhow::ensure!(!u.trim().chars().any(char::is_whitespace),\"La dirección contiene espacios o saltos de línea.\");\n            b.no_proxy().proxy(reqwest::Proxy::all(parse(u)?.as_str()).map_err(|_|anyhow::anyhow!(\"Dirección de proxy no compatible.\"))?).build()?\n        }\n        _=>apply_with(b,s).build()?,\n    })\n}\n#[cfg(target_os=\"android\")]\npub async fn mha_online()->bool{\n    let s=active();\n    let Ok(http)=mha_client(&s)else{return false};\n    http.get(\"https://music.youtube.com/generate_204\").send().await.is_ok_and(|r|r.status().is_success())\n}\n#[cfg(target_os=\"android\")]\npub async fn mha_test(s:&Setting)->anyhow::Result<Duration>{\n    let total=Instant::now();\n    mha_note(\"proxy_test_start\",s,\"TLS=rustls/webpki; timeout=45s\");\n    let result=mha_test_inner(s).await;\n    match &result{\n        Ok(t)=>mha_note(\"proxy_test_ok\",s,&format!(\"latency_ms={} total_ms={}\",t.as_millis(),total.elapsed().as_millis())),\n        Err(e)=>{let chain=mha_chain(e.as_ref(),s);for (i,part) in chain.as_bytes().chunks(120).enumerate(){mha_note(\"proxy_test_fail\",s,&format!(\"part={i} {}\",String::from_utf8_lossy(part)));}}\n    }\n    result\n}\n#[cfg(target_os=\"android\")]\nasync fn mha_test_inner(s:&Setting)->anyhow::Result<Duration>{\n    let http=mha_client(s)?;\n    mha_note(\"proxy_parse_ok\",s,\"client built\");\n    if let Some(p)=s.resolve(){\n        let at=Instant::now();\n        let host=p.host_str().unwrap_or_default();let port=p.port_or_known_default().unwrap_or(8080);\n        match tokio::time::timeout(Duration::from_secs(5),TcpStream::connect((host,port))).await{\n            Ok(Ok(mut stream))=>{\n                mha_note(\"proxy_tcp_ok\",s,&format!(\"ms={}\",at.elapsed().as_millis()));\n                let handshake=async{match p.scheme(){\n                    \"http\"=>http_connect(&mut stream,&p,\"music.youtube.com\",443).await,\n                    \"socks5\"|\"socks5h\"=>socks5(&mut stream,&p,\"music.youtube.com\",443).await,\n                    _=>Ok(()),\n                }};\n                match tokio::time::timeout(Duration::from_secs(5),handshake).await{\n                    Ok(Ok(()))=>mha_note(\"proxy_tunnel_ok\",s,if p.scheme()==\"https\"{\"HTTPS CONNECT se verifica con reqwest\"}else{\"CONNECT/SOCKS accepted\"}),\n                    Ok(Err(e))=>mha_note(\"proxy_tunnel_error\",s,&mha_safe(&format!(\"{e:#}\"),s)),\n                    Err(_)=>mha_note(\"proxy_tunnel_error\",s,\"timeout\"),\n                }\n            }\n            Ok(Err(e))=>mha_note(\"proxy_tcp_error\",s,&format!(\"kind={:?} os={:?}\",e.kind(),e.raw_os_error())),\n            Err(_)=>mha_note(\"proxy_tcp_error\",s,\"timeout\"),\n        }\n    }\n    let t0=Instant::now();\n    let res=match http.get(\"https://music.youtube.com/generate_204\").send().await{\n        Ok(r)=>r,\n        Err(e)=>{\n            let detail=mha_chain(&e,s);for (i,part) in detail.as_bytes().chunks(120).enumerate(){mha_note(\"proxy_tls_http_error\",s,&format!(\"part={i} {}\",String::from_utf8_lossy(part)));}\n            anyhow::bail!(\"HTTPS/TLS: {}\",plain(e.without_url(),s.resolve().as_ref()));\n        }\n    };\n    let took=t0.elapsed();\n    mha_note(\"proxy_http_response\",s,&format!(\"status={} ms={}\",res.status().as_u16(),took.as_millis()));\n    anyhow::ensure!(res.status().is_success(),\"YouTube Music respondió HTTP {}\",res.status().as_u16());\n    let offered=crate::ytmapi::offered_through(&http).await;\n    mha_note(\"proxy_ytm_availability\",s,&format!(\"offered={offered}\"));\n    if !offered{\n        let tor=s.resolve().is_some_and(|p|p.scheme().starts_with(\"socks\")&&p.username().is_empty()&&matches!(p.host_str(),Some(\"127.0.0.1\"|\"localhost\"|\"::1\"))&&matches!(p.port(),Some(9050|9150)));\n        anyhow::ensure!(tor,\"El proxy responde, pero YouTube Music no confirmó disponibilidad.\");\n    }\n    Ok(took)\n}\n"
p.write_text(s)
for p in (root/"src").rglob("*.rs"):
    s=p.read_text();t=s.replace("*crate::proxy::active()", "crate::proxy::active()").replace("*proxy::active()", "proxy::active()")
    if t!=s:p.write_text(t)
p=root/"src/lyrics.rs";s=p.read_text()
import re
s=re.sub(r'self\s*\.http(?=\s*\.)', 'self.mha_http()', s)
s=change(s,"impl Client {","impl Client {\n    fn mha_http(&self)->reqwest::Client{\n        #[cfg(target_os=\"android\")]\n        {crate::proxy::http()}\n        #[cfg(not(target_os=\"android\"))]\n        {self.http.clone()}\n    }")
p.write_text(s)
p=root/"src/translate.rs";s=p.read_text()
import re
s=re.sub(r'self\s*\.http(?=\s*\.)', 'self.mha_http()', s)
s=change(s,"impl Client {","impl Client {\n    fn mha_http(&self)->reqwest::Client{\n        #[cfg(target_os=\"android\")]\n        {crate::proxy::http()}\n        #[cfg(not(target_os=\"android\"))]\n        {self.http.clone()}\n    }")
p.write_text(s)
p=root/"src/backend.rs";s=p.read_text()
s=change(s,"            log::warn!(\"{what} failed: {e:#}\");\n            match unreachable(&e) {","            log::warn!(\"{what} failed: {e:#}\");\n            #[cfg(target_os=\"android\")]\n            crate::proxy::mha_operation_error(what,&e);\n            match unreachable(&e) {")
s=change(s,"                        log::warn!(\"play {video_id}: {e:#}\");","                        log::warn!(\"play {video_id}: {e:#}\");\n                        #[cfg(target_os=\"android\")]\n                        crate::proxy::mha_operation_error(\"play\",&e);")
s=change(s,"                crate::mha_diag::event(\"download_failed\",&format!(\"id={} cause={}\",t.id,mha_failure(e)));","                crate::mha_diag::event(\"download_failed\",&format!(\"id={} cause={}\",t.id,mha_failure(e)));\n                crate::proxy::mha_operation_error(\"download\",e);")
p.write_text(s)
p=root/"src/ui/pages.rs";s=p.read_text()
s=change(s,"    if app.proxy_saved!=proxy::active(){note(ui,\"Configuración guardada. Cierra completamente Music Mha y vuelve a abrirla para aplicar los cambios.\");}","    if app.proxy_saved==proxy::active(){note(ui,\"Los cambios se aplican a las conexiones nuevas. Si ya se reproduce audio, inicia otra canción para cambiar de ruta.\");}")
s=s.replace("Duration::from_secs(25),proxy::mha_test", "Duration::from_secs(45),proxy::mha_test").replace("Tiempo de espera agotado (25 s)", "Tiempo de espera agotado (45 s)").replace("elapsed as f32/25.0", "elapsed as f32/45.0").replace("{elapsed} / 25 s", "{elapsed} / 45 s").replace("Guarda la configuración y reinicia para usarla.", "Guarda la configuración para las conexiones nuevas.")
p.write_text(s)


# Music Mha 0.4.3: independent persistent offline lyrics repair.
p=root/"src/backend.rs";s=p.read_text()
s=change(s,"            let (this,song)=(self.clone(),t.clone());\n            tokio::spawn(async move{let _=tokio::time::timeout(std::time::Duration::from_secs(12),this.lyrics_for(&song)).await;});","            // The independent persistent lyrics worker finds newly saved audio.")
s=change(s,"        let video_id = t.id.clone();\n        let (this, t) = (self.clone(), t.clone());\n        let fresh = tokio::spawn(async move {","        #[cfg(target_os=\"android\")]\n        if let Some(ref local)=saved{return local.clone();}\n        #[cfg(target_os=\"android\")]\n        if !crate::proxy::mha_online().await{return LyricsSet::default();}\n        let video_id = t.id.clone();\n        let (this, t) = (self.clone(), t.clone());\n        let fresh = tokio::spawn(async move {")
s+="\n#[cfg(target_os=\"android\")]\n#[derive(Clone,Default,serde::Serialize,serde::Deserialize)]\npub struct MhaLyricsProgress{\n    pub total:usize,pub synced:usize,pub plain:usize,pub missing:usize,pub exhausted:usize,pub unidentified:usize,pub active:usize,pub pending:usize,pub done:usize,pub covers:usize\n}\n#[cfg(target_os=\"android\")]\nstatic MHA_LYRICS_PROGRESS:std::sync::LazyLock<std::sync::Mutex<MhaLyricsProgress>>=std::sync::LazyLock::new(||std::sync::Mutex::new(MhaLyricsProgress::default()));\n#[cfg(target_os=\"android\")]\npub fn mha_lyrics_progress()->MhaLyricsProgress{MHA_LYRICS_PROGRESS.lock().unwrap().clone()}\n#[cfg(target_os=\"android\")]\nfn mha_lyrics_publish(v:MhaLyricsProgress){\n    let p=crate::data_dir().join(\"mha-lyrics-state.json\");let tmp=p.with_extension(\"tmp\");\n    if let Ok(b)=serde_json::to_vec(&v){if std::fs::write(&tmp,b).is_ok(){let _=std::fs::rename(tmp,p);}}\n    *MHA_LYRICS_PROGRESS.lock().unwrap()=v;\n}\n#[cfg(target_os=\"android\")]\nfn mha_lyrics_attempts_path()->std::path::PathBuf{crate::data_dir().join(\"mha-lyrics-attempts.json\")}\n#[cfg(target_os=\"android\")]\nfn mha_lyrics_save_attempts(m:&std::collections::HashMap<String,u8>){\n    let p=mha_lyrics_attempts_path();let tmp=p.with_extension(\"tmp\");\n    if let Ok(b)=serde_json::to_vec(m){if std::fs::write(&tmp,b).is_ok(){let _=std::fs::rename(tmp,p);}}\n}\n#[cfg(target_os=\"android\")]\nimpl Backend{\n    pub fn mha_start_lyrics(&self){\n        static STARTED:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(false);\n        if STARTED.swap(true,std::sync::atomic::Ordering::AcqRel){return}\n        let this=self.clone();\n        self.spawn(async move{\n            use std::time::Duration;\n            let mut attempts:std::collections::HashMap<String,u8>=std::fs::read(mha_lyrics_attempts_path()).ok().and_then(|b|serde_json::from_slice(&b).ok()).unwrap_or_default();\n            let mut covers_checked=false;\n            loop{\n                let mut tracks=crate::downloads::mha_indexed();\n                tracks.retain(|t|crate::downloads::path(&t.id).is_some());\n                tracks.sort_by(|a,b|a.id.cmp(&b.id));tracks.dedup_by(|a,b|a.id==b.id);\n                let mut v=MhaLyricsProgress{total:tracks.len(),..Default::default()};\n                let mut todo=Vec::new();\n                for t in tracks{\n                    if crate::mha_art::track_file(&t.id).is_file(){v.covers+=1;}\n                    if let Some(set)=crate::downloads::saved_lyrics(&t.id){\n                        if set.sources.iter().any(|l|l.lines.iter().any(|line|line.start>0)){v.synced+=1;}else{v.plain+=1;}\n                    }else if t.id.starts_with(\"mha-file:\"){v.unidentified+=1;}\n                    else if attempts.get(&t.id).copied().unwrap_or(0)>=2{v.exhausted+=1;}\n                    else{todo.push(t);}\n                }\n                v.missing=todo.len();v.done=v.synced+v.plain+v.exhausted+v.unidentified;\n                mha_lyrics_publish(v.clone());this.wake();\n                if todo.is_empty()&&covers_checked{tokio::time::sleep(Duration::from_secs(20)).await;continue}\n                if !crate::proxy::mha_online().await{tokio::time::sleep(Duration::from_secs(20)).await;continue}\n                if !covers_checked{covers_checked=true;this.mha_repair_covers();}\n                // First attempts across the library before second attempts. One worker,\n                // no duplicate audio downloads and no spending attempts while offline.\n                todo.sort_by_key(|t|attempts.get(&t.id).copied().unwrap_or(0));\n                let n=todo.len();\n                for (i,t) in todo.into_iter().enumerate(){\n                    if crate::downloads::saved_lyrics(&t.id).is_some(){continue}\n                    if !crate::proxy::mha_online().await{break}\n                    v.active=1;v.pending=n.saturating_sub(i+1);mha_lyrics_publish(v.clone());this.wake();\n                    let found=tokio::time::timeout(Duration::from_secs(65),this.fetch_lyrics(&t)).await;\n                    let set=found.unwrap_or_default();\n                    if !set.sources.is_empty(){\n                        let id=t.id.clone();let synced=set.sources.iter().any(|l|l.lines.iter().any(|line|line.start>0));\n                        let keep=set.clone();\n                        let _=tokio::task::spawn_blocking(move||crate::downloads::save_lyrics(&id,&keep)).await;\n                        if crate::downloads::saved_lyrics(&t.id).is_some(){\n                            if synced{v.synced+=1;}else{v.plain+=1;}\n                            v.missing=v.missing.saturating_sub(1);v.done+=1;\n                            crate::mha_diag::event(\"lyrics_saved\",&format!(\"id={} synced={synced}\",t.id));\n                        }else{\n                            crate::mha_diag::event(\"lyrics_storage_error\",&format!(\"id={}\",t.id));\n                            break\n                        }\n                    }else{\n                        if !crate::proxy::mha_online().await{break}\n                        let a=attempts.entry(t.id.clone()).or_default();*a=(*a+1).min(2);\n                        let count=*a;mha_lyrics_save_attempts(&attempts);\n                        crate::mha_diag::event(\"lyrics_attempt\",&format!(\"id={} attempt={count} result=empty_or_timeout\",t.id));\n                        if count>=2{v.exhausted+=1;v.missing=v.missing.saturating_sub(1);v.done+=1;}\n                    }\n                    v.active=0;mha_lyrics_publish(v.clone());this.wake();\n                    tokio::time::sleep(Duration::from_millis(300)).await;\n                }\n                v.active=0;v.pending=0;mha_lyrics_publish(v);this.wake();\n                tokio::time::sleep(Duration::from_secs(15)).await;\n            }\n        });\n    }\n}\n"
p.write_text(s)
p=root/"src/ui/mod.rs";s=p.read_text()
s=change(s,"        {crate::downloads::mha_prepare_backup();backend.mha_restore_downloads();}","        {crate::downloads::mha_prepare_backup();backend.mha_restore_downloads();backend.mha_start_lyrics();}")
p.write_text(s)
p=root/"src/ui/pages.rs";s=p.read_text()
s=change(s,"            if ui.button(\"Reparar portadas offline\").clicked(){app.backend.mha_repair_covers();}","            if ui.button(\"Reparar portadas offline\").clicked(){app.backend.mha_repair_covers();}\n            ui.add_space(8.0);ui.heading(\"Biblioteca offline\");\n            let lp=crate::backend::mha_lyrics_progress();\n            ui.add(egui::Label::new(format!(\"Audio: {} · Portadas: {} · Letras sincronizadas: {} · Letras convencionales: {} · Pendientes: {} · Sin resultado tras dos intentos: {} · Archivos sin ID: {}\",lp.total,lp.covers,lp.synced,lp.plain,lp.missing,lp.exhausted,lp.unidentified)).wrap());\n            if lp.total>0{ui.add(egui::ProgressBar::new((lp.synced+lp.plain) as f32/lp.total as f32).text(format!(\"Letras disponibles: {}/{}\",lp.synced+lp.plain,lp.total)));}\n            if lp.active>0{ui.label(format!(\"Buscando letras… {} pendientes\",lp.pending));}\n            ui.add(egui::Label::new(\"Las letras existentes se recuperan automáticamente al tener Internet, sin descargar otra vez el audio.\").wrap());")
p.write_text(s)
p=root/"mha-native/MhaActivity.java";s=p.read_text()
s=change(s,"file(\"mha-proxy-paste-result.json\").delete();\n        super.onCreate(state);","file(\"mha-proxy-paste-result.json\").delete();\n        file(\"mha-lyrics-state.json\").delete();\n        super.onCreate(state);")
s=change(s,"            if(s!=null&&s.optInt(\"active\")+s.optInt(\"pending\")>0){","            JSONObject lyrics=MhaMediaService.read(file(\"mha-lyrics-state.json\"));\n            if((s!=null&&s.optInt(\"active\")+s.optInt(\"pending\")>0)||(lyrics!=null&&lyrics.optInt(\"active\")>0)){")
p.write_text(s)
p=root/"mha-native/MhaDownloadService.java";s=p.read_text()
s=change(s,"    private JSONObject state(){JSONObject s=MhaMediaService.read(new File(getFilesDir(),\"mha-download-state.json\"));return s==null?new JSONObject():s;}","    private JSONObject state(){JSONObject s=MhaMediaService.read(new File(getFilesDir(),\"mha-download-state.json\"));if(s==null)s=new JSONObject();JSONObject l=MhaMediaService.read(new File(getFilesDir(),\"mha-lyrics-state.json\"));try{if(l!=null){s.put(\"lyrics_active\",l.optInt(\"active\"));s.put(\"lyrics_pending\",l.optInt(\"pending\"));s.put(\"lyrics_done\",l.optInt(\"done\"));s.put(\"lyrics_total\",l.optInt(\"total\"));}}catch(Exception ignored){}return s;}")
s=change(s,"        boolean active=s.optInt(\"active\")+s.optInt(\"pending\")>0;","        boolean active=s.optInt(\"active\")+s.optInt(\"pending\")+s.optInt(\"lyrics_active\")>0;")
s=change(s,"            .setContentText(Math.max(0,finished-failed)+\" completadas · \"+pending+\" pendientes · \"+failed+\" errores\")","            .setContentText(Math.max(0,finished-failed)+\" audio · \"+pending+\" pendientes · \"+failed+\" errores · Letras \"+s.optInt(\"lyrics_done\")+\"/\"+s.optInt(\"lyrics_total\"))")
s=change(s,"            .setStyle(new Notification.BigTextStyle().bigText(finished+\" de \"+total+\" procesadas · \"+active+\" activas · \"+pending+\" pendientes · \"+failed+\" errores\"))","            .setStyle(new Notification.BigTextStyle().bigText(finished+\" de \"+total+\" audios · \"+pending+\" pendientes · \"+failed+\" errores. Letras: \"+s.optInt(\"lyrics_done\")+\"/\"+s.optInt(\"lyrics_total\")+\" revisadas · \"+s.optInt(\"lyrics_pending\")+\" pendientes\"))")
s=change(s,"+\":\"+s.optInt(\"round\");","+\":\"+s.optInt(\"round\")+\":\"+s.optInt(\"lyrics_active\")+\":\"+s.optInt(\"lyrics_done\")+\":\"+s.optInt(\"lyrics_pending\");")
p.write_text(s)


# Music Mha 0.4.4: network-route lifecycle and playback diagnostics, preserve server authorization.
p=root/"Cargo.toml";s=p.read_text()
s=change(s,"version = \"0.4.3\"","version = \"0.4.4\"")
s=change(s,"name = \"android.permission.INTERNET\"","name = \"android.permission.INTERNET\"\n\n[[package.metadata.android.uses_permission]]\nname = \"android.permission.ACCESS_NETWORK_STATE\"")
p.write_text(s)
p=root/"src/proxy.rs";s=p.read_text()
s=change(s,"        CIRCUIT.store(0,std::sync::atomic::Ordering::Relaxed);\n        *HTTP.write().unwrap()=None;\n        mha_note(\"proxy_apply\",s,\"new connections use saved setting; existing streams may finish\");","        CIRCUIT.store(0,std::sync::atomic::Ordering::Relaxed);\n        *HTTP.write().unwrap()=None;\n        MHA_ROUTE_GENERATION.fetch_add(1,std::sync::atomic::Ordering::AcqRel);\n        mha_note(\"proxy_apply\",s,\"new connections use saved setting; existing streams may finish\");")
s=change(s,"pub fn http() -> reqwest::Client {\n    if let Some(c) = HTTP.read().unwrap().as_ref() {","pub fn http() -> reqwest::Client {\n    #[cfg(target_os=\"android\")]\n    mha_check_network();\n    if let Some(c) = HTTP.read().unwrap().as_ref() {")
s+="\n#[cfg(target_os=\"android\")]\nstatic MHA_ROUTE_GENERATION:std::sync::atomic::AtomicU64=std::sync::atomic::AtomicU64::new(1);\n#[cfg(target_os=\"android\")]\nstatic MHA_NETWORK_STATE:std::sync::Mutex<Option<String>>=std::sync::Mutex::new(None);\n#[cfg(target_os=\"android\")]\npub fn mha_route_generation()->u64{\n    mha_check_network();\n    MHA_ROUTE_GENERATION.load(std::sync::atomic::Ordering::Acquire)\n}\n#[cfg(target_os=\"android\")]\nfn mha_check_network(){\n    let Ok(next)=std::fs::read_to_string(crate::data_dir().join(\"mha-network-state.txt\"))else{return};\n    let mut state=MHA_NETWORK_STATE.lock().unwrap();\n    if state.as_ref()==Some(&next){return}\n    let changed=state.is_some();*state=Some(next.clone());\n    if changed{\n        *HTTP.write().unwrap()=None;\n        MHA_ROUTE_GENERATION.fetch_add(1,std::sync::atomic::Ordering::AcqRel);\n    }\n    let transport=next.split('|').nth(1).unwrap_or(\"unknown\");\n    let transport=match transport{\"vpn\"=>\"vpn\",\"wifi\"=>\"wifi\",\"cellular\"=>\"cellular\",\"ethernet\"=>\"ethernet\",\"offline\"=>\"offline\",_=>\"unknown\"};\n    mha_note(\"network_route\",&active(),&format!(\"transport={transport} changed={changed} generation={}\",MHA_ROUTE_GENERATION.load(std::sync::atomic::Ordering::Acquire)));\n}\n#[cfg(target_os=\"android\")]\npub fn mha_player_status(client:&str,status:&str,reason:&str){\n    let s=active();\n    let reason=mha_safe(reason,&s);\n    let status=match status{\"OK\"|\"LOGIN_REQUIRED\"|\"UNPLAYABLE\"|\"ERROR\"|\"AGE_CHECK_REQUIRED\"|\"CONTENT_CHECK_REQUIRED\"|\"LIVE_STREAM_OFFLINE\"=>status,_=>\"OTHER\"};\n    let lower=reason.to_ascii_lowercase();\n    let kind=if lower.contains(\"not a bot\"){\"bot_verification\"}else if lower.contains(\"confirm your age\")||lower.contains(\"age-restricted\"){\"age\"}else if lower.contains(\"premium\"){\"premium\"}else if lower.contains(\"country\")||lower.contains(\"region\"){\"region\"}else if status==\"LOGIN_REQUIRED\"{\"account_required\"}else if status==\"OK\"{\"allowed\"}else{\"other\"};\n    mha_note(\"player_status\",&s,&format!(\"client={client} status={status} reason_kind={kind} {}\",reason.chars().take(100).collect::<String>()));\n}\n"
p.write_text(s)
p=root/"src/ytmapi.rs";s=p.read_text()
s=change(s,"    checked: std::sync::atomic::AtomicBool,\n    unavailable:","    checked: std::sync::atomic::AtomicBool,\n    #[cfg(target_os=\"android\")]\n    mha_route: std::sync::atomic::AtomicU64,\n    unavailable:")
s=change(s,"            checked: Default::default(),\n            unavailable:","            checked: Default::default(),\n            #[cfg(target_os=\"android\")]\n            mha_route: Default::default(),\n            unavailable:")
s=change(s,"        let mut slot = self.web.lock().await;\n        let now = crate::unix_secs();","        let mut slot = self.web.lock().await;\n        #[cfg(target_os=\"android\")]\n        {\n            let route=crate::proxy::mha_route_generation();\n            if self.mha_route.swap(route,Relaxed)!=route{\n                // A network/proxy transition invalidates the previous route's web metadata.\n                // Do not retry an explicit playback authorization refusal.\n                *slot=None;self.checked.store(false,Relaxed);self.unavailable.store(false,Relaxed);self.failed_at.store(0,Relaxed);\n                crate::mha_diag::event(\"visitor_context\",\"network changed; standard web session initialization\");\n            }\n        }\n        let now = crate::unix_secs();")
s=change(s,"                        log::warn!(\"couldn't read music.youtube.com: {e:#}\");\n                        self.failed_at.store(now, Relaxed);","                        log::warn!(\"couldn't read music.youtube.com: {e:#}\");\n                        #[cfg(target_os=\"android\")]\n                        crate::proxy::mha_operation_error(\"visitor_context\",&e);\n                        self.failed_at.store(now, Relaxed);")
p.write_text(s)
p=root/"src/innertube.rs";s=p.read_text()
s=change(s,"    let status = &resp[\"playabilityStatus\"];\n    if status[\"status\"] != \"OK\" {","    let status = &resp[\"playabilityStatus\"];\n    #[cfg(target_os=\"android\")]\n    crate::proxy::mha_player_status(client.name,status[\"status\"].as_str().unwrap_or(\"UNKNOWN\"),status[\"reason\"].as_str().unwrap_or(\"\"));\n    if status[\"status\"] != \"OK\" {")
p.write_text(s)
p=root/"src/backend.rs";s=p.read_text()
s=change(s,"                let session = self.api.account().ok_or_else(|| anyhow::anyhow!(\"sign in to play this song\"))?;\n                if self.is_premium(&session).await {","                #[cfg(target_os=\"android\")]\n                if self.api.account().is_none(){\n                    // Preserve YouTube’s original authorization decision instead of hiding it.\n                    return Err(e);\n                }\n                let session = self.api.account().ok_or_else(|| anyhow::anyhow!(\"sign in to play this song\"))?;\n                if self.is_premium(&session).await {")
s=change(s,"        let (source, s) = self.resolve(video_id, Want::Play).await?;\n        Ok(Found::Url(source, s))","        #[cfg(target_os=\"android\")]\n        let route=crate::proxy::mha_route_generation();\n        let (source, s) = self.resolve(video_id, Want::Play).await?;\n        #[cfg(target_os=\"android\")]\n        {\n            anyhow::ensure!(route==crate::proxy::mha_route_generation(),\"Network changed during playback preparation. Please try again.\");\n            crate::mha_diag::event(\"player_resolved\",&format!(\"source={source:?} route={route} duration_ms={}\",s.duration_ms));\n        }\n        Ok(Found::Url(source, s))")
s=change(s,"        let (this, buffer) = (self.clone(), shared.clone());\n        self.rt.spawn(async move {\n            stream::download(this.http(), s.media, s.user_agent, buffer.clone(), refresh).await;","        let (this, buffer) = (self.clone(), shared.clone());\n        let http=self.http();\n        self.rt.spawn(async move {\n            stream::download(http, s.media, s.user_agent, buffer.clone(), refresh).await;")
s=change(s,"        let (opus, size) = (stream.opus, stream.size);\n        let starts =","        let (opus, size) = (stream.opus, stream.size);\n        #[cfg(target_os=\"android\")]\n        let route=crate::proxy::mha_route_generation();\n        let starts =")
s=change(s,"                let want = if opus { Want::Opus } else { Want::Aac };\n                let s = this.resolve_from(source, &id, want).await?;","                #[cfg(target_os=\"android\")]\n                anyhow::ensure!(route==crate::proxy::mha_route_generation(),\"Network changed during audio transfer. Please try again.\");\n                let want = if opus { Want::Opus } else { Want::Aac };\n                let s = this.resolve_from(source, &id, want).await?;\n                #[cfg(target_os=\"android\")]\n                anyhow::ensure!(route==crate::proxy::mha_route_generation(),\"Network changed during audio transfer. Please try again.\");")
s=change(s,"        let (source, s) = self.resolve(&t.id, if opus { Want::Opus } else { Want::Aac }).await?;\n        log::info!(\"download {}: {} bytes from {source:?}\", t.id, s.size);","        #[cfg(target_os=\"android\")]\n        let route=crate::proxy::mha_route_generation();\n        let (source, s) = self.resolve(&t.id, if opus { Want::Opus } else { Want::Aac }).await?;\n        #[cfg(target_os=\"android\")]\n        anyhow::ensure!(route==crate::proxy::mha_route_generation(),\"Network changed during download preparation. Please try again.\");\n        log::info!(\"download {}: {} bytes from {source:?}\", t.id, s.size);")
p.write_text(s)
p=root/"src/stream.rs";s=p.read_text()
s=change(s,"        .and_then(reqwest::Response::error_for_status)\n        .map_err(reqwest::Error::without_url)?;\n    if matches!(range, Range::Header(..)) {","        .and_then(reqwest::Response::error_for_status)\n        .map_err(reqwest::Error::without_url)\n        .inspect_err(|e|{\n            #[cfg(target_os=\"android\")]\n            crate::mha_diag::event(\"audio_http_error\",&format!(\"status={:?} connect={} timeout={} body={}\",e.status(),e.is_connect(),e.is_timeout(),e.is_body()));\n        })?;\n    if matches!(range, Range::Header(..)) {")
p.write_text(s)
p=root/"src/ui/responses.rs";s=p.read_text()
s=change(s,"            let age_restricted = msg.contains(\"age-restricted\") || msg.contains(\"confirm your age\");","            let age_restricted = msg.contains(\"age-restricted\") || msg.contains(\"confirm your age\");\n            #[cfg(target_os=\"android\")]\n            {\n                let lower=msg.to_ascii_lowercase();\n                if lower.contains(\"not a bot\")||lower.contains(\"login_required\")&&!age_restricted&&!lower.contains(\"premium\"){\n                    self.skip_streak=0;\n                    self.toast(if lower.contains(\"not a bot\"){\"YouTube solicita verificar tu identidad antes de reproducir. Consulta el diagnóstico de conexión.\".into()}else{\"YouTube solicita autenticación para reproducir esta canción. Consulta el diagnóstico.\".into()});\n                    return;\n                }\n                if lower.contains(\"network changed during\"){\n                    self.skip_streak=0;self.toast(\"Cambió la red durante la conexión de audio. Pulsa reproducir nuevamente.\".into());return;\n                }\n            }")
p.write_text(s)
p=root/"mha-native/MhaActivity.java";s=p.read_text()
s=change(s,"        file(\"mha-lyrics-state.json\").delete();\n        super.onCreate(state);","        file(\"mha-lyrics-state.json\").delete();\n        file(\"mha-network-state.txt\").delete();\n        super.onCreate(state);")
s=change(s,"    private final Runnable poll=new Runnable(){public void run(){","    private String lastNetwork=\"\";\n    private void publishNetwork(){\n        try{\n            android.net.ConnectivityManager cm=getSystemService(android.net.ConnectivityManager.class);\n            android.net.Network n=cm==null?null:cm.getActiveNetwork();\n            android.net.NetworkCapabilities c=n==null?null:cm.getNetworkCapabilities(n);\n            String transport=n==null?\"offline\":c==null?\"unknown\":c.hasTransport(android.net.NetworkCapabilities.TRANSPORT_VPN)?\"vpn\":c.hasTransport(android.net.NetworkCapabilities.TRANSPORT_WIFI)?\"wifi\":c.hasTransport(android.net.NetworkCapabilities.TRANSPORT_CELLULAR)?\"cellular\":c.hasTransport(android.net.NetworkCapabilities.TRANSPORT_ETHERNET)?\"ethernet\":\"unknown\";\n            String key=(n==null?\"none\":Long.toString(n.getNetworkHandle()))+\"|\"+transport;\n            if(!key.equals(lastNetwork)){MhaMediaService.atomic(file(\"mha-network-state.txt\"),key);lastNetwork=key;}\n        }catch(Exception ignored){}\n    }\n    private final Runnable poll=new Runnable(){public void run(){")
s=change(s,"        if(!visible)return;\n        ensureService();","        if(!visible)return;\n        publishNetwork();\n        ensureService();")
p.write_text(s)


# Music Mha 0.4.5: compile repair and scalable local catalog.
p=root/"Cargo.toml";s=p.read_text()
s=change(s,"version = \"0.4.4\"","version = \"0.4.5\"")
p.write_text(s)
p=root/"src/ui/responses.rs";s=p.read_text()
s=change(s,"Consulta el diagnóstico de conexión.\".into()}else{\"YouTube solicita autenticación para reproducir esta canción. Consulta el diagnóstico.\".into()}","Consulta el diagnóstico de conexión.\"}else{\"YouTube solicita autenticación para reproducir esta canción. Consulta el diagnóstico.\"}")
s=change(s,"Pulsa reproducir nuevamente.\".into());return;","Pulsa reproducir nuevamente.\");return;")
p.write_text(s)
p=root/"src/mha_library.rs";s=p.read_text()
s=change(s,"pub fn groups(artists:bool)->Vec<Playlist>{","fn build_groups(artists:bool)->Vec<Playlist>{")
s=change(s,"    for t in crate::downloads::mha_indexed().into_iter().filter(crate::downloads::mha_valid_track){","    for t in crate::downloads::mha_indexed(){")
s=change(s,"            if !p.tracks.iter().any(|x|x.id==t.id){p.tracks.push(t.clone());}","            if p.tracks.last().is_none_or(|x|x.id!=t.id){p.tracks.push(t.clone());}")
s+="\n#[cfg(target_os=\"android\")]\ntype MhaCatalog=std::sync::Arc<Vec<Playlist>>;\n#[cfg(target_os=\"android\")]\nstatic MHA_CATALOG:std::sync::Mutex<Option<((u64,usize),(MhaCatalog,MhaCatalog))>>=std::sync::Mutex::new(None);\n#[cfg(target_os=\"android\")]\nstatic MHA_CATALOG_LOADING:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(false);\n#[cfg(target_os=\"android\")]\npub fn groups_cached(artists:bool,ctx:&egui::Context)->MhaCatalog{\n    let stamp=(crate::downloads::looks(),crate::downloads::saves());\n    let g=MHA_CATALOG.lock().unwrap();\n    let current=g.as_ref().map(|(_,v)|if artists{v.0.clone()}else{v.1.clone()});\n    let fresh=g.as_ref().is_some_and(|(s,_)|*s==stamp);\n    drop(g);\n    if !fresh&&!MHA_CATALOG_LOADING.swap(true,std::sync::atomic::Ordering::AcqRel){\n        let ctx=ctx.clone();\n        std::thread::spawn(move||{\n            let at=std::time::Instant::now();\n            let artists=std::sync::Arc::new(build_groups(true));let albums=std::sync::Arc::new(build_groups(false));\n            crate::mha_diag::event(\"catalog_index\",&format!(\"artists={} albums={} ms={}\",artists.len(),albums.len(),at.elapsed().as_millis()));\n            *MHA_CATALOG.lock().unwrap()=Some((stamp,(artists,albums)));\n            MHA_CATALOG_LOADING.store(false,std::sync::atomic::Ordering::Release);ctx.request_repaint();\n        });\n    }\n    current.unwrap_or_default()\n}\n#[cfg(target_os=\"android\")]\npub fn groups(artists:bool)->Vec<Playlist>{\n    if let Some((_,(a,b)))=MHA_CATALOG.lock().unwrap().as_ref(){return if artists{a.as_ref().clone()}else{b.as_ref().clone()}}\n    build_groups(artists)\n}\n#[cfg(target_os=\"android\")]\npub fn group_by_id(id:&str)->Option<Playlist>{\n    let g=MHA_CATALOG.lock().unwrap();\n    if let Some((_,(a,b)))=g.as_ref(){return (if id.starts_with(\"mha:artist:\"){a}else{b}).iter().find(|p|p.id==id).cloned()}\n    drop(g);build_groups(id.starts_with(\"mha:artist:\")).into_iter().find(|p|p.id==id)\n}\n#[cfg(target_os=\"android\")]\npub fn list_summaries()->Vec<(String,String,Vec<crate::model::Thumb>)>{\n    state().lock().unwrap().lists.iter().map(|p|(p.id.clone(),p.title.clone(),if p.thumbs.is_empty(){p.tracks.first().map(crate::mha_art::track_thumbs).unwrap_or_default()}else{p.thumbs.clone()})).collect()\n}\n#[cfg(target_os=\"android\")]\npub fn list_by_id(id:&str)->Option<Playlist>{state().lock().unwrap().lists.iter().find(|p|p.id==id).cloned()}\n"
p.write_text(s)
p=root/"src/ui/mha_local.rs";s=p.read_text()
s=change(s,"return local::groups(id.starts_with(\"mha:artist:\")).into_iter().find(|p|p.id==id);","return local::group_by_id(id);")
s=change(s,"    local::snapshot().lists.into_iter().find(|p|p.id==id)","    local::list_by_id(id)")
p.write_text(s)
p=root/"src/downloads.rs";s=p.read_text()
s+="\n#[cfg(target_os=\"android\")]\npub fn mha_index_has(id:&str)->bool{let st=STATE.read().unwrap();st.index.contains_key(id)&&!st.gone.contains(id)}\n"
p.write_text(s)
p=root/"src/ui/pages.rs";s=p.read_text()
a=s.index("fn mha_library_cards(app:&mut App,ui:&mut Ui){");b=s.index("\n#[cfg(target_os=\"android\")]\nfn mha_local_collection",a+1);s=s[:a]+"fn mha_library_cards(app:&mut App,ui:&mut Ui){\n    if ui.button(\"Nueva lista\").clicked(){app.actions.push(Action::NewPlaylist(Vec::new()));}\n    let mut cards=crate::mha_library::list_summaries();\n    if let Some(top)=super::mha_local::playlist(app,crate::mha_library::TOP){cards.insert(0,(top.id,top.title,top.thumbs));}\n    let query=mha_library_query(ui);\n    cards.retain(|(_,title,_)|mha_match(title,&query));\n    mha_tiles(ui,4,cards.len(),|ui,i,r|{\n        let (id,title,thumbs)=&cards[i];mha_tile(ui,r,id,title,thumbs,false,&mut app.actions);\n    });\n}\n"+s[b:]
a=s.index("fn mha_catalog(app:&mut App,ui:&mut Ui,artists:bool){");b=s.index("\n#[cfg(target_os=\"android\")]\nfn mha_history",a+1);s=s[:a]+"fn mha_catalog(app:&mut App,ui:&mut Ui,artists:bool){\n    let groups=crate::mha_library::groups_cached(artists,ui.ctx());\n    if groups.is_empty(){ui.label(\"Preparando catálogo local…\");return}\n    let query=mha_library_query(ui);\n    let visible:Vec<_>=groups.iter().filter(|p|mha_match(&p.title,&query)).collect();\n    mha_tiles(ui,if artists{5}else{4},visible.len(),|ui,i,r|{\n        let p=visible[i];mha_tile(ui,r,&p.id,&p.title,&p.thumbs,artists,&mut app.actions);\n    });\n}\n"+s[b:]
s+="\n#[cfg(target_os=\"android\")]\nfn mha_match(s:&str,q:&str)->bool{if q.is_empty(){return true}let s=s.to_lowercase();q.split_whitespace().all(|w|s.contains(w))}\n#[cfg(target_os=\"android\")]\nfn mha_library_query(ui:&mut Ui)->String{\n    let id=egui::Id::new(\"mha-local-library-search\");\n    let mut q=ui.ctx().data(|d|d.get_temp::<String>(id)).unwrap_or_default();\n    ui.add(egui::TextEdit::singleline(&mut q).hint_text(\"Buscar en biblioteca local\").desired_width(ui.available_width()));\n    if !q.is_empty()&&ui.small_button(\"Limpiar búsqueda\").clicked(){q.clear();}\n    ui.ctx().data_mut(|d|d.insert_temp(id,q.clone()));q.trim().to_lowercase()\n}\n#[cfg(target_os=\"android\")]\nfn mha_tiles(ui:&mut Ui,cols:usize,n:usize,mut draw:impl FnMut(&mut Ui,usize,Rect)){\n    let gap=7.0;\n    let w=((ui.available_width()-gap*(cols-1)as f32)/cols as f32).max(18.0);\n    let h=w+37.0;\n    let rows=n.div_ceil(cols);\n    let (space,_)=ui.allocate_exact_size(vec2(ui.available_width(),rows as f32*h),Sense::hover());\n    let clip=ui.clip_rect();\n    let first=((clip.top()-space.top())/h).floor().max(0.0)as usize;\n    let last=(((clip.bottom()-space.top())/h).ceil().max(0.0)as usize+1).min(rows);\n    for row in first.min(rows)..last{\n        for col in 0..cols{\n            let i=row*cols+col;if i>=n{break}\n            let r=Rect::from_min_size(pos2(space.left()+col as f32*(w+gap),space.top()+row as f32*h),vec2(w,h-3.0));\n            draw(ui,i,r);\n        }\n    }\n}\n#[cfg(target_os=\"android\")]\nfn mha_tile(ui:&mut Ui,r:Rect,id:&str,title:&str,thumbs:&[crate::model::Thumb],round:bool,acts:&mut Vec<Action>){\n    let response=ui.interact(r,ui.scope_id().with((\"mha-compact\",id)),Sense::click());\n    let art=Rect::from_min_size(r.min,Vec2::splat(r.width()));\n    widgets::paint_cover(ui,art,thumbs,if round{r.width()/2.0}else{7.0},1.0);\n    let mut short=title.chars().take(25).collect::<String>();\n    if title.chars().count()>25{short.push('…');}\n    let text=ui.painter().layout(short,theme::regular(12.0),theme::text(),r.width());\n    let tp=pos2(r.left(),art.bottom()+3.0);\n    ui.painter().with_clip_rect(Rect::from_min_max(tp,r.max)).galley(tp,text,theme::text());\n    if response.clicked(){acts.push(Action::Open(Target::Playlist(id.to_owned())));}\n    response.on_hover_text(title);\n}\n"
p.write_text(s)


# Local-first navigation and bounded artwork cache.
p=root/"src/downloads.rs";s=p.read_text()
s=change(s,"pub fn all() -> Vec<Track> {","#[cfg(target_os=\"android\")]\npub fn all() -> Vec<Track> {mha_indexed()}\n#[cfg(not(target_os=\"android\"))]\npub fn all() -> Vec<Track> {")
p.write_text(s)
p=root/"src/ui/pages.rs";s=p.read_text()
a=s.index("    #[cfg(target_os=\"android\")]\n    if !q.trim().is_empty() && app.search_all_shown().is_none(){");b=s.index("    let pick = super::transfer::pick_banner(app, ui);",a);s=s[:a]+"    #[cfg(target_os=\"android\")]\n    if app.offline {\n        mha_local_search(app,ui,q,now);return;\n    }\n"+s[b:]
s=change(s,"fn home(app: &mut App, ui: &mut Ui, now: f64) {","fn home(app: &mut App, ui: &mut Ui, now: f64) {\n    #[cfg(target_os=\"android\")]\n    {mha_home(app,ui,now);return;}")
s=change(s,"    if page == Page::Home {\n        let remaining =","    if !cfg!(target_os=\"android\") && page == Page::Home {\n        let remaining =")
s=change(s,"        song_grid(ui, &rows, &app.liked, &mut app.actions, \"ex-top\", crate::tr!(\"nav-top-songs\"), None, &e.top, 4, false);","        #[cfg(target_os=\"android\")]\n        let top:Vec<_>=e.top.iter().filter(|t|!crate::downloads::mha_index_has(&t.id)).cloned().collect();\n        #[cfg(not(target_os=\"android\"))]\n        let top=&e.top;\n        song_grid(ui, &rows, &app.liked, &mut app.actions, \"ex-top\", crate::tr!(\"nav-top-songs\"), None, &top, 4, false);")
s=change(s,"    if tab==LibTab::Songs{mha_favorites(app,ui,now);return;}","    if matches!(tab,LibTab::Songs|LibTab::Downloads){mha_download_grid(app,ui,now);return;}\n    #[cfg(target_os=\"android\")]\n    if tab==LibTab::Saved{mha_favorites(app,ui,now);return;}")
s+="\n#[cfg(target_os=\"android\")]\nfn mha_tracks_cached(ctx:&egui::Context)->std::sync::Arc<Vec<crate::model::Track>>{\n    type Tracks=std::sync::Arc<Vec<crate::model::Track>>;\n    let id=egui::Id::new(\"mha-indexed-tracks\");\n    let stamp=(crate::downloads::looks(),crate::downloads::saves());\n    if let Some((old,v))=ctx.data(|d|d.get_temp::<((u64,usize),Tracks)>(id)){if old==stamp{return v}}\n    let v=std::sync::Arc::new(crate::downloads::mha_indexed());\n    ctx.data_mut(|d|d.insert_temp(id,(stamp,v.clone())));v\n}\n#[cfg(target_os=\"android\")]\nfn mha_local_search(app:&mut App,ui:&mut Ui,q:&str,now:f64){\n    let tracks=mha_tracks_cached(ui.ctx());\n    let query=q.to_lowercase();\n    let filtered:Vec<_>=tracks.iter().filter(|t|mha_match(&format!(\"{} {} {}\",t.title,t.artist_line(),t.album.as_ref().map(|a|a.name.as_str()).unwrap_or(\"\")),&query)).take(100).cloned().collect();\n    ui.label(\"Resultados locales\");\n    let rows=Rows::new(app,now);\n    for (i,t) in filtered.iter().enumerate(){let o=rows.opts(&app.liked,t,None,true);if track_row(ui,t,&o,&mut app.actions).clicked(){app.actions.push(Action::Play(filtered.clone(),i));}}\n}\n#[cfg(target_os=\"android\")]\nfn mha_download_grid(app:&mut App,ui:&mut Ui,_now:f64){\n    let query=mha_library_query(ui);\n    let all=mha_tracks_cached(ui.ctx());\n    let tracks:Vec<_>=all.iter().filter(|t|query.is_empty()||mha_match(&format!(\"{} {} {}\",t.title,t.artist_line(),t.album.as_ref().map(|a|a.name.as_str()).unwrap_or(\"\")),&query)).collect();\n    ui.label(format!(\"{} canciones locales\",tracks.len()));\n    mha_tiles(ui,4,tracks.len(),|ui,i,r|{\n        let t=tracks[i];\n        let response=ui.interact(r,ui.scope_id().with((\"mha-song-tile\",&t.id)),Sense::click());\n        let art=Rect::from_min_size(r.min,Vec2::splat(r.width()));\n        widgets::paint_cover(ui,art,&crate::mha_art::local_thumbs(t),7.0,1.0);\n        let short=t.title.chars().take(25).collect::<String>();\n        let text=ui.painter().layout(short,theme::regular(12.0),theme::text(),r.width());\n        let tp=pos2(r.left(),art.bottom()+3.0);ui.painter().with_clip_rect(Rect::from_min_max(tp,r.max)).galley(tp,text,theme::text());\n        if response.clicked(){app.actions.push(Action::Play(tracks.iter().map(|t|(*t).clone()).collect(),i));}\n        response.on_hover_text(&t.title);\n    });\n}\n#[cfg(target_os=\"android\")]\nfn mha_home(app:&mut App,ui:&mut Ui,now:f64){\n    page_title(ui,\"Inicio\");\n    ui.label(\"Tu música sin conexión\");\n    let tracks=mha_tracks_cached(ui.ctx());\n    if tracks.is_empty(){ui.label(\"Descarga música desde Explorar para escucharla aquí.\");if ui.button(\"Explorar música\").clicked(){app.go(Page::Explore);}return}\n    let rows=Rows::new(app,now);\n    let recent:Vec<_>=crate::mha_library::history().into_iter().map(|e|e.track).filter(|t|crate::downloads::mha_index_has(&t.id)).take(12).collect();\n    ui.heading(\"Escuchadas recientemente\");\n    let shown=if recent.is_empty(){tracks.iter().take(12).cloned().collect::<Vec<_>>()}else{recent};\n    for (i,t) in shown.iter().enumerate(){let o=rows.opts(&app.liked,t,None,true);if track_row(ui,t,&o,&mut app.actions).clicked(){app.actions.push(Action::Play(shown.clone(),i));}}\n    ui.heading(\"Tus listas\");\n    mha_library_cards(app,ui);\n}\n"
p.write_text(s)
p=root/"src/ui/mod.rs";s=p.read_text()
s=change(s,"        backend.request(Req::Home(None));","        #[cfg(not(target_os=\"android\"))]\n        backend.request(Req::Home(None));")
s=change(s,"        let start = start_page(&start_choice, logged_in, show_podcasts);","        let start = if cfg!(target_os=\"android\"){Page::Home}else{start_page(&start_choice, logged_in, show_podcasts)};")
s=change(s,"        if logged_in {\n            if !start_asks_library {","        if logged_in && !cfg!(target_os=\"android\") {\n            if !start_asks_library {")
s=change(s,"            Page::Home if !self.home_loading => {","            Page::Home if cfg!(target_os=\"android\")=>None,\n            Page::Home if !self.home_loading => {")
s=change(s,"            Page::Library(LibTab::History) if self.logged_in => Some(Req::History),","            Page::Library(_) if cfg!(target_os=\"android\")=>None,\n            Page::Library(LibTab::History) if self.logged_in => Some(Req::History),")
s=change(s,"            self.liked.extend(crate::mha_library::favorite_ids());","            let rid=egui::Id::new(\"mha-liked-revision\");let rev=crate::mha_library::revision();\n            if ctx.data(|d|d.get_temp::<u64>(rid))!=Some(rev){self.liked.extend(crate::mha_library::favorite_ids());ctx.data_mut(|d|d.insert_temp(rid,rev));}")
p.write_text(s)
p=root/"src/backend.rs";s=p.read_text()
s=change(s,"    pub fn request(&self, req: Req) {\n        let (what, quiet)","    pub fn request(&self, req: Req) {\n        #[cfg(target_os=\"android\")]\n        if matches!(&req,Req::Home(_)|Req::HomeMore(_)|Req::MoreQuickPicks(_)){return}\n        let (what, quiet)")
s=change(s,"            let mut covers_checked=false;\n            loop{","            let mut covers_checked=false;\n            tokio::time::sleep(Duration::from_secs(45)).await;\n            loop{")
p.write_text(s)
p=root/"src/mha_art.rs";s=p.read_text()
s=change(s,"static READY:LazyLock<Mutex<HashSet<String>>>=LazyLock::new(||Mutex::new(HashSet::new()));","static READY:LazyLock<Mutex<std::collections::VecDeque<String>>>=LazyLock::new(||Mutex::new(std::collections::VecDeque::new()));")
s=change(s,"    if READY.lock().unwrap().contains(&k){return Some(uri)}","    {let mut ready=READY.lock().unwrap();if let Some(i)=ready.iter().position(|x|x==&k){let key=ready.remove(i).unwrap();ready.push_back(key);return Some(uri)}}")
s=change(s,"    if LOADING.lock().unwrap().insert(k.clone()){","    let mut loading=LOADING.lock().unwrap();\n    if loading.len()>=3{return None}\n    if loading.insert(k.clone()){\n        drop(loading);")
s=change(s,"            if let Some(bytes)=bytes{ctx.include_bytes(uri,bytes);READY.lock().unwrap().insert(k.clone());ctx.request_repaint();}","            if let Some(bytes)=bytes{ctx.include_bytes(uri,bytes);let mut ready=READY.lock().unwrap();ready.push_back(k.clone());while ready.len()>96{if let Some(old)=ready.pop_front(){ctx.forget_image(&format!(\"bytes://mha-{}.png\",key(&old)));}}ctx.request_repaint();}")
s=change(s,"            else{MISS.lock().unwrap().insert(k.clone(),std::time::Instant::now());}","            else{let mut miss=MISS.lock().unwrap();if miss.len()>2048{miss.retain(|_,at|at.elapsed().as_secs()<30);if miss.len()>2048{miss.clear();}}miss.insert(k.clone(),std::time::Instant::now());ctx.request_repaint();}")
s+="\npub fn local_thumbs(t:&Track)->Vec<Thumb>{vec![Thumb{url:format!(\"mha-track:{}\",t.id),width:512,height:512}]}\n"
p.write_text(s)


# Android Auto: locally stored artwork and bounded browser pages.
p=root/"src/mha_art.rs";s=p.read_text()
s+="\npub fn car_cover(id:&str,thumbs:&[Thumb])->String{\n    let p=track_file(id);\n    if p.is_file(){return format!(\"mha-local:{}\",p.file_name().unwrap_or_default().to_string_lossy())}\n    crate::model::pick_thumb(thumbs,256).map(|t|t.url.clone()).unwrap_or_default()\n}\n"
p.write_text(s)
p=root/"src/ui/mha_native.rs";s=p.read_text()
s=change(s,"        \"cover\":track.and_then(|t|crate::model::pick_thumb(&t.thumbs,256)).map(|t|t.url.as_str()).unwrap_or(\"\"),","        \"cover\":track.map(|t|crate::mha_art::car_cover(&t.id,&t.thumbs)).unwrap_or_default(),")
s=change(s,"    serde_json::json!({\"id\":t.id,\"title\":t.title,\"artist\":t.artist_line(),\"cover\":crate::model::pick_thumb(&t.thumbs,256).map(|t|t.url.as_str()).unwrap_or(\"\")})","    serde_json::json!({\"id\":t.id,\"title\":t.title,\"artist\":t.artist_line(),\"cover\":crate::mha_art::car_cover(&t.id,&t.thumbs)})")
s=change(s,"    ctx.data_mut(|d|d.insert_temp(id,(stamp,now)));\n    let lib=crate::mha_library::snapshot();\n    let mut lists=lib.lists;\n    if let Some(p)=super::mha_local::playlist(app,crate::mha_library::TOP){lists.insert(0,p);}\n    let groups:Vec<_>=lists.iter()","    static BUSY:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(false);\n    if BUSY.swap(true,std::sync::atomic::Ordering::AcqRel){return}\n    ctx.data_mut(|d|d.insert_temp(id,(stamp,now)));\n    let top=super::mha_local::playlist(app,crate::mha_library::TOP);\n    std::thread::spawn(move||{\n    let lib=crate::mha_library::snapshot();\n    let mut lists=lib.lists;\n    if let Some(p)=top{lists.insert(0,p);}\n    let groups:Vec<_>=lists.iter()")
s=change(s,"    if std::fs::write(&tmp,state.to_string()).is_ok(){let _=std::fs::rename(tmp,base.join(\"mha-car.json\"));}\n}","    if std::fs::write(&tmp,state.to_string()).is_ok(){let _=std::fs::rename(tmp,base.join(\"mha-car.json\"));}\n    BUSY.store(false,std::sync::atomic::Ordering::Release);\n    });\n}")
s=change(s,"bn.duration_since(at)>Duration::from_secs(15)","bn.duration_since(at)>Duration::from_secs(120)")
s=change(s,"\"cover\":crate::model::pick_thumb(&p.thumbs,256).map(|t|t.url.as_str()).unwrap_or(\"\")","\"cover\":p.tracks.first().map(|t|crate::mha_art::car_cover(&t.id,&t.thumbs)).unwrap_or_default()")
p.write_text(s)
p=root/"mha-native/MhaMediaService.java";s=p.read_text()
s=change(s,"        if(!url.startsWith(\"https://\"))return;","        if(!url.startsWith(\"https://\")&&!url.startsWith(\"mha-local:\"))return;")
s=change(s,"                URLConnection c=new URL(url).openConnection();c.setConnectTimeout(5000);c.setReadTimeout(5000);\n                try(InputStream in=c.getInputStream()){bm=BitmapFactory.decodeStream(in);}","                if(url.startsWith(\"mha-local:\")){String name=url.substring(10);if(name.matches(\"[0-9a-f]{64}[.]png\"))bm=BitmapFactory.decodeFile(new File(new File(getFilesDir(),\"mha-covers\"),name).getPath());}\n                else{URLConnection c=new URL(url).openConnection();c.setConnectTimeout(5000);c.setReadTimeout(5000);try(InputStream in=c.getInputStream()){bm=BitmapFactory.decodeStream(in);}}")
s=change(s,"        if(cover!=null)b.putBitmap(android.media.MediaMetadata.METADATA_KEY_ALBUM_ART,cover);","        if(cover!=null){b.putBitmap(android.media.MediaMetadata.METADATA_KEY_ALBUM_ART,cover);b.putBitmap(android.media.MediaMetadata.METADATA_KEY_ART,cover);b.putBitmap(android.media.MediaMetadata.METADATA_KEY_DISPLAY_ICON,cover);}")
s=change(s,"        if(change){track=s.optString(\"id\");loadCover(s.optString(\"cover\"));metadata();}","        if(change||!s.optString(\"cover\").equals(artUrl)){track=s.optString(\"id\");loadCover(s.optString(\"cover\"));metadata();}")
s=change(s,"        if(cover!=null&&cover.startsWith(\"https://\"))b.setIconUri(Uri.parse(cover));","        if(cover!=null&&cover.startsWith(\"mha-local:\")){String name=cover.substring(10);if(name.matches(\"[0-9a-f]{64}[.]png\")){BitmapFactory.Options options=new BitmapFactory.Options();options.inSampleSize=8;Bitmap bm=BitmapFactory.decodeFile(new File(new File(getFilesDir(),\"mha-covers\"),name).getPath(),options);if(bm!=null)b.setIconBitmap(bm);}}\n        else if(cover!=null&&cover.startsWith(\"https://\"))b.setIconUri(Uri.parse(cover));")
s=change(s,"        JSONObject data=read(new File(getFilesDir(),\"mha-car.json\"));","        int offset=0;if(parent.startsWith(\"page:\")){int colon=parent.indexOf(':',5);if(colon>5){try{offset=Math.max(0,Integer.parseInt(parent.substring(5,colon)));parent=parent.substring(colon+1);}catch(Exception ignored){}}}\n        JSONObject data=read(new File(getFilesDir(),\"mha-car.json\"));")
s=change(s,"                for(int i=0;i<groups.length();i++){JSONObject p=groups.optJSONObject(i);if(p!=null)out.add(item(p.optString(\"id\"),p.optString(\"title\"),\"\",p.optString(\"cover\"),true));}","                for(int i=offset;i<Math.min(groups.length(),offset+24);i++){JSONObject p=groups.optJSONObject(i);if(p!=null)out.add(item(p.optString(\"id\"),p.optString(\"title\"),\"\",p.optString(\"cover\"),true));}\n                if(offset+24<groups.length())out.add(item(\"page:\"+(offset+24)+\":\"+parent,\"Más listas\",\"\",\"\",true));")
s=change(s,"                    for(int i=0;i<Math.min(songs.length(),1000);i++){JSONObject t=songs.optJSONObject(i);if(t!=null)out.add(item(\"track:\"+parent+\"|\"+t.optString(\"id\"),t.optString(\"title\"),t.optString(\"artist\"),t.optString(\"cover\"),false));}","                    for(int i=offset;i<Math.min(songs.length(),offset+24);i++){JSONObject t=songs.optJSONObject(i);if(t!=null)out.add(item(\"track:\"+parent+\"|\"+t.optString(\"id\"),t.optString(\"title\"),t.optString(\"artist\"),t.optString(\"cover\"),false));}\n                    if(offset+24<songs.length())out.add(item(\"page:\"+(offset+24)+\":\"+parent,\"Más canciones\",\"\",\"\",true));")
p.write_text(s)


# Keep startup and background work bounded for large libraries.
p=root/"src/downloads.rs";s=p.read_text()
s=change(s,"pub fn mha_prepare_backup(){\n    let root=folder();\n    if mha_backup_path(&root).is_file(){scan_existing();}\n    else{mha_backup_mark(&root);}\n}","pub fn mha_prepare_backup(){\n    let root=folder();\n    // Only recover a backup on an empty index. Normal launches use the existing index.\n    // The explicit scan remains available after a folder move or external file changes.\n    if STATE.read().unwrap().index.is_empty()&&mha_backup_path(&root).is_file(){scan_existing();}\n    else{mha_backup_mark(&root);}\n}")
p.write_text(s)
p=root/"src/mha_library.rs";s=p.read_text()
s=change(s,"thumbs:crate::mha_art::track_thumbs(&t),source:None","thumbs:crate::mha_art::local_thumbs(&t),source:None")
s=change(s,"    state().lock().unwrap().lists.iter().map(|p|(p.id.clone(),p.title.clone(),if p.thumbs.is_empty(){p.tracks.first().map(crate::mha_art::track_thumbs).unwrap_or_default()}else{p.thumbs.clone()})).collect()","    state().lock().unwrap().lists.iter().map(|p|(p.id.clone(),p.title.clone(),p.tracks.iter().find(|t|crate::downloads::mha_index_has(&t.id)).map(crate::mha_art::local_thumbs).unwrap_or_default())).collect()")
s=change(s,"    !state().lock().unwrap().mha_discarded.contains(&t.id)||crate::downloads::mha_valid_track(t)","    !state().lock().unwrap().mha_discarded.contains(&t.id)||crate::downloads::mha_index_has(&t.id)")
s+="\n#[cfg(target_os=\"android\")]\npub fn recent_local(limit:usize)->Vec<Track>{\n    let h=history_state().lock().unwrap();\n    let mut seen=std::collections::HashSet::new();\n    h.iter().filter(|e|crate::downloads::mha_index_has(&e.track.id)&&seen.insert(e.track.id.as_str())).take(limit).map(|e|e.track.clone()).collect()\n}\n"
p.write_text(s)
p=root/"src/ui/pages.rs";s=p.read_text()
s=change(s,"    if let Some(top)=super::mha_local::playlist(app,crate::mha_library::TOP){cards.insert(0,(top.id,top.title,top.thumbs));}","    if let Some(top)=super::mha_local::playlist(app,crate::mha_library::TOP){let thumbs=top.tracks.iter().find(|t|crate::downloads::mha_index_has(&t.id)).map(crate::mha_art::local_thumbs).unwrap_or_default();cards.insert(0,(top.id,top.title,thumbs));}")
s=change(s,"    let recent:Vec<_>=crate::mha_library::history().into_iter().map(|e|e.track).filter(|t|crate::downloads::mha_index_has(&t.id)).take(12).collect();","    let recent=crate::mha_library::recent_local(12);")
s=change(s,"    let shown=if recent.is_empty(){tracks.iter().take(12).cloned().collect::<Vec<_>>()}else{recent};","    let mut shown=if recent.is_empty(){tracks.iter().take(12).cloned().collect::<Vec<_>>()}else{recent};\n    for t in &mut shown{t.thumbs=crate::mha_art::local_thumbs(t);}")
s=change(s,"    if app.offline {\n        mha_local_search(app,ui,q,now);return;\n    }","    if app.offline || (!app.loading && shown_results(&app.search,&app.scoped,q,app.scope_for(q)).is_none()) {\n        mha_local_search(app,ui,q,now);return;\n    }")
s=change(s,"    if response.clicked(){acts.push(Action::Open(Target::Playlist(id.to_owned())));}\n    response.on_hover_text(title);","    if response.clicked(){acts.push(Action::Open(Target::Playlist(id.to_owned())));}\n    response.context_menu(|ui|{if ui.button(\"Abrir\").clicked(){acts.push(Action::Open(Target::Playlist(id.to_owned())));ui.close();}if ui.button(\"Reproducir\").clicked(){acts.push(Action::PlayCollection(Target::Playlist(id.to_owned()),false));ui.close();}if ui.button(\"Aleatorio\").clicked(){acts.push(Action::PlayCollection(Target::Playlist(id.to_owned()),true));ui.close();}});\n    response.on_hover_text(title);")
p.write_text(s)
p=root/"src/backend.rs";s=p.read_text()
s=change(s,"            let mut covers_checked=false;\n            tokio::time::sleep(Duration::from_secs(45)).await;\n            loop{","            let mut covers_checked=false;\n            let mut last_scan:Option<((u64,usize),std::time::Instant)>=None;\n            tokio::time::sleep(Duration::from_secs(45)).await;\n            loop{\n                let stamp=(crate::downloads::looks(),crate::downloads::saves());\n                if last_scan.as_ref().is_some_and(|(s,at)|*s==stamp&&at.elapsed()<Duration::from_secs(180))&&mha_lyrics_progress().missing==0&&covers_checked{tokio::time::sleep(Duration::from_secs(30)).await;continue}\n                last_scan=Some((stamp,std::time::Instant::now()));")
s=change(s,"                tracks.retain(|t|crate::downloads::path(&t.id).is_some());","                // Index is the catalog; individual file existence is checked before work.")
s=change(s,"                    if crate::downloads::saved_lyrics(&t.id).is_some(){continue}\n                    if !crate::proxy::mha_online().await{break}","                    if crate::downloads::path(&t.id).is_none()||crate::downloads::saved_lyrics(&t.id).is_some(){continue}\n                    if !crate::proxy::mha_online().await{break}")
p.write_text(s)
p=root/"src/ui/mha_native.rs";s=p.read_text()
s=change(s,"    let track=app.playing_track().or_else(||app.current());","    let track=app.playing_track().or_else(||app.current());\n    if let Some(t)=track.filter(|t|crate::downloads::mha_index_has(&t.id)){let _=crate::mha_art::track_uri(ctx,&t.id);}")
p.write_text(s)
p=root/"src/mha_art.rs";s=p.read_text()
s=change(s,"            if let Some(bytes)=bytes{ctx.include_bytes(uri,bytes);let mut ready=READY.lock().unwrap();ready.push_back(k.clone());while ready.len()>96","            if let Some(bytes)=bytes{let bytes=image::load_from_memory(&bytes).ok().and_then(|im|{let mut out=std::io::Cursor::new(Vec::new());im.thumbnail(384,384).write_to(&mut out,image::ImageFormat::Png).ok()?;Some(out.into_inner())}).unwrap_or(bytes);ctx.include_bytes(uri,bytes);let mut ready=READY.lock().unwrap();ready.push_back(k.clone());while ready.len()>64")
p.write_text(s)


# Music Mha 0.4.6: original-style offline home, contextual unified search, foreground priority and route diagnostics.
p=root/"Cargo.toml";s=p.read_text()
s=change(s,"version = \"0.4.5\"","version = \"0.4.6\"")
p.write_text(s)
p=root/"src/ui/mod.rs";s=p.read_text()
s=change(s,"            Page::Search(q) => q.clone(),\n            _ => String::new(),","            Page::Search(q) => if cfg!(target_os=\"android\"){q.strip_prefix(\"mha-local-search:\").unwrap_or(q).to_owned()}else{q.clone()},\n            _ => String::new(),")
s=change(s,"        self.suggestions = Default::default();\n        self.suggest_sel = None;\n    }\n\n    /// Start the page transition","        self.suggestions = Default::default();\n        self.suggest_sel = None;\n        #[cfg(target_os=\"android\")]\n        {self.suggest_due=None;self.suggest_round+=1;}\n    }\n\n    /// Start the page transition")
s=change(s,"    fn refresh(&mut self) {","    fn refresh(&mut self) {\n        #[cfg(target_os=\"android\")]\n        if self.mha_local_search_scope(){self.page_loaded();return}")
s=change(s,"        let req = match &self.page.clone() {","        #[cfg(target_os=\"android\")]\n        if matches!(&self.page,Page::Search(q) if q.starts_with(\"mha-local-search:\")){self.loading=false;self.load_failed=false;return;}\n        let req = match &self.page.clone() {")
s=change(s,"    fn reset_search(&mut self) {","    #[cfg(target_os=\"android\")]\n    fn mha_local_search_scope(&self)->bool{\n        matches!(&self.page,Page::Library(_))||matches!(&self.page,Page::Playlist(id) if id.starts_with(\"mha:\"))||matches!(&self.page,Page::Search(q) if q.starts_with(\"mha-local-search:\"))\n    }\n    fn reset_search(&mut self) {")
p.write_text(s)
p=root/"src/ui/shell.rs";s=p.read_text()
s=change(s,"    let edit=ui.put(editrect,egui::TextEdit::singleline(&mut app.search_text).hint_text(crate::tr!(\"nav-search-music\")).desired_width(editrect.width()));","    let local=app.mha_local_search_scope();\n    let edit=ui.put(editrect,egui::TextEdit::singleline(&mut app.search_text).hint_text(if local{\"Busca en tu biblioteca\"}else{crate::tr!(\"nav-search-music\")}).desired_width(editrect.width()));")
s=change(s,"    if edit.changed() { app.suggest_sel=None; app.suggest_due=Some(ui.input(|i| i.time)+0.22); }","    if edit.changed() { app.suggest_sel=None; app.suggest_due=if local{None}else{Some(ui.input(|i| i.time)+0.30)}; }")
s=change(s,"            if let Some(link)=link::parse(&q) {app.actions.push(Action::OpenLink(link,false));}\n            else {app.actions.push(Action::Go(Page::Search(q)));}","            if local {app.actions.push(Action::Go(Page::Search(format!(\"mha-local-search:{q}\"))));}\n            else if let Some(link)=link::parse(&q) {app.actions.push(Action::OpenLink(link,false));}\n            else {app.actions.push(Action::Go(Page::Search(q)));}")
p.write_text(s)
p=root/"src/ui/responses.rs";s=p.read_text()
s=change(s,"        if self.suggest_due.is_some_and(|d| now >= d) {","        #[cfg(target_os=\"android\")]\n        if self.mha_local_search_scope(){self.suggest_due=None;}\n        if self.suggest_due.is_some_and(|d| now >= d) {")
s=change(s,"            Resp::Suggest { query, round, terms, mut hits } => {\n                if round == self.suggest_round","            Resp::Suggest { query, round, terms, mut hits } => {\n                #[cfg(target_os=\"android\")]\n                if self.mha_local_search_scope(){return;}\n                if round == self.suggest_round")
p.write_text(s)
p=root/"src/ui/pages.rs";s=p.read_text()
s=change(s,"    if app.offline || (!app.loading && shown_results(&app.search,&app.scoped,q,app.scope_for(q)).is_none()) {","    if let Some(local)=q.strip_prefix(\"mha-local-search:\") {mha_local_search(app,ui,local,now);return;}\n    #[cfg(target_os=\"android\")]\n    if app.offline || (!app.loading && shown_results(&app.search,&app.scoped,q,app.scope_for(q)).is_none()) {")
a=s.index("fn mha_library_query(ui:&mut Ui)->String{");b=s.index("\n#[cfg(target_os=\"android\")]\nfn mha_tiles",a+1);s=s[:a]+"fn mha_library_query(_ui:&mut Ui)->String{String::new()}\n"+s[b:]
a=s.index("fn mha_local_search(app:&mut App,ui:&mut Ui,q:&str,now:f64){");b=s.index("\n#[cfg(target_os=\"android\")]\nfn mha_download_grid",a+1);s=s[:a]+"fn mha_local_search(app:&mut App,ui:&mut Ui,q:&str,_now:f64){\n    page_title(ui,\"Resultados locales\");\n    let query=q.trim().to_lowercase();\n    if query.is_empty(){return}\n    let tracks=mha_tracks_cached(ui.ctx());\n    type SearchIndex=std::sync::Arc<Vec<String>>;\n    type Matches=std::sync::Arc<Vec<usize>>;\n    let stamp=(crate::downloads::looks(),crate::downloads::saves());\n    let idx_id=egui::Id::new(\"mha-search-index-v2\");\n    let indexed=match ui.ctx().data(|d|d.get_temp::<((u64,usize),SearchIndex)>(idx_id)){\n        Some((old,x)) if old==stamp=>x,\n        _=>{\n            let x:SearchIndex=std::sync::Arc::new(tracks.iter().map(|t|format!(\"{} {} {}\",t.title,t.artist_line(),t.album.as_ref().map(|a|a.name.as_str()).unwrap_or(\"\")).to_lowercase()).collect());\n            ui.ctx().data_mut(|d|d.insert_temp(idx_id,(stamp,x.clone())));x\n        }\n    };\n    let hit_id=egui::Id::new(\"mha-search-hits-v2\");\n    let hits=match ui.ctx().data(|d|d.get_temp::<((u64,usize),String,Matches)>(hit_id)){\n        Some((old,key,h)) if old==stamp&&key==query=>h,\n        _=>{\n            let h:Matches=std::sync::Arc::new(indexed.iter().enumerate().filter(|(_,s)|query.split_whitespace().all(|w|s.contains(w))).map(|(i,_)|i).collect());\n            ui.ctx().data_mut(|d|d.insert_temp(hit_id,(stamp,query.clone(),h.clone())));h\n        }\n    };\n    let mut lists=crate::mha_library::list_summaries();\n    if let Some(top)=super::mha_local::playlist(app,crate::mha_library::TOP){\n        let art=top.tracks.iter().find(|t|crate::downloads::mha_index_has(&t.id)).map(crate::mha_art::local_thumbs).unwrap_or_default();\n        lists.insert(0,(top.id,top.title,art));\n    }\n    lists.retain(|(_,title,_)|mha_match(title,&query));\n    if !lists.is_empty(){\n        ui.heading(\"Listas de reproducción\");\n        mha_tiles(ui,4,lists.len(),|ui,i,r|{let (id,title,thumbs)=&lists[i];mha_tile(ui,r,id,title,thumbs,false,&mut app.actions);});\n    }\n    for artist in [true,false]{\n        let groups=crate::mha_library::groups_cached(artist,ui.ctx());\n        let matching:Vec<_>=groups.iter().filter(|p|mha_match(&p.title,&query)).collect();\n        if !matching.is_empty(){\n            ui.heading(if artist{\"Artistas\"}else{\"Álbumes\"});\n            mha_tiles(ui,if artist{5}else{4},matching.len(),|ui,i,r|{let p=matching[i];mha_tile(ui,r,&p.id,&p.title,&p.thumbs,artist,&mut app.actions);});\n        }\n    }\n    ui.heading(format!(\"Canciones · {}\",hits.len()));\n    mha_tiles(ui,4,hits.len(),|ui,i,r|{\n        let Some(t)=tracks.get(hits[i])else{return};\n        let response=ui.interact(r,ui.scope_id().with((\"mha-search-song\",&t.id)),Sense::click());\n        let art=Rect::from_min_size(r.min,Vec2::splat(r.width()));\n        widgets::paint_cover(ui,art,&crate::mha_art::local_thumbs(t),7.0,1.0);\n        let pos=pos2(r.left(),art.bottom()+3.0);\n        let text=ui.painter().layout(t.title.chars().take(25).collect(),theme::regular(12.0),theme::text(),r.width());\n        ui.painter().with_clip_rect(Rect::from_min_max(pos,r.max)).galley(pos,text,theme::text());\n        if response.clicked(){app.actions.push(Action::Play(hits.iter().filter_map(|i|tracks.get(*i).cloned()).collect(),i));}\n        response.on_hover_text(&t.title);\n    });\n}\n"+s[b:]
s=change(s,"fn mha_home(app:&mut App,ui:&mut Ui,now:f64){\n    page_title(ui,\"Inicio\");\n    ui.label(\"Tu música sin conexión\");\n    let tracks=mha_tracks_cached(ui.ctx());\n    if tracks.is_empty(){ui.label(\"Descarga música desde Explorar para escucharla aquí.\");if ui.button(\"Explorar música\").clicked(){app.go(Page::Explore);}return}\n    let rows=Rows::new(app,now);\n    let recent=crate::mha_library::recent_local(12);\n    ui.heading(\"Escuchadas recientemente\");\n    let mut shown=if recent.is_empty(){tracks.iter().take(12).cloned().collect::<Vec<_>>()}else{recent};\n    for t in &mut shown{t.thumbs=crate::mha_art::local_thumbs(t);}\n    for (i,t) in shown.iter().enumerate(){let o=rows.opts(&app.liked,t,None,true);if track_row(ui,t,&o,&mut app.actions).clicked(){app.actions.push(Action::Play(shown.clone(),i));}}\n    ui.heading(\"Tus listas\");\n    mha_library_cards(app,ui);\n}","fn mha_home(app:&mut App,ui:&mut Ui,now:f64){\n    page_title(ui,\"Inicio\");\n    let tracks=mha_tracks_cached(ui.ctx());\n    if tracks.is_empty(){ui.label(\"Descarga música desde Explorar para escucharla aquí.\");if ui.button(\"Explorar música\").clicked(){app.go(Page::Explore);}return}\n    let artists=crate::mha_library::groups_cached(true,ui.ctx());\n    let albums=crate::mha_library::groups_cached(false,ui.ctx());\n    let id=egui::Id::new(\"mha-home-feed-v2\");\n    let seed_id=egui::Id::new(\"mha-home-seed\");\n    let seed=ui.ctx().data_mut(|d|{\n        if let Some(s)=d.get_temp::<u64>(seed_id){s}else{\n            let s=std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).unwrap_or_default().as_nanos() as u64;\n            d.insert_temp(seed_id,s);s\n        }\n    });\n    let stamp=(crate::downloads::looks(),crate::downloads::saves(),crate::mha_library::revision(),artists.len(),albums.len(),crate::unix_secs() as u64/600);\n    type Feed=std::sync::Arc<Vec<MhaHomeShelf>>;\n    let feed=match ui.ctx().data(|d|d.get_temp::<((u64,usize,u64,usize,usize,u64),Feed)>(id)){\n        Some((old,x)) if old==stamp=>x,\n        _=>{\n            let mut feed=Vec::new();\n            let local=|mut t:Track|{t.thumbs=crate::mha_art::local_thumbs(&t);t};\n            let recent:Vec<_>=crate::mha_library::recent_local(12).into_iter().map(local).collect();\n            if !recent.is_empty(){feed.push(MhaHomeShelf::Songs(\"mha-recent\",\"Escucha de nuevo\",recent));}\n            let top:Vec<_>=app.mobile_stats.top.iter().filter(|t|crate::downloads::mha_index_has(&t.id)).take(12).cloned().map(local).collect();\n            if !top.is_empty(){feed.push(MhaHomeShelf::Songs(\"mha-top\",\"Tus canciones más escuchadas\",top));}\n            let pick=mha_sample(tracks.len(),12,seed^stamp.5).into_iter().map(|i|local(tracks[i].clone())).collect();\n            feed.push(MhaHomeShelf::Songs(\"mha-picks\",\"Selección rápida\",pick));\n            let mix=mha_sample(tracks.len(),12,seed.rotate_left(17)^stamp.5).into_iter().map(|i|local(tracks[i].clone())).collect();\n            feed.push(MhaHomeShelf::Songs(\"mha-mix\",\"Redescubre tu música\",mix));\n            let recent_saved=crate::downloads::saved_since(0).1.into_iter().take(12).map(local).collect::<Vec<_>>();\n            if !recent_saved.is_empty(){feed.push(MhaHomeShelf::Songs(\"mha-new\",\"Descargas recientes\",recent_saved));}\n            for (is_artist,groups) in [(true,&artists),(false,&albums)]{\n                let cards=mha_sample(groups.len(),10,seed.rotate_left(if is_artist{7}else{13})^stamp.5).into_iter().map(|i|{\n                    let p=&groups[i];Card{title:p.title.clone(),subtitle:String::new(),thumbs:p.thumbs.clone(),target:Target::Playlist(p.id.clone()),round:is_artist,links:Vec::new()}\n                }).collect::<Vec<_>>();\n                if !cards.is_empty(){feed.push(MhaHomeShelf::Cards(if is_artist{\"mha-artists\"}else{\"mha-albums\"},if is_artist{\"Artistas de tu biblioteca\"}else{\"Álbumes para ti\"},cards));}\n            }\n            let mut lists=crate::mha_library::list_summaries();\n            if let Some(top)=super::mha_local::playlist(app,crate::mha_library::TOP){\n                let art=top.tracks.iter().find(|t|crate::downloads::mha_index_has(&t.id)).map(crate::mha_art::local_thumbs).unwrap_or_default();\n                lists.insert(0,(top.id,top.title,art));\n            }\n            let cards=mha_sample(lists.len(),12,seed.rotate_left(9)^stamp.5).into_iter().map(|i|{\n                let (id,title,thumbs)=&lists[i];Card{title:title.clone(),subtitle:String::new(),thumbs:thumbs.clone(),target:Target::Playlist(id.clone()),round:false,links:Vec::new()}\n            }).collect::<Vec<_>>();\n            if !cards.is_empty(){feed.push(MhaHomeShelf::Cards(\"mha-lists\",\"Tus listas de reproducción\",cards));}\n            let order=mha_sample(feed.len(),feed.len(),seed^stamp.5.rotate_left(11));\n            let v:Feed=std::sync::Arc::new(order.into_iter().map(|i|feed[i].clone()).collect());\n            ui.ctx().data_mut(|d|d.insert_temp(id,(stamp,v.clone())));v\n        }\n    };\n    let rows=Rows::new(app,now);\n    for shelf in feed.iter(){\n        match shelf{\n            MhaHomeShelf::Cards(id,title,cards)=>card_row(ui,id,title,cards,&mut app.actions),\n            MhaHomeShelf::Songs(id,title,tracks)=>mha_home_songs(ui,&rows,&app.liked,&mut app.actions,id,title,tracks),\n        }\n    }\n}\n#[cfg(target_os=\"android\")]\n#[derive(Clone)]\nenum MhaHomeShelf{\n    Songs(&'static str,&'static str,Vec<Track>),\n    Cards(&'static str,&'static str,Vec<Card>),\n}\n#[cfg(target_os=\"android\")]\nfn mha_sample(n:usize,count:usize,mut seed:u64)->Vec<usize>{\n    if n==0{return Vec::new()}\n    // Sample a bounded number, not the entire collection.\n    let mut picks=Vec::with_capacity(count.min(n));\n    seed|=1;\n    let mut tries=0;\n    while picks.len()<count.min(n)&&tries<count.saturating_mul(8).max(8){\n        seed^=seed<<13;seed^=seed>>7;seed^=seed<<17;\n        let i=(seed as usize)%n;if !picks.contains(&i){picks.push(i);}tries+=1;\n    }\n    for i in 0..n{if picks.len()>=count.min(n){break}if !picks.contains(&i){picks.push(i);}}\n    picks\n}\n#[cfg(target_os=\"android\")]\nfn mha_home_songs(ui:&mut Ui,rows:&Rows,liked:&HashSet<String>,acts:&mut Vec<Action>,id:&str,title:&str,tracks:&[Track]){\n    if tracks.is_empty(){return}\n    let g=arrive::group(ui,id);\n    let (l,r)=arrive::item(ui,g,0,10.0,|ui|shelf_header(ui,title,None,None,Some(shelf_arrows(ui,id,false))));\n    let nudge=r as i32-l as i32;\n    let width=(ui.available_width()*0.88).clamp(180.0,360.0);\n    let visible:Vec<_>=tracks.iter().filter(|t|rows.shows(t)).collect();\n    let mut picked=None;\n    h_scroll(ui,id,nudge,visible.len().div_ceil(4),width,16.0,|ui|{\n        ui.spacing_mut().item_spacing.x=16.0;\n        for (c,col) in visible.chunks(4).enumerate(){\n            ui.allocate_ui(vec2(width,240.0),|ui|{\n                ui.set_width(width);\n                ui.vertical(|ui|{for (i,t) in col.iter().enumerate(){\n                    let o=rows.opts(liked,t,None,false);\n                    if track_row(ui,t,&o,acts).clicked(){picked=Some(c*4+i);}\n                }});\n            });\n        }\n    });\n    if let Some(i)=picked{acts.push(Action::Play(visible.into_iter().cloned().collect(),i));}\n}")
p.write_text(s)
p=root/"src/ui/mha_native.rs";s=p.read_text()
s=change(s,"    let track=app.playing_track().or_else(||app.current());","    crate::backend::mha_foreground_audio(app.buffering);\n    let track=app.playing_track().or_else(||app.current());")
p.write_text(s)
p=root/"src/backend.rs";s=p.read_text()
s=change(s,"                for (i,t) in todo.into_iter().enumerate(){","                for (i,t) in todo.into_iter().enumerate(){\n                    while MHA_FOREGROUND_AUDIO.load(std::sync::atomic::Ordering::Relaxed){tokio::time::sleep(Duration::from_secs(2)).await;}")
s=change(s,"                    tokio::time::sleep(Duration::from_millis(300)).await;","                    tokio::time::sleep(Duration::from_millis(650)).await;")
s+="\n#[cfg(target_os=\"android\")]\nstatic MHA_FOREGROUND_AUDIO:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(false);\n#[cfg(target_os=\"android\")]\npub fn mha_foreground_audio(busy:bool){MHA_FOREGROUND_AUDIO.store(busy,std::sync::atomic::Ordering::Relaxed);}\n"
p.write_text(s)
p=root/"src/proxy.rs";s=p.read_text()
s=change(s,"    for cause in e.chain(){\n        if let Some(r)=cause.downcast_ref::<reqwest::Error>(){","    for cause in e.chain(){\n        if let Some(r)=cause.downcast_ref::<crate::innertube::Refused>(){\n            mha_note(\"playback_service_refused\",&s,&format!(\"op={operation} status={} reason={}\",mha_safe(&r.status,&s),mha_safe(&r.reason,&s)));return;\n        }\n        if let Some(r)=cause.downcast_ref::<reqwest::Error>(){")
s+="\n#[cfg(target_os=\"android\")]\npub fn mha_player_request(client:&str,version:&str,visitor_present:bool){\n    mha_note(\"player_request\",&active(),&format!(\"client={client} version={version} visitor_present={visitor_present} route={} tls=rustls/webpki\",mha_route_generation()));\n}\n#[cfg(target_os=\"android\")]\npub fn mha_player_http(status:u16,version:reqwest::Version,ms:u128){\n    mha_note(\"player_http\",&active(),&format!(\"status={status} protocol={version:?} elapsed_ms={ms} route={}\",mha_route_generation()));\n}\n"
p.write_text(s)
p=root/"src/innertube.rs";s=p.read_text()
s=change(s,"    let resp: Value = http\n        .post(\"https://www.youtube.com/youtubei/v1/player?prettyPrint=false\")","    #[cfg(target_os=\"android\")]\n    crate::proxy::mha_player_request(client.name,client.version,!visitor_data.is_empty());\n    let start=std::time::Instant::now();\n    let response = http\n        .post(\"https://www.youtube.com/youtubei/v1/player?prettyPrint=false\")")
s=change(s,"        .json(&body)\n        .send()\n        .await?\n        .error_for_status()?\n        .json()\n        .await?;\n\n    let status = &resp[\"playabilityStatus\"];","        .json(&body)\n        .send()\n        .await?;\n    #[cfg(target_os=\"android\")]\n    crate::proxy::mha_player_http(response.status().as_u16(),response.version(),start.elapsed().as_millis());\n    let resp:Value=response.error_for_status()?.json().await?;\n\n    let status = &resp[\"playabilityStatus\"];")
p.write_text(s)
p=root/"src/ui/pages.rs";s=p.read_text()
s=change(s,"Conexión correcta con YouTube Music. Tiempo de respuesta: {} ms.","Conexión al catálogo de YouTube Music correcta: {} ms. La reproducción se valida por separado y puede requerir autenticación.")
p.write_text(s)


# Music Mha 0.4.7: portable offline library, persistent lyrics index, visual collection-first home.
p=root/"Cargo.toml";s=p.read_text()
s=change(s,"version = \"0.4.6\"","version = \"0.4.7\"")
s=change(s,"android_logger = \"0.15\"","android_logger = \"0.15\"\nrusqlite = { version = \"0.32.1\", features = [\"bundled\"] }")
p.write_text(s)
p=root/"src/main.rs";s=p.read_text()
s=change(s,"mod mha_art;","mod mha_art;\n#[cfg(target_os=\"android\")]\nmod mha_portable;")
p.write_text(s)
(root/"src/mha_portable.rs").write_text("\nuse std::{path::{Path,PathBuf},collections::HashMap,sync::{Mutex,atomic::{AtomicBool,Ordering}}};\nuse rusqlite::{Connection,params};\nstatic MIGRATION:AtomicBool=AtomicBool::new(false);\nstatic WRITES:Mutex<()>=Mutex::new(());\npub fn root()->PathBuf{crate::downloads::folder().join(\".music-mha\")}\npub fn busy()->bool{MIGRATION.load(Ordering::Acquire)}\nfn marker()->PathBuf{crate::data_dir().join(\"mha-portable-root.txt\")}\npub fn atomic(path:&Path,bytes:&[u8])->std::io::Result<()>{\n    let _one=WRITES.lock().unwrap_or_else(|e|e.into_inner());\n    if let Some(dir)=path.parent(){std::fs::create_dir_all(dir)?;}\n    let tmp=path.with_extension(\"mha-tmp\");\n    std::fs::write(&tmp,bytes)?;\n    std::fs::rename(tmp,path)\n}\nfn connect_at(dir:&Path)->anyhow::Result<Connection>{\n    std::fs::create_dir_all(dir)?;\n    let c=Connection::open(dir.join(\"biblioteca.sqlite\"))?;\n    c.busy_timeout(std::time::Duration::from_secs(3))?;\n    c.execute_batch(\"PRAGMA journal_mode=DELETE; PRAGMA synchronous=FULL; CREATE TABLE IF NOT EXISTS library_snapshot (id INTEGER PRIMARY KEY CHECK(id=1), data BLOB NOT NULL); CREATE TABLE IF NOT EXISTS lyrics_state (id TEXT PRIMARY KEY, status INTEGER NOT NULL DEFAULT 0, attempts INTEGER NOT NULL DEFAULT 0);\")?;\n    Ok(c)\n}\npub fn save_snapshot(dir:&Path,bytes:&[u8]){\n    if let Ok(c)=connect_at(&dir.join(\".music-mha\")){\n        if let Err(e)=c.execute(\"INSERT INTO library_snapshot(id,data) VALUES(1,?1) ON CONFLICT(id) DO UPDATE SET data=excluded.data WHERE data<>excluded.data\",params![bytes]){\n            crate::mha_diag::event(\"portable_db_error\",&format!(\"snapshot {e}\"));\n        }\n    }\n}\npub fn read_snapshot(dir:&Path)->Option<Vec<u8>>{\n    let p=dir.join(\".music-mha\");\n    if !p.join(\"biblioteca.sqlite\").is_file(){return None}\n    let c=connect_at(&p).ok()?;\n    c.query_row(\"SELECT data FROM library_snapshot WHERE id=1\",[],|r|r.get(0)).ok()\n}\npub fn lyrics_index()->HashMap<String,(u8,u8)>{\n    let Ok(c)=connect_at(&root())else{return HashMap::new()};\n    let Ok(mut stmt)=c.prepare(\"SELECT id,status,attempts FROM lyrics_state\")else{return HashMap::new()};\n    let Ok(rows)=stmt.query_map([],|r|Ok((r.get::<_,String>(0)?,(r.get::<_,u8>(1)?,r.get::<_,u8>(2)?))))else{return HashMap::new()};\n    rows.filter_map(Result::ok).collect()\n}\npub fn update_lyrics(rows:&[(String,u8,u8)]){\n    if rows.is_empty(){return}\n    let Ok(mut c)=connect_at(&root())else{return};\n    let result=(||->rusqlite::Result<()>{\n        let tx=c.transaction()?;\n        {\n            let mut st=tx.prepare(\"INSERT INTO lyrics_state(id,status,attempts) VALUES(?1,?2,?3) ON CONFLICT(id) DO UPDATE SET status=excluded.status, attempts=max(lyrics_state.attempts,excluded.attempts)\")?;\n            for (id,status,attempts) in rows{st.execute(params![id,status,attempts])?;}\n        }\n        tx.commit()\n    })();\n    if let Err(e)=result{crate::mha_diag::event(\"portable_db_error\",&format!(\"lyrics {e}\"));}\n}\npub fn read_attempts()->HashMap<String,u8>{\n    let mut out=HashMap::new();\n    for p in [crate::data_dir().join(\"mha-lyrics-attempts.json\"),root().join(\"mha-lyrics-attempts.json\")]{\n        if let Some(m)=std::fs::read(p).ok().and_then(|b|serde_json::from_slice::<HashMap<String,u8>>(&b).ok()){\n            for (id,n) in m{let old=out.entry(id).or_insert(0u8);*old=(*old).max(n.min(2));}\n        }\n    }\n    for (id,(_,n)) in lyrics_index(){let old=out.entry(id).or_insert(0);*old=(*old).max(n.min(2));}\n    out\n}\npub fn save_attempts(m:&HashMap<String,u8>){\n    if let Ok(b)=serde_json::to_vec(m){\n        if atomic(&root().join(\"mha-lyrics-attempts.json\"),&b).is_err(){\n            let _=atomic(&crate::data_dir().join(\"mha-lyrics-attempts.json\"),&b);\n        }\n    }\n}\nfn copy_dir(from:&Path,to:&Path)->(usize,usize){\n    if from==to||!from.is_dir(){return (0,0)}\n    let Ok(entries)=std::fs::read_dir(from)else{return (0,1)};\n    let(mut copied,mut errors)=(0,0);\n    for entry in entries.flatten(){\n        let Ok(kind)=entry.file_type()else{errors+=1;continue};\n        if !kind.is_file(){continue}\n        let name=entry.file_name();let dest=to.join(&name);\n        if dest.exists(){continue}\n        match std::fs::read(entry.path()){\n            Ok(bytes) if !bytes.is_empty()=>{\n                // A concurrent downloader can create the destination; never overwrite it.\n                let _one=WRITES.lock().unwrap_or_else(|e|e.into_inner());\n                if dest.exists(){continue}\n                let tmp=dest.with_extension(\"migration-tmp\");\n                let result=std::fs::create_dir_all(to).and_then(|_|std::fs::write(&tmp,&bytes)).and_then(|_|{\n                    if std::fs::read(&tmp)?!=bytes{return Err(std::io::Error::other(\"verification failed\"))}\n                    std::fs::rename(&tmp,&dest)\n                });\n                if result.is_ok(){copied+=1}else{errors+=1;let _=std::fs::remove_file(tmp);}\n            }\n            _=>errors+=1\n        }\n    }\n    (copied,errors)\n}\npub fn start(){\n    if MIGRATION.swap(true,Ordering::AcqRel){return}\n    std::thread::spawn(||{\n        let target=root();let previous=std::fs::read_to_string(marker()).ok().map(PathBuf::from);\n        let data=crate::data_dir();\n        let result=(||->anyhow::Result<()>{\n            std::fs::create_dir_all(&target)?;\n            let _db=connect_at(&target)?;\n            atomic(&marker(),target.to_string_lossy().as_bytes())?;\n            let done=target.join(\"migration-v1.complete\");\n            if !done.is_file()||previous.as_ref().is_some_and(|p|p!=&target){\n                let mut copied=0;let mut errors=0;\n                let (n,e)=copy_dir(&data.join(\"lyrics\"),&target.join(\"lyrics\"));copied+=n;errors+=e;\n                let (n,e)=copy_dir(&data.join(\"mha-covers\"),&target.join(\"covers\"));copied+=n;errors+=e;\n                if let Some(old)=previous.filter(|p|p!=&target){\n                    for name in [\"lyrics\",\"covers\"]{let(n,e)=copy_dir(&old.join(name),&target.join(name));copied+=n;errors+=e;}\n                    if let Some(m)=std::fs::read(old.join(\"mha-lyrics-attempts.json\")).ok().and_then(|b|serde_json::from_slice::<HashMap<String,u8>>(&b).ok()){\n                        let mut merged=read_attempts();for(id,n)in m{let v=merged.entry(id).or_default();*v=(*v).max(n);}save_attempts(&merged);\n                    }\n                }\n                save_attempts(&read_attempts());\n                crate::mha_diag::event(\"portable_migration\",&format!(\"copied={copied} errors={errors} originals_preserved=true\"));\n                if errors==0{atomic(&done,b\"1\")?;}\n            }\n            Ok(())\n        })();\n        if let Err(e)=result{crate::mha_diag::event(\"portable_storage_error\",&format!(\"{e:#}\"));}\n        MIGRATION.store(false,Ordering::Release);\n        if root()!=target{start();}\n    });\n}\n")
p=root/"src/downloads.rs";s=p.read_text()
s=change(s,"pub fn set_folder(folder: PathBuf) {\n    STATE.write().unwrap().folder = folder;\n}","pub fn set_folder(folder: PathBuf) {\n    STATE.write().unwrap().folder = folder;\n    #[cfg(target_os=\"android\")]\n    {mha_backup_mark(&self::folder());crate::mha_portable::start();}\n}")
s=change(s,"        unfragment_all(paths);","        #[cfg(not(target_os=\"android\"))]\n        unfragment_all(paths);\n        #[cfg(target_os=\"android\")]\n        let _=paths;")
s=change(s,"    let dir = STATE.read().unwrap().file.parent()?.join(\"lyrics\");","    #[cfg(target_os=\"android\")]\n    let dir=crate::mha_portable::root().join(\"lyrics\");\n    #[cfg(not(target_os=\"android\"))]\n    let dir = STATE.read().unwrap().file.parent()?.join(\"lyrics\");")
s=change(s,"    let set: LyricsSet = serde_json::from_slice(&std::fs::read(lyrics_file(video_id)?).ok()?).ok()?;","    let primary=lyrics_file(video_id)?;\n    #[cfg(target_os=\"android\")]\n    let set:LyricsSet=std::fs::read(&primary).ok().and_then(|b|serde_json::from_slice::<LyricsSet>(&b).ok()).filter(|s|!s.sources.is_empty()).or_else(||{let name=primary.file_name()?;std::fs::read(crate::data_dir().join(\"lyrics\").join(name)).ok().and_then(|b|serde_json::from_slice(&b).ok())})?;\n    #[cfg(not(target_os=\"android\"))]\n    let set: LyricsSet = serde_json::from_slice(&std::fs::read(primary).ok()?).ok()?;")
s=change(s,"    let saved = file.parent().map(std::fs::create_dir_all).transpose().and_then(|_| std::fs::write(&file, serde_json::to_vec(set).unwrap_or_default()));","    #[cfg(target_os=\"android\")]\n    let saved={let Ok(bytes)=serde_json::to_vec(set)else{return};crate::mha_portable::atomic(&file,&bytes).or_else(|_|crate::mha_portable::atomic(&crate::data_dir().join(\"lyrics\").join(file.file_name().unwrap_or_default()),&bytes))};\n    #[cfg(not(target_os=\"android\"))]\n    let saved = file.parent().map(std::fs::create_dir_all).transpose().and_then(|_| std::fs::write(&file, serde_json::to_vec(set).unwrap_or_default()));")
s=change(s,"    tag_lyrics(&audio, video_id, set);\n}","    #[cfg(not(target_os=\"android\"))]\n    tag_lyrics(&audio, video_id, set);\n    #[cfg(target_os=\"android\")]\n    let _=audio;\n}")
s=change(s,"fn retag(video_id: &str) {\n    if let (Some(audio), Some(set))","fn retag(video_id: &str) {\n    if cfg!(target_os=\"android\"){return}\n    if let (Some(audio), Some(set))")
s=change(s,"    if std::fs::read(&path).ok().as_deref()==Some(bytes.as_slice()){return}","    crate::mha_portable::save_snapshot(&root,&bytes);\n    if std::fs::read(&path).ok().as_deref()==Some(bytes.as_slice()){return}")
s=change(s,"    let Ok(bytes)=std::fs::read(&path)else{return};\n    let Ok(v)=serde_json::from_slice::<serde_json::Value>(&bytes)","    let Some(bytes)=std::fs::read(&path).ok().filter(|b|serde_json::from_slice::<serde_json::Value>(b).is_ok()).or_else(||crate::mha_portable::read_snapshot(root))else{return};\n    let Ok(v)=serde_json::from_slice::<serde_json::Value>(&bytes)")
s=change(s,"    if STATE.read().unwrap().index.is_empty()&&mha_backup_path(&root).is_file(){scan_existing();}","    crate::mha_portable::start();\n    if STATE.read().unwrap().index.is_empty()&&(mha_backup_path(&root).is_file()||root.join(\".music-mha/biblioteca.sqlite\").is_file()){scan_existing();}")
s=change(s,"                    if kind.is_dir(){stack.push(p);}","                    if kind.is_dir(){if entry.file_name()!=\".music-mha\"{stack.push(p);}}")
s+="\n#[cfg(target_os=\"android\")]\npub fn mha_has_lyrics(id:&str)->bool{\n    let Some(p)=lyrics_file(id)else{return false};\n    p.is_file()||p.file_name().is_some_and(|name|crate::data_dir().join(\"lyrics\").join(name).is_file())\n}\n"
p.write_text(s)
p=root/"src/mha_art.rs";s=p.read_text()
s=change(s,"fn dir()->PathBuf{crate::data_dir().join(\"mha-covers\")}\nfn file(s:&str)->PathBuf{dir().join(format!(\"{}.png\",key(s)))}","fn dir()->PathBuf{#[cfg(target_os=\"android\")]{crate::mha_portable::root().join(\"covers\")}#[cfg(not(target_os=\"android\"))]{crate::data_dir().join(\"mha-covers\")}}\nfn private_file(s:&str)->PathBuf{crate::data_dir().join(\"mha-covers\").join(format!(\"{}.png\",key(s)))}\nfn file(s:&str)->PathBuf{let p=dir().join(format!(\"{}.png\",key(s)));if p.is_file(){p}else{let old=private_file(s);if old.is_file(){old}else{p}}}")
s=change(s,"        let p=file(&k);let tmp=p.with_extension(\"part\");\n        if std::fs::write(&tmp,out.get_ref()).is_ok()&&std::fs::rename(tmp,p).is_ok(){MISS.lock().unwrap().remove(&k);}","        let p=dir().join(format!(\"{}.png\",key(&k)));\n        #[cfg(target_os=\"android\")]\n        if crate::mha_portable::atomic(&p,out.get_ref()).or_else(|_|crate::mha_portable::atomic(&private_file(&k),out.get_ref())).is_ok(){MISS.lock().unwrap().remove(&k);}\n        #[cfg(not(target_os=\"android\"))]\n        {let tmp=p.with_extension(\"part\");if std::fs::write(&tmp,out.get_ref()).is_ok()&&std::fs::rename(tmp,p).is_ok(){MISS.lock().unwrap().remove(&k);}}")
p.write_text(s)
p=root/"mha-native/MhaMediaService.java";s=p.read_text()
s=s.replace("new File(new File(getFilesDir(),\"mha-covers\"),name).getPath()","portableCover(name).getPath()")
s=change(s,"    private void loadCover(String url){","    private File portableCover(String name){\n        File legacy=new File(new File(getFilesDir(),\"mha-covers\"),name);\n        try{File marker=new File(getFilesDir(),\"mha-portable-root.txt\");if(marker.isFile()&&marker.length()<4096){byte[] bytes=new byte[(int)marker.length()];try(java.io.DataInputStream in=new java.io.DataInputStream(new java.io.FileInputStream(marker))){in.readFully(bytes);}File p=new File(new File(new String(bytes,java.nio.charset.StandardCharsets.UTF_8),\"covers\"),name);if(p.isFile())return p;}}catch(Exception ignored){}\n        return legacy;\n    }\n    private void loadCover(String url){")
p.write_text(s)
p=root/"src/backend.rs";s=p.read_text()
a=s.index("fn mha_lyrics_attempts_path()->std::path::PathBuf{");b=s.index("\n#[cfg(target_os=\"android\")]\nimpl Backend{",a+1);s=s[:a]+"fn mha_lyrics_save_attempts(m:&std::collections::HashMap<String,u8>){crate::mha_portable::save_attempts(m);}\n"+s[b:]
s=change(s,"            let mut attempts:std::collections::HashMap<String,u8>=std::fs::read(mha_lyrics_attempts_path()).ok().and_then(|b|serde_json::from_slice(&b).ok()).unwrap_or_default();","            let mut attempts=crate::mha_portable::read_attempts();")
s=change(s,"            let mut last_scan:Option<((u64,usize),std::time::Instant)>=None;","            let mut last_scan:Option<((u64,usize),std::time::Instant)>=None;\n            let mut current_root=crate::mha_portable::root();")
s=change(s,"                let stamp=(crate::downloads::looks(),crate::downloads::saves());\n                if last_scan","                if crate::mha_portable::busy()||crate::downloads::scanning(){tokio::time::sleep(Duration::from_secs(2)).await;continue}\n                if crate::mha_portable::root()!=current_root{current_root=crate::mha_portable::root();attempts=crate::mha_portable::read_attempts();last_scan=None;covers_checked=false;}\n                let stamp=(crate::downloads::looks(),crate::downloads::saves());\n                if last_scan")
s=change(s,"                let mut todo=Vec::new();\n                for t in tracks{","                let mut todo=Vec::new();\n                let indexed=crate::mha_portable::lyrics_index();let mut updates=Vec::new();\n                for t in tracks{")
s=change(s,"                    if let Some(set)=crate::downloads::saved_lyrics(&t.id){\n                        if set.sources.iter().any(|l|l.lines.iter().any(|line|line.start>0)){v.synced+=1;}else{v.plain+=1;}\n                    }else if t.id.starts_with(\"mha-file:\")","                    let previous=indexed.get(&t.id).copied().unwrap_or_default();\n                    let status=if previous.0>0&&crate::downloads::mha_has_lyrics(&t.id){previous.0}else if let Some(set)=crate::downloads::saved_lyrics(&t.id){if set.sources.iter().any(|l|l.lines.iter().any(|line|line.start>0)){2}else{1}}else{0};\n                    let count=attempts.get(&t.id).copied().unwrap_or(0);\n                    if previous!=(status,count){updates.push((t.id.clone(),status,count));}\n                    if status==2{v.synced+=1;}else if status==1{v.plain+=1;}else if t.id.starts_with(\"mha-file:\")")
s=change(s,"                v.missing=todo.len();v.done=v.synced+v.plain+v.exhausted+v.unidentified;","                crate::mha_portable::update_lyrics(&updates);\n                v.missing=todo.len();v.done=v.synced+v.plain+v.exhausted+v.unidentified;")
a=s.index("                let n=todo.len();\n                for (i,t) in todo.into_iter().enumerate(){");b=s.index("                v.active=0;v.pending=0;mha_lyrics_publish(v);this.wake();",a+1);s=s[:a]+"                let n=todo.len();let mut cursor=0;\n                while cursor<n{\n                    while MHA_FOREGROUND_AUDIO.load(std::sync::atomic::Ordering::Relaxed){tokio::time::sleep(Duration::from_secs(2)).await;}\n                    if crate::mha_portable::root()!=current_root||!crate::proxy::mha_online().await{break}\n                    let limit=if MHA_FOREGROUND_AUDIO.load(std::sync::atomic::Ordering::Relaxed){1}else{3};\n                    let next=(cursor+limit).min(n);\n                    let batch:Vec<_>=todo[cursor..next].iter().filter(|t|crate::downloads::path(&t.id).is_some()&&!crate::downloads::mha_has_lyrics(&t.id)).cloned().collect();\n                    cursor=next;\n                    if batch.is_empty(){continue}\n                    v.active=batch.len();v.pending=n.saturating_sub(cursor);mha_lyrics_publish(v.clone());this.wake();\n                    let results=futures_util::future::join_all(batch.into_iter().map(|t|{let b=this.clone();async move{\n                        let result=tokio::time::timeout(Duration::from_secs(65),b.fetch_lyrics(&t)).await.unwrap_or_default();\n                        (t,result)\n                    }})).await;\n                    if crate::mha_portable::root()!=current_root{break}\n                    let online=if results.iter().any(|(_,s)|s.sources.is_empty()){crate::proxy::mha_online().await}else{true};\n                    let mut updates=Vec::new();let mut changed=false;\n                    for (t,set) in results{\n                        if !set.sources.is_empty(){\n                            let id=t.id.clone();let synced=set.sources.iter().any(|l|l.lines.iter().any(|line|line.start>0));\n                            let _=tokio::task::spawn_blocking(move||crate::downloads::save_lyrics(&id,&set)).await;\n                            if crate::downloads::mha_has_lyrics(&t.id){\n                                if synced{v.synced+=1;}else{v.plain+=1;}\n                                v.missing=v.missing.saturating_sub(1);v.done+=1;\n                                updates.push((t.id.clone(),if synced{2}else{1},attempts.get(&t.id).copied().unwrap_or(0)));\n                                crate::mha_diag::event(\"lyrics_saved\",&format!(\"id={} synced={synced}\",t.id));\n                            }else{crate::mha_diag::event(\"lyrics_storage_error\",&format!(\"id={}\",t.id));}\n                        }else if online{\n                            let a=attempts.entry(t.id.clone()).or_default();*a=(*a+1).min(2);let count=*a;\n                            changed=true;updates.push((t.id.clone(),0,count));\n                            crate::mha_diag::event(\"lyrics_attempt\",&format!(\"id={} attempt={count} result=empty_or_timeout\",t.id));\n                            if count>=2{v.exhausted+=1;v.missing=v.missing.saturating_sub(1);v.done+=1;}\n                        }\n                    }\n                    if changed{mha_lyrics_save_attempts(&attempts);}\n                    crate::mha_portable::update_lyrics(&updates);\n                    v.active=0;mha_lyrics_publish(v.clone());this.wake();\n                    if !online{break}\n                    tokio::time::sleep(Duration::from_millis(650)).await;\n                }\n"+s[b:]
p.write_text(s)
p=root/"src/ui/mha_local.rs";s=p.read_text()
s=change(s,"pub(super) fn playlist(app:&App,id:&str)->Option<Playlist>{","pub(super) fn playlist(app:&App,id:&str)->Option<Playlist>{\n    if let Some(kind)=id.strip_prefix(\"mha:mix:\"){\n        let (title,mut tracks)=match kind{\n            \"top\"=>(\"Tus más escuchadas\".to_owned(),app.mobile_stats.top.iter().filter(|t|crate::downloads::mha_index_has(&t.id)).cloned().collect::<Vec<_>>()),\n            \"recent\"=>(\"Escucha de nuevo\".to_owned(),local::recent_local(100)),\n            _=>{let seed=kind.parse::<u64>().ok()?;let mut all=crate::downloads::mha_indexed();all.sort_unstable_by(|a,b|a.id.cmp(&b.id));let picks=super::pages::mha_sample(all.len(),50,seed);(\"Mezcla de tu biblioteca\".to_owned(),picks.into_iter().map(|i|all[i].clone()).collect())}\n        };\n        for t in &mut tracks{t.thumbs=crate::mha_art::local_thumbs(t);}\n        let thumbs=tracks.first().map(|t|t.thumbs.clone()).unwrap_or_default();\n        return Some(Playlist{id:id.to_owned(),title,tracks,thumbs,source:None});\n    }")
p.write_text(s)
p=root/"src/ui/pages.rs";s=p.read_text()
s=change(s,"fn mha_sample(n:usize,count:usize,mut seed:u64)->Vec<usize>{","pub(super) fn mha_sample(n:usize,count:usize,mut seed:u64)->Vec<usize>{")
a=s.index("            let recent:Vec<_>=crate::mha_library::recent_local(12).into_iter().map(local).collect();");b=s.index("            for (is_artist,groups) in [(true,&artists),(false,&albums)]{",a+1);s=s[:a]+"            let recent:Vec<_>=crate::mha_library::recent_local(12).into_iter().map(local).collect();\n            let top:Vec<_>=app.mobile_stats.top.iter().filter(|t|crate::downloads::mha_index_has(&t.id)).take(12).cloned().map(local).collect();\n            let mut mixes=Vec::new();\n            for (key,title,items) in [(\"recent\",\"Escucha de nuevo\",&recent),(\"top\",\"Tus más escuchadas\",&top)]{\n                if let Some(t)=items.first(){mixes.push(Card{title:title.into(),subtitle:\"Mezcla local\".into(),thumbs:crate::mha_art::local_thumbs(t),target:Target::Playlist(format!(\"mha:mix:{key}\")),round:false,links:Vec::new()});}\n            }\n            for (i,title) in [\"Redescubre tu música\",\"Mezcla para ti\",\"Selección variada\",\"De tu colección\"].iter().enumerate(){\n                let mixseed=seed.rotate_left((i*11+3) as u32)^stamp.5;\n                if let Some(index)=mha_sample(tracks.len(),1,mixseed).first(){\n                    mixes.push(Card{title:(*title).into(),subtitle:\"50 canciones locales\".into(),thumbs:crate::mha_art::local_thumbs(&tracks[*index]),target:Target::Playlist(format!(\"mha:mix:{mixseed}\")),round:false,links:Vec::new()});\n                }\n            }\n            if !mixes.is_empty(){feed.push(MhaHomeShelf::Cards(\"mha-mixes\",\"Mezclas para ti\",mixes));}\n"+s[b:]
s=change(s,"            let cards=mha_sample(lists.len(),12,seed.rotate_left(9)^stamp.5).into_iter().map(|i|{","            lists.retain(|(_,_,art)|!art.is_empty());\n            let cards=mha_sample(lists.len(),12,seed.rotate_left(9)^stamp.5).into_iter().map(|i|{")
s=change(s,"            let order=mha_sample(feed.len(),feed.len(),seed^stamp.5.rotate_left(11));","            let albums_more=mha_sample(albums.len(),12,seed.rotate_left(23)^stamp.5).into_iter().map(|i|{let p=&albums[i];Card{title:p.title.clone(),subtitle:String::new(),thumbs:p.thumbs.clone(),target:Target::Playlist(p.id.clone()),round:false,links:Vec::new()}}).collect::<Vec<_>>();\n            if !albums_more.is_empty(){feed.push(MhaHomeShelf::Cards(\"mha-albums-more\",\"Redescubre tus álbumes\",albums_more));}\n            let order=mha_sample(feed.len(),feed.len(),seed^stamp.5.rotate_left(11));")
s=change(s,"            ui.add_space(8.0);ui.heading(\"Biblioteca offline\");","            ui.add_space(8.0);ui.heading(\"Biblioteca offline\");\n            ui.add(egui::Label::new(format!(\"Datos portátiles: {}\",crate::mha_portable::root().display())).wrap());\n            ui.add(egui::Label::new(\"Conserva esta carpeta junto con los audios. La migración conserva los archivos originales y no requiere Internet.\").wrap());\n            if crate::mha_portable::busy(){ui.label(\"Migrando letras y portadas guardadas…\");}")
p.write_text(s)
p=root/"mha-native/MhaActivity.java";s=p.read_text()
s=change(s,"        file(\"mha-lyrics-state.json\").delete();\n        file(\"mha-network-state.txt\").delete();","        file(\"mha-network-state.txt\").delete();")
p.write_text(s)
p=root/"mha-native/MhaDownloadService.java";s=p.read_text()
s=change(s,"        boolean paused=s.optBoolean(\"paused\");","        boolean paused=s.optBoolean(\"paused\");\n        boolean onlyLyrics=active+pending==0&&s.optInt(\"lyrics_active\")>0;\n        int lt=s.optInt(\"lyrics_total\"),ld=s.optInt(\"lyrics_done\");")
s=s.replace(".setContentTitle((done?",".setContentTitle(onlyLyrics?\"Music Mha · Letras · \"+ld+\"/\"+lt:(done?")
s=change(s,"            .setProgress(Math.max(1,total),Math.min(total,Math.max(0,finished-failed)),total==0&&!done)","            .setProgress(Math.max(1,onlyLyrics?lt:total),onlyLyrics?Math.min(lt,ld):Math.min(total,Math.max(0,finished-failed)),!onlyLyrics&&total==0&&!done)")
s=change(s,"        if(!done){\n            String action=paused?","        if(!done&&!onlyLyrics){\n            String action=paused?")
p.write_text(s)


# Music Mha 0.4.8: collection artwork identity, scan progress, correct favorite routing and recommendations.
p=root/"Cargo.toml";s=p.read_text()
s=change(s,"version = \"0.4.7\"","version = \"0.4.8\"")
p.write_text(s)
p=root/"src/mha_art.rs";s=p.read_text()
s=change(s,"    let k=base.strip_prefix(\"mha-track:\").map(|id|format!(\"track:{id}\")).unwrap_or_else(||base.to_owned());","    let k=if let Some(id)=base.strip_prefix(\"mha-collection:\"){collection_key(id)}else{base.strip_prefix(\"mha-track:\").map(|id|format!(\"track:{id}\")).unwrap_or_else(||base.to_owned())};")
s=change(s,"            let mut bytes=std::fs::read(file(&k)).ok();","            let mut bytes=std::fs::read(file(&k)).ok();\n            if bytes.is_none(){if let Some(id)=k.strip_prefix(\"mosaic:\"){ensure_mosaic(id);bytes=std::fs::read(file(&k)).ok();}}")
s+="\n#[derive(Clone,Default)]\nstruct CollectionArt{original:Vec<Thumb>,tracks:Vec<String>}\nstatic COLLECTION_ART:LazyLock<Mutex<HashMap<String,CollectionArt>>>=LazyLock::new(||Mutex::new(HashMap::new()));\npub fn collection_thumbs(id:&str,original:&[Thumb],tracks:&[Track])->Vec<Thumb>{\n    // Source-less local playlists had historically stored the first track's URL as artwork.\n    // A remote collection's explicitly stored source is retained unless it is a track URL.\n    let original:Vec<_>=original.iter().filter(|t|t.url.starts_with(\"https://\")||t.url.starts_with(\"http://\")).cloned().collect();\n    let same_as_track=tracks.iter().take(8).any(|t|t.thumbs.iter().any(|x|original.iter().any(|a|a.url==x.url)));\n    let original=if same_as_track&&id.starts_with(\"mha:download:\"){Vec::new()}else{original};\n    let original=if id.starts_with(\"mha:local:\")||id.starts_with(\"mha:mix:\")||id==\"mha:top100\"{Vec::new()}else{original};\n    let ids=tracks.iter().take(16).map(|t|t.id.clone()).collect::<Vec<_>>();\n    let mut map=COLLECTION_ART.lock().unwrap();\n    let entry=map.entry(id.to_owned()).or_default();\n    if !original.is_empty(){entry.original=original;}\n    if !ids.is_empty(){entry.tracks=ids;}\n    vec![Thumb{url:format!(\"mha-collection:{id}\"),width:512,height:512}]\n}\nfn collection_key(id:&str)->String{\n    let official=format!(\"collection:{id}\");\n    if file(&official).is_file(){return official}\n    let spec=COLLECTION_ART.lock().unwrap().get(id).cloned();\n    if let Some(spec)=spec{\n        for t in &spec.original{if file(&t.url).is_file(){return t.url.clone();}}\n    }\n    format!(\"mosaic:{id}\")\n}\npub fn has_collection(id:&str)->bool{file(&format!(\"collection:{id}\")).is_file()}\npub fn promote_collection(id:&str,thumbs:&[Thumb])->bool{\n    if has_collection(id){return true}\n    for t in thumbs{\n        if let Ok(bytes)=std::fs::read(file(&t.url)){\n            if save_collection(id,&bytes){return true}\n        }\n    }\n    false\n}\npub fn save_collection(id:&str,bytes:&[u8])->bool{\n    if bytes.len()>16*1024*1024{return false}\n    let Ok(im)=image::load_from_memory(bytes)else{return false};\n    let mut out=std::io::Cursor::new(Vec::new());\n    if im.thumbnail(720,720).write_to(&mut out,image::ImageFormat::Png).is_err(){return false}\n    let k=format!(\"collection:{id}\");\n    let p=dir().join(format!(\"{}.png\",key(&k)));\n    let ok=crate::mha_portable::atomic(&p,out.get_ref()).or_else(|_|crate::mha_portable::atomic(&private_file(&k),out.get_ref())).is_ok();\n    if ok{MISS.lock().unwrap().remove(&k);}\n    ok\n}\nfn ensure_mosaic(id:&str){\n    let Some(spec)=COLLECTION_ART.lock().unwrap().get(id).cloned()else{return};\n    let mut images=Vec::new();\n    let mut seen=HashSet::new();\n    for track in spec.tracks{\n        let mut b=std::fs::read(track_file(&track)).ok();\n        if b.is_none(){if let Some(raw)=crate::downloads::cover(&track){save(&track,&[],&raw);b=Some(raw);}}\n        let Some(bytes)=b else{continue};\n        if !seen.insert(key(&format!(\"{:x}\",Sha256::digest(&bytes)))){continue}\n        if let Ok(im)=image::load_from_memory(&bytes){images.push(im.resize_to_fill(256,256,image::imageops::FilterType::Triangle).to_rgba8());}\n        if images.len()==4{break}\n    }\n    if images.is_empty(){return}\n    let mut canvas=image::RgbaImage::new(512,512);\n    for i in 0..4{image::imageops::overlay(&mut canvas,&images[i%images.len()],((i%2)*256)as i64,((i/2)*256)as i64);}\n    let mut out=std::io::Cursor::new(Vec::new());\n    if image::DynamicImage::ImageRgba8(canvas).write_to(&mut out,image::ImageFormat::Png).is_ok(){\n        let k=format!(\"mosaic:{id}\");let _=crate::mha_portable::atomic(&dir().join(format!(\"{}.png\",key(&k))),out.get_ref()).or_else(|_|crate::mha_portable::atomic(&private_file(&k),out.get_ref()));\n    }\n}\npub fn collection_car(id:&str,original:&[Thumb],tracks:&[Track])->String{\n    let _=collection_thumbs(id,original,tracks);\n    let k=collection_key(id);let p=file(&k);\n    if !p.is_file()&&k.starts_with(\"mosaic:\"){ensure_mosaic(id);}\n    if p.is_file(){format!(\"mha-local:{}\",p.file_name().unwrap_or_default().to_string_lossy())}else{String::new()}\n}\n"
p.write_text(s)
p=root/"src/mha_library.rs";s=p.read_text()
s=change(s,"    state().lock().unwrap().lists.iter().map(|p|(p.id.clone(),p.title.clone(),p.tracks.iter().find(|t|crate::downloads::mha_index_has(&t.id)).map(crate::mha_art::local_thumbs).unwrap_or_default())).collect()","    state().lock().unwrap().lists.iter().map(|p|(p.id.clone(),p.title.clone(),crate::mha_art::collection_thumbs(&p.id,&p.thumbs,&p.tracks))).collect()")
s=change(s,"    for p in &mut out{p.tracks.sort_by(|a,b|a.track_nr.cmp(&b.track_nr).then_with(||a.title.to_lowercase().cmp(&b.title.to_lowercase())));}","    for p in &mut out{p.tracks.sort_by(|a,b|a.track_nr.cmp(&b.track_nr).then_with(||a.title.to_lowercase().cmp(&b.title.to_lowercase())));p.thumbs=crate::mha_art::collection_thumbs(&p.id,&[],&p.tracks);}")
p.write_text(s)
p=root/"src/ui/pages.rs";s=p.read_text()
s=change(s,"    if matches!(tab,LibTab::Songs|LibTab::Downloads){mha_download_grid(app,ui,now);return;}\n    #[cfg(target_os=\"android\")]\n    if tab==LibTab::Saved{mha_favorites(app,ui,now);return;}","    if matches!(tab,LibTab::Saved|LibTab::Downloads){mha_download_grid(app,ui,now);return;}\n    #[cfg(target_os=\"android\")]\n    if tab==LibTab::Songs{mha_favorites(app,ui,now);return;}")
s=change(s,"        let art=if p.thumbs.is_empty(){p.tracks.first().map(crate::mha_art::track_thumbs).unwrap_or_default()}else{p.thumbs.clone()};","        let art=crate::mha_art::collection_thumbs(&p.id,&p.thumbs,&p.tracks);")
s=change(s,"let thumbs=top.tracks.iter().find(|t|crate::downloads::mha_index_has(&t.id)).map(crate::mha_art::local_thumbs).unwrap_or_default();cards.insert(0,(top.id,top.title,thumbs));","let thumbs=crate::mha_art::collection_thumbs(&top.id,&[],&top.tracks);cards.insert(0,(top.id,top.title,thumbs));")
s=s.replace("let art=top.tracks.iter().find(|t|crate::downloads::mha_index_has(&t.id)).map(crate::mha_art::local_thumbs).unwrap_or_default();","let art=crate::mha_art::collection_thumbs(&top.id,&[],&top.tracks);")
s=change(s,"            for (is_artist,groups) in [(true,&artists),(false,&albums)]{","            let mut used=HashSet::new();\n            for (is_artist,groups) in [(true,&artists),(false,&albums)]{\n                let valid:Vec<_>=groups.iter().filter(|p|mha_valid_collection_name(&p.title)&&!p.tracks.is_empty()).collect();")
s=change(s,"let cards=mha_sample(groups.len(),10,seed.rotate_left(if is_artist{7}else{13})^stamp.5).into_iter().map(|i|{\n                    let p=&groups[i];","let cards=mha_sample(valid.len(),10,seed.rotate_left(if is_artist{7}else{13})^stamp.5).into_iter().map(|i|{\n                    let p=valid[i];used.insert(p.id.clone());")
s=change(s,"            let albums_more=mha_sample(albums.len(),12,seed.rotate_left(23)^stamp.5).into_iter().map(|i|{let p=&albums[i];","            let remaining:Vec<_>=albums.iter().filter(|p|mha_valid_collection_name(&p.title)&&!p.tracks.is_empty()&&!used.contains(&p.id)).collect();\n            let albums_more=mha_sample(remaining.len(),12,seed.rotate_left(23)^stamp.5).into_iter().map(|i|{let p=remaining[i];")
s=change(s,"thumbs:crate::mha_art::local_thumbs(t),target:Target::Playlist(format!(\"mha:mix:{key}\"))","thumbs:crate::mha_art::collection_thumbs(&format!(\"mha:mix:{key}\"),&[],items),target:Target::Playlist(format!(\"mha:mix:{key}\"))")
s=change(s,"                if let Some(index)=mha_sample(tracks.len(),1,mixseed).first(){\n                    mixes.push(Card{title:(*title).into(),subtitle:\"50 canciones locales\".into(),thumbs:crate::mha_art::local_thumbs(&tracks[*index]),target:Target::Playlist(format!(\"mha:mix:{mixseed}\")),round:false,links:Vec::new()});\n                }","                let id=format!(\"mha:mix:{mixseed}\");\n                if let Some(p)=super::mha_local::playlist(app,&id){if !p.tracks.is_empty(){mixes.push(Card{title:(*title).into(),subtitle:\"Mezcla local\".into(),thumbs:crate::mha_art::collection_thumbs(&id,&[],&p.tracks),target:Target::Playlist(id),round:false,links:Vec::new()});}}")
s+="\n#[cfg(target_os=\"android\")]\nfn mha_valid_collection_name(s:&str)->bool{\n    let t=s.trim().to_lowercase();\n    !matches!(t.as_str(),\"\"|\"sin álbum\"|\"sin album\"|\"unknown album\"|\"unknown artist\"|\"artista desconocido\"|\"desconocido\"|\"unknown\"|\"various artists\"|\"n/a\")\n}\n"
p.write_text(s)
p=root/"src/ui/mha_native.rs";s=p.read_text()
s=change(s,"\"cover\":p.tracks.first().map(|t|crate::mha_art::car_cover(&t.id,&t.thumbs)).unwrap_or_default()","\"cover\":crate::mha_art::collection_car(&p.id,&p.thumbs,&p.tracks)")
p.write_text(s)
p=root/"src/backend.rs";s=p.read_text()
s=change(s,"            for p in lists{\n                if let Some(url)=crate::model::pick(&p.thumbs,120).map(|u|sized(u,720)){","            for p in lists{\n                if !p.id.starts_with(\"mha:download:\")||crate::mha_art::has_collection(&p.id){continue}\n                let inferred=p.tracks.iter().take(8).any(|t|t.thumbs.iter().any(|x|p.thumbs.iter().any(|a|a.url==x.url)));\n                let mut thumbs=if inferred{Vec::new()}else{p.thumbs.clone()};\n                if crate::mha_art::promote_collection(&p.id,&thumbs){continue}\n                if thumbs.is_empty(){if let Some(src)=p.source.as_deref(){if let Ok(Ok(c))=tokio::time::timeout(std::time::Duration::from_secs(15),ytm::playlist(&this.api,src,false,Some(1))).await{thumbs=c.thumbs;}}}\n                if let Some(url)=crate::model::pick(&thumbs,120).map(|u|sized(u,720)){")
s=change(s,"                        let _=tokio::task::spawn_blocking(move||crate::mha_art::save(&p.id,&p.thumbs,&b)).await;","                        let _=tokio::task::spawn_blocking(move||crate::mha_art::save_collection(&p.id,&b)).await;")
s=change(s,"            crate::mha_diag::event(\"art_repair\",&format!(\"tracks={count}\"));","            // Resolve actual collection artwork by its service browse id, not by song thumbnails.\n            for artist in [false,true]{\n                let groups=crate::mha_library::groups(artist);\n                for p in groups{\n                    if crate::mha_art::has_collection(&p.id){continue}\n                    let source=if artist{p.tracks.iter().flat_map(|t|t.artists.iter()).find(|a|a.name.eq_ignore_ascii_case(&p.title)).and_then(|a|a.id.clone())}else{p.tracks.iter().find_map(|t|t.album.as_ref().and_then(|a|a.id.clone()))};\n                    let Some(source)=source else{continue};\n                    while MHA_FOREGROUND_AUDIO.load(std::sync::atomic::Ordering::Relaxed){tokio::time::sleep(std::time::Duration::from_secs(2)).await;}\n                    let art=tokio::time::timeout(std::time::Duration::from_secs(15),async{if artist{ytm::artist(&this.api,&source,false).await.map(|a|a.banner)}else{ytm::album(&this.api,&source).await.map(|a|a.thumbs)}}).await;\n                    if let Ok(Ok(thumbs))=art{if let Some(url)=crate::model::pick(&thumbs,120).map(|u|sized(u,720)){\n                        if let Ok(Some(b))=tokio::time::timeout(std::time::Duration::from_secs(15),async{this.http().get(url).send().await.ok()?.error_for_status().ok()?.bytes().await.ok().map(|x|x.to_vec())}).await{\n                            let id=p.id;let _=tokio::task::spawn_blocking(move||crate::mha_art::save_collection(&id,&b)).await;this.wake();\n                        }\n                    }}\n                    tokio::time::sleep(std::time::Duration::from_millis(500)).await;\n                }\n            }\n            crate::mha_diag::event(\"art_repair\",&format!(\"tracks={count}\"));")
p.write_text(s)
p=root/"src/downloads.rs";s=p.read_text()
s=change(s,"pub fn scan_result()->Option<String>{MHA_SCAN_RESULT.lock().unwrap().take()}","pub fn scan_result()->Option<String>{MHA_SCAN_RESULT.lock().unwrap().take()}\n#[cfg(target_os=\"android\")]\n#[derive(Clone,Default)]\npub struct ScanProgress{pub run:u64,pub stage:String,pub found:usize,pub processed:usize,pub known:usize,pub imported:usize,pub invalid:usize,pub covers:usize,pub inaccessible:usize,pub current:String,pub started:Option<std::time::Instant>,pub processing:Option<std::time::Instant>,pub cancelled:bool}\n#[cfg(target_os=\"android\")]\nstatic SCAN_PROGRESS:std::sync::LazyLock<Mutex<ScanProgress>>=std::sync::LazyLock::new(||Mutex::new(ScanProgress::default()));\n#[cfg(target_os=\"android\")]\nstatic SCAN_CANCEL:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(false);\n#[cfg(target_os=\"android\")]\npub fn scan_progress()->ScanProgress{SCAN_PROGRESS.lock().unwrap().clone()}\n#[cfg(target_os=\"android\")]\npub fn cancel_scan(){SCAN_CANCEL.store(true,std::sync::atomic::Ordering::Relaxed);}\n#[cfg(target_os=\"android\")]\nfn scan_cancelled()->bool{SCAN_CANCEL.load(std::sync::atomic::Ordering::Relaxed)}")
s=change(s,"    if MHA_SCANNING.swap(true,Ordering::AcqRel){return}\n    std::thread::spawn(||{","    if MHA_SCANNING.swap(true,Ordering::AcqRel){return}\n    SCAN_CANCEL.store(false,Ordering::Relaxed);\n    {let mut p=SCAN_PROGRESS.lock().unwrap();let run=p.run+1;*p=ScanProgress{run,stage:\"Recuperando índice\".into(),started:Some(std::time::Instant::now()),..Default::default()};}\n    std::thread::spawn(||{")
s=change(s,"            while let Some(dir)=stack.pop(){\n                let Ok(entries)=std::fs::read_dir(dir)else{inaccessible+=1;continue};","            SCAN_PROGRESS.lock().unwrap().stage=\"Buscando archivos\".into();\n            while let Some(dir)=stack.pop(){\n                if scan_cancelled(){break}\n                let Ok(entries)=std::fs::read_dir(dir)else{inaccessible+=1;SCAN_PROGRESS.lock().unwrap().inaccessible=inaccessible;crate::mha_diag::event(\"scan_directory_error\",\"No se pudo leer una carpeta\");continue};")
s=change(s,"                        files.push(p);","                        files.push(p);SCAN_PROGRESS.lock().unwrap().found=files.len();")
s=change(s,"            let found=files.len();let mut imported=0;let mut known=0;let mut invalid=0;","            let found=files.len();let mut imported=0;let mut known=0;let mut invalid=0;\n            {let mut x=SCAN_PROGRESS.lock().unwrap();x.stage=\"Procesando archivos\".into();x.found=found;x.processing=Some(std::time::Instant::now());}")
s=change(s,"            for p in files{\n                if !mha_audio_valid(&p){invalid+=1;continue}\n                let p=p.canonicalize().unwrap_or(p);\n                if let Some(id)=existing.get(&p){known+=1;if let Some(bytes)=cover(id){crate::mha_art::save(id,old.get(id).and_then(|e|e.track.as_ref().or(e.song.as_ref())).map(|t|t.thumbs.as_slice()).unwrap_or_default(),&bytes);}continue}","            for (i,p) in files.into_iter().enumerate(){\n                if scan_cancelled(){break}\n                {let mut x=SCAN_PROGRESS.lock().unwrap();x.processed=i;x.known=known;x.imported=imported;x.invalid=invalid;x.current=p.file_name().unwrap_or_default().to_string_lossy().into_owned();}\n                let p=p.canonicalize().unwrap_or(p);\n                if let Some(id)=existing.get(&p){known+=1;if !crate::mha_art::track_file(id).is_file(){if let Some(bytes)=cover(id){crate::mha_art::save(id,old.get(id).and_then(|e|e.track.as_ref().or(e.song.as_ref())).map(|t|t.thumbs.as_slice()).unwrap_or_default(),&bytes);SCAN_PROGRESS.lock().unwrap().covers+=1;}}continue}\n                if !mha_audio_valid(&p){invalid+=1;crate::mha_diag::event(\"scan_invalid\",\"Formato de audio no reconocido\");continue}")
s=change(s,"            {let mut st=STATE.write().unwrap();st.relink();}\n            write_index();LOOKS.fetch_add(1,Ordering::Relaxed);","            {let mut x=SCAN_PROGRESS.lock().unwrap();x.stage=\"Guardando biblioteca\".into();x.processed=known+imported+invalid;x.known=known;x.imported=imported;x.invalid=invalid;x.cancelled=scan_cancelled();}\n            {let mut st=STATE.write().unwrap();st.relink();}\n            write_index();LOOKS.fetch_add(1,Ordering::Relaxed);")
s=change(s,"        *MHA_SCAN_RESULT.lock().unwrap()=Some(result.unwrap_or_else(|_|\"Escaneo interrumpido; no se eliminaron archivos.\".into()));","        {let mut x=SCAN_PROGRESS.lock().unwrap();x.stage=if result.is_err(){\"Error\"}else if scan_cancelled(){\"Cancelado\"}else{\"Completado\"}.into();x.cancelled=scan_cancelled();}\n        *MHA_SCAN_RESULT.lock().unwrap()=Some(result.unwrap_or_else(|_|\"Escaneo interrumpido; no se eliminaron archivos.\".into()));")
p.write_text(s)
p=root/"src/ui/mha_native.rs";s=p.read_text()
s=change(s,"    poll_folder(app);","    poll_folder(app);\n    scan_window(ctx);")
s+="\nfn scan_window(ctx:&egui::Context){\n    let p=crate::downloads::scan_progress();\n    if p.run==0{return}\n    let hidden=egui::Id::new(\"mha-scan-hidden-run\");\n    let open=ctx.data(|d|d.get_temp::<u64>(hidden))!=Some(p.run);\n    let running=crate::downloads::scanning();\n    if running{ctx.request_repaint_after(Duration::from_millis(300));}\n    if !open{return}\n    let mut close=false;\n    egui::Modal::new(egui::Id::new(\"mha-scan-modal\")).show(ctx,|ui|{\n        ui.set_width((ctx.content_rect().width()-56.0).clamp(180.0,360.0));\n        ui.heading(\"Recuperando biblioteca\");\n        ui.label(&p.stage);\n        let determining=p.processing.is_some();\n        if running&&!determining{ui.horizontal(|ui|{ui.spinner();ui.label(format!(\"{} archivos encontrados\",p.found));});}\n        else{let frac=if p.found==0{if running{0.0}else{1.0}}else{p.processed as f32/p.found as f32};ui.add(egui::ProgressBar::new(frac.clamp(0.0,1.0)).text(format!(\"{} / {}\",p.processed,p.found)));}\n        ui.label(format!(\"Existentes: {} · Recuperadas: {}\",p.known,p.imported));\n        ui.label(format!(\"Portadas recuperadas: {} · Inválidas: {}\",p.covers,p.invalid));\n        ui.label(format!(\"Carpetas inaccesibles: {}\",p.inaccessible));\n        if let Some(at)=p.started{ui.label(format!(\"Tiempo transcurrido: {} s\",at.elapsed().as_secs()));}\n        if running{if let Some(at)=p.processing{if p.processed>0{let left=at.elapsed().as_secs_f64()*p.found.saturating_sub(p.processed)as f64/p.processed as f64;ui.label(format!(\"Tiempo restante estimado: {:.0} s\",left));}}}\n        ui.add(egui::Label::new(&p.current).wrap());\n        if running{\n            if ui.button(\"Continuar en segundo plano\").clicked(){close=true;}\n            if ui.button(\"Cancelar escaneo\").clicked(){crate::downloads::cancel_scan();}\n        }else if ui.button(\"Cerrar\").clicked(){close=true;}\n    });\n    if close{ctx.data_mut(|d|d.insert_temp(hidden,p.run));}\n}\n"
p.write_text(s)
p=root/"src/ui/pages.rs";s=p.read_text()
s=change(s,"            if crate::downloads::scanning(){ui.label(\"Escaneando archivos sin modificar originales...\");}","            if crate::downloads::scanning(){ui.label(\"Escaneando archivos sin modificar originales...\");if ui.button(\"Ver progreso de recuperación\").clicked(){ui.ctx().data_mut(|d|d.remove::<u64>(egui::Id::new(\"mha-scan-hidden-run\")));}}")
p.write_text(s)


# Music Mha 0.4.9: artist identity, adaptive artwork, lyrics screen wake and dialog lifecycle.
p=root/"Cargo.toml";s=p.read_text()
s=change(s,"version = \"0.4.8\"","version = \"0.4.9\"")
p.write_text(s)
p=root/"src/mha_art.rs";s=p.read_text()
s=change(s,"    format!(\"mosaic:{id}\")\n}\npub fn has_collection","    format!(\"mosaic-v2:{id}\")\n}\npub fn has_collection")
s=change(s,"if let Some(id)=k.strip_prefix(\"mosaic:\"){ensure_mosaic(id);","if let Some(id)=k.strip_prefix(\"mosaic-v2:\"){ensure_mosaic(id);")
s=change(s,"if !p.is_file()&&k.starts_with(\"mosaic:\"){ensure_mosaic(id);}","if !p.is_file()&&k.starts_with(\"mosaic-v2:\"){ensure_mosaic(id);}")
a=s.index("fn ensure_mosaic(id:&str){");b=s.index("\npub fn collection_car(",a+1);s=s[:a]+"fn ensure_mosaic(id:&str){\n    let Some(spec)=COLLECTION_ART.lock().unwrap().get(id).cloned()else{return};\n    let artist=id.starts_with(\"mha:artist:\");\n    let mut images:Vec<image::DynamicImage>=Vec::new();\n    let mut samples:Vec<Vec<u8>>=Vec::new();\n    for track in spec.tracks{\n        let mut b=std::fs::read(track_file(&track)).ok();\n        if b.is_none(){if let Some(raw)=crate::downloads::cover(&track){save(&track,&[],&raw);b=Some(raw);}}\n        let Some(bytes)=b else{continue};\n        let Ok(im)=image::load_from_memory(&bytes)else{continue};\n        let sample=im.resize_to_fill(16,16,image::imageops::FilterType::Triangle).to_rgb8().into_raw();\n        // Compare normalized pixels, not file name or compressed bytes.\n        if samples.iter().any(|old|old.iter().zip(&sample).map(|(a,b)|a.abs_diff(*b)as u32).sum::<u32>()<=sample.len() as u32*7){continue}\n        samples.push(sample);\n        images.push(im);\n        if artist||images.len()==4{break}\n    }\n    if images.is_empty(){return}\n    let layout:Vec<(u32,u32,u32,u32)>=match images.len(){\n        1=>vec![(0,0,512,512)],\n        2=>vec![(0,0,256,512),(256,0,256,512)],\n        3=>vec![(0,0,256,512),(256,0,256,256),(256,256,256,256)],\n        _=>vec![(0,0,256,256),(256,0,256,256),(0,256,256,256),(256,256,256,256)]\n    };\n    let mut canvas=image::RgbaImage::new(512,512);\n    for (im,(x,y,w,h)) in images.iter().zip(layout){\n        let tile=im.resize_to_fill(w,h,image::imageops::FilterType::Triangle).to_rgba8();\n        image::imageops::overlay(&mut canvas,&tile,x as i64,y as i64);\n    }\n    let mut out=std::io::Cursor::new(Vec::new());\n    if image::DynamicImage::ImageRgba8(canvas).write_to(&mut out,image::ImageFormat::Png).is_ok(){\n        let k=format!(\"mosaic-v2:{id}\");let _=crate::mha_portable::atomic(&dir().join(format!(\"{}.png\",key(&k))),out.get_ref()).or_else(|_|crate::mha_portable::atomic(&private_file(&k),out.get_ref()));\n    }\n}\n"+s[b:]
p.write_text(s)
p=root/"src/backend.rs";s=p.read_text()
s=change(s,"            for artist in [false,true]{\n                let groups=crate::mha_library::groups(artist);","            for artist in [true,false]{\n                let groups=crate::mha_library::groups(artist);\n                let mut checked=0usize;")
s=change(s,"                    let Some(source)=source else{continue};\n                    while MHA_FOREGROUND_AUDIO.load(std::sync::atomic::Ordering::Relaxed){tokio::time::sleep(std::time::Duration::from_secs(2)).await;}\n                    let art=tokio::time::timeout","                    checked+=1;\n                    if checked%24==1&&!crate::proxy::mha_online().await{break}\n                    while MHA_FOREGROUND_AUDIO.load(std::sync::atomic::Ordering::Relaxed){tokio::time::sleep(std::time::Duration::from_secs(2)).await;}\n                    let source=if artist&&source.is_none()&&!p.title.trim().is_empty()&&!p.title.eq_ignore_ascii_case(\"Artista desconocido\"){\n                        let cards=tokio::time::timeout(std::time::Duration::from_secs(12),ytm::search_cards(&this.api,&p.title,ytm::Filter::Artists,false)).await;\n                        if let Ok(Ok(cards))=cards{\n                            let mut candidates=cards.into_iter().filter(|c|c.title.trim().to_lowercase()==p.title.trim().to_lowercase()).filter_map(|c|if let crate::model::Target::Artist(id)=c.target{Some(id)}else{None}).collect::<Vec<_>>();\n                            candidates.sort();candidates.dedup();if candidates.len()==1{candidates.pop()}else{None}\n                        }else{None}\n                    }else{source};\n                    let Some(source)=source else{continue};\n                    let art=tokio::time::timeout")
p.write_text(s)
p=root/"src/ui/mod.rs";s=p.read_text()
s=change(s,"    fn go(&mut self, page: Page) {\n","    fn go(&mut self, page: Page) {\n        #[cfg(target_os=\"android\")]\n        {self.mha_edit=None;self.dialog=None;}\n")
s=change(s,"    fn nav_back(&mut self, ctx: &egui::Context) {\n","    fn nav_back(&mut self, ctx: &egui::Context) {\n        #[cfg(target_os=\"android\")]\n        if self.mha_edit.take().is_some()||self.dialog.take().is_some(){return;}\n")
s=change(s,"    fn nav_forward(&mut self) {\n","    fn nav_forward(&mut self) {\n        #[cfg(target_os=\"android\")]\n        {self.mha_edit=None;self.dialog=None;}\n")
p.write_text(s)
p=root/"src/ui/actions.rs";s=p.read_text()
s=change(s,"    pub(super) fn shortcuts(&mut self, ctx: &egui::Context) {\n","    pub(super) fn shortcuts(&mut self, ctx: &egui::Context) {\n        #[cfg(target_os=\"android\")]\n        if self.mha_edit.is_some()&&ctx.input(|i|i.key_pressed(egui::Key::Escape)){\n            self.mha_edit=None;ctx.input_mut(|i|{i.consume_key(egui::Modifiers::NONE,egui::Key::Escape);});return;\n        }\n")
p.write_text(s)
p=root/"src/ui/mha_local.rs";s=p.read_text()
s=change(s,"    egui::Window::new(\"Listas locales\").id(egui::Id::new(\"mha-local-dialog\")).collapsible(false).resizable(false)\n        .anchor(egui::Align2::CENTER_CENTER,egui::Vec2::ZERO).max_width((ctx.content_rect().width()-36.0).min(400.0)).show(ctx,|ui|{","    let modal=egui::Modal::new(egui::Id::new(\"mha-local-dialog\")).show(ctx,|ui|{\n        ui.set_width((ctx.content_rect().width()-50.0).clamp(180.0,380.0));\n        ui.heading(\"Listas locales\");")
s=change(s,"    app.mha_edit=next.or_else(||keep.then_some(edit));","    if modal.should_close(){keep=false;next=None;}\n    app.mha_edit=next.or_else(||keep.then_some(edit));")
p.write_text(s)
p=root/"src/ui/mha_native.rs";s=p.read_text()
s=change(s,"        \"buffering\":app.buffering,","        \"buffering\":app.buffering,\n        \"keep_screen\":app.np_open&&app.current().is_some()&&app.np_tab==super::NpTab::Lyrics&&!app.settings_open&&mha_keep_lyrics_enabled(),")
s+="\npub(super) fn mha_keep_lyrics_enabled()->bool{\n    !crate::data_dir().join(\"mha-lyrics-screen-off\").is_file()\n}\npub(super) fn mha_lyrics_screen_settings(ui:&mut egui::Ui){\n    let mut enabled=mha_keep_lyrics_enabled();\n    if ui.checkbox(&mut enabled,\"Mantener pantalla encendida durante las letras\").changed(){\n        let p=crate::data_dir().join(\"mha-lyrics-screen-off\");\n        if enabled{let _=std::fs::remove_file(p);}else{let _=std::fs::write(p,b\"1\");}\n    }\n    ui.label(\"Se restablece el apagado normal al salir de Letras o minimizar la app.\");\n}\n"
p.write_text(s)
p=root/"src/ui/pages.rs";s=p.read_text()
s=change(s,"            ui.add_space(8.0);ui.heading(\"Biblioteca offline\");","            ui.add_space(8.0);super::mha_native::mha_lyrics_screen_settings(ui);\n            ui.add_space(8.0);ui.heading(\"Biblioteca offline\");")
p.write_text(s)
p=root/"mha-native/MhaActivity.java";s=p.read_text()
s=change(s,"        publishNetwork();\n        ensureService();","        publishNetwork();\n        applyLyricsScreen();\n        ensureService();")
s=change(s,"    private final Runnable poll=new Runnable(){public void run(){","    private boolean lyricsScreen=false;\n    private void setLyricsScreen(boolean enabled){\n        if(lyricsScreen==enabled)return;\n        lyricsScreen=enabled;\n        if(enabled)getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);\n        else getWindow().clearFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);\n    }\n    private void applyLyricsScreen(){\n        try{JSONObject state=MhaMediaService.read(file(\"mha-media.json\"));setLyricsScreen(visible&&state!=null&&state.optBoolean(\"keep_screen\",false)&&System.currentTimeMillis()-state.optLong(\"updated\")<15000);}catch(Exception e){setLyricsScreen(false);}\n    }\n    private final Runnable poll=new Runnable(){public void run(){")
s=change(s,"    @Override protected void onPause(){ensureService();","    @Override protected void onPause(){setLyricsScreen(false);ensureService();")
p.write_text(s)


# Music Mha 0.5.0: landscape car layout, playlist-first shelves and safe portable import; experimental offline video.
p=root/"Cargo.toml";s=p.read_text()
s=change(s,'\nversion = "0.4.9"\n','\nversion = "0.5.0"\n')
p.write_text(s)
p=root/"src/ui/mha_native.rs";s=p.read_text()
s=change(s,"    poll_folder(app);\n    scan_window(ctx);","    mha_update_layout(ctx);\n    poll_folder(app);\n    scan_window(ctx);")
s+="\nstatic MHA_CAR:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(false);\nstatic MHA_LAYOUT:std::sync::LazyLock<std::sync::atomic::AtomicU8>=std::sync::LazyLock::new(||std::sync::atomic::AtomicU8::new(std::fs::read_to_string(crate::data_dir().join(\"mha-layout.txt\")).ok().and_then(|s|s.trim().parse::<u8>().ok()).filter(|x|*x<=2).unwrap_or(0)));\npub(super) fn mha_car()->bool{MHA_CAR.load(std::sync::atomic::Ordering::Relaxed)}\nfn mha_update_layout(ctx:&egui::Context){\n    let r=ctx.content_rect();let mode=MHA_LAYOUT.load(std::sync::atomic::Ordering::Relaxed);\n    MHA_CAR.store(mode==2||(mode==0&&r.width()>r.height()*1.18),std::sync::atomic::Ordering::Relaxed);\n}\npub(super) fn mha_layout_settings(ui:&mut egui::Ui){\n    let before=MHA_LAYOUT.load(std::sync::atomic::Ordering::Relaxed);let mut mode=before;\n    ui.horizontal_wrapped(|ui|{ui.label(\"Interfaz\");for (v,t) in [(0,\"Automática\"),(1,\"Teléfono\"),(2,\"CarBox\")]{ui.selectable_value(&mut mode,v,t);}});\n    if mode!=before{MHA_LAYOUT.store(mode,std::sync::atomic::Ordering::Relaxed);let _=std::fs::write(crate::data_dir().join(\"mha-layout.txt\"),mode.to_string());mha_update_layout(ui.ctx());}\n}\n"
p.write_text(s)
p=root/"src/ui/mod.rs";s=p.read_text()
s=change(s,".exact_size(68.0)\n                .frame(egui::Frame::new().fill(theme::panel(0.93)))",".exact_size(if mha_native::mha_car(){48.0}else{68.0})\n                .frame(egui::Frame::new().fill(theme::panel(0.93)))")
s=s.replace("&& !self.np_open && !covered { 68.0 } else { 0.0 }","&& !self.np_open && !covered { #[cfg(target_os=\"android\")] { if mha_native::mha_car(){48.0}else{68.0} } #[cfg(not(target_os=\"android\"))] {68.0} } else { 0.0 }")
s=change(s,"        cfg!(target_os=\"android\") && self.np_open && self.current().is_some() && self.np_tab != NpTab::Lyrics","        #[cfg(target_os=\"android\")]\n        if mha_native::mha_car(){return false}\n        cfg!(target_os=\"android\") && self.np_open && self.current().is_some() && self.np_tab != NpTab::Lyrics")
p.write_text(s)
p=root/"src/ui/shell.rs";s=p.read_text()
s=change(s,"    let w = r.width() / 5.0;\n    let items = [","    let w = r.width() / 5.0;\n    let car=super::mha_native::mha_car();\n    let items = [")
s=change(s,"vec2(w,54.0));\n        let active","vec2(w,if car{46.0}else{54.0}));\n        let active")
s=change(s,"if active { ui.painter().rect_filled(cell.shrink2(vec2(3.0,3.0)),12.0,theme::glass(0.15)); }","if active { ui.painter().rect_filled(cell.shrink2(vec2(3.0,1.0)),if car{0.0}else{12.0},theme::glass(0.15));if car{ui.painter().rect_filled(Rect::from_min_size(cell.min,vec2(w,2.0)),0.0,app.accent_color());} }")
s=change(s,"        icon_at(ui,pos2(cell.center().x,cell.top()+17.0),glyph,20.0,color);","        if !car{icon_at(ui,pos2(cell.center().x,cell.top()+17.0),glyph,20.0,color);}")
s=change(s,"        ui.painter().galley(pos2(cell.center().x-text.size().x/2.0,cell.top()+31.0),text,color);","        if car{let x=cell.center().x-(text.size().x+25.0)*0.5;icon_at(ui,pos2(x+9.0,cell.center().y),glyph,19.0,color);ui.painter().galley(pos2(x+25.0,cell.center().y-text.size().y/2.0),text,color);}else{ui.painter().galley(pos2(cell.center().x-text.size().x/2.0,cell.top()+31.0),text,color);}")
p.write_text(s)
p=root/"src/ui/pages.rs";s=p.read_text()
s=change(s,"fn card_row(ui: &mut Ui, id: &str, title: &str, cards: &[Card], acts: &mut Vec<Action>) {","fn card_row(ui: &mut Ui, id: &str, title: &str, cards: &[Card], acts: &mut Vec<Action>) {\n    #[cfg(target_os=\"android\")]\n    if super::mha_native::mha_car(){mha_car_shelf(ui,id,title,cards.len(),|i|&cards[i],acts);return;}")
s=change(s,"fn cards_shelf(ui: &mut Ui, liked: &HashSet<String>, acts: &mut Vec<Action>, id: &str, title: &str, strap: Option<&str>, thumb: Option<&str>, cards: &[&Card]) {","fn cards_shelf(ui: &mut Ui, liked: &HashSet<String>, acts: &mut Vec<Action>, id: &str, title: &str, strap: Option<&str>, thumb: Option<&str>, cards: &[&Card]) {\n    #[cfg(target_os=\"android\")]\n    if super::mha_native::mha_car(){mha_car_shelf(ui,id,title,cards.len(),|i|cards[i],acts);return;}")
s=change(s,"fn page_title(ui: &mut Ui, title: &str) {\n    ui.add_space(14.0);","fn page_title(ui: &mut Ui, title: &str) {\n    #[cfg(target_os=\"android\")]\n    if super::mha_native::mha_car(){ui.add_space(3.0);ui.label(RichText::new(title).font(theme::bold(22.0)).color(theme::text()));return;}\n    ui.add_space(14.0);")
s+="\n#[cfg(target_os=\"android\")]\nfn mha_car_shelf<'a>(ui:&mut Ui,id:&str,title:&str,n:usize,item:impl Fn(usize)->&'a Card,acts:&mut Vec<Action>){\n    if n==0{return}\n    ui.add_space(4.0);\n    if !title.is_empty(){ui.label(RichText::new(title).font(theme::bold(18.0)).color(theme::text()));}\n    let h=ui.ctx().content_rect().height();\n    let side=((h-170.0)*0.5-46.0).clamp(56.0,130.0).min((ui.available_width()/3.0).max(50.0));\n    h_scroll(ui,id,0,n,side,12.0,|ui|{\n        ui.spacing_mut().item_spacing.x=12.0;\n        for i in 0..n{\n            let c=item(i);\n            let (r,hit)=ui.allocate_exact_size(vec2(side,side+30.0),Sense::click());\n            if !ui.is_rect_visible(r){continue}\n            let art=Rect::from_min_size(r.min,Vec2::splat(side));\n            widgets::paint_cover(ui,art,&c.thumbs,if c.round{side/2.0}else{5.0},1.0);\n            let pos=pos2(r.left(),art.bottom()+3.0);\n            let galley=ui.painter().layout(c.title.chars().take(64).collect(),theme::regular(12.5),theme::text(),side);\n            ui.painter().with_clip_rect(Rect::from_min_max(pos,r.max)).galley(pos,galley,theme::text());\n            if hit.clicked(){acts.push(Action::Open(c.target.clone()));}\n            hit.context_menu(|ui|widgets::card_menu_contents(ui,c,false,None,acts));\n        }\n    });\n}\n"
s=change(s,"mha_valid_collection_name(&p.title)&&!p.tracks.is_empty()).collect();","mha_valid_collection_name(&p.title)&&(if is_artist{!p.tracks.is_empty()}else{p.tracks.len()>1})).collect();")
s=change(s,"mha_valid_collection_name(&p.title)&&!p.tracks.is_empty()&&!used.contains(&p.id)","mha_valid_collection_name(&p.title)&&p.tracks.len()>1&&!used.contains(&p.id)")
s=change(s,"let cards=mha_sample(lists.len(),12,seed.rotate_left(9)^stamp.5)","let cards=mha_sample(lists.len(),40,seed.rotate_left(9)^stamp.5)")
s=change(s,"            let v:Feed=std::sync::Arc::new(order.into_iter().map(|i|feed[i].clone()).collect());","            let mut ordered:Vec<_>=order.into_iter().map(|i|feed[i].clone()).collect();\n            ordered.sort_by_key(|s|match s{MhaHomeShelf::Cards(\"mha-lists\",_,_)=>0,MhaHomeShelf::Cards(\"mha-mixes\",_,_)=>1,_=>2});\n            let v:Feed=std::sync::Arc::new(ordered);")
s=change(s,"    mha_tiles(ui,4,cards.len(),|ui,i,r|{\n        let (id,title,thumbs)=&cards[i];","    if super::mha_native::mha_car(){\n        let compact=cards.iter().map(|(id,title,thumbs)|Card{title:title.clone(),subtitle:String::new(),thumbs:thumbs.clone(),target:Target::Playlist(id.clone()),round:false,links:Vec::new()}).collect::<Vec<_>>();\n        let split=compact.len().div_ceil(2);card_row(ui,\"car-lib-lists-a\",\"Tus listas\",&compact[..split],&mut app.actions);card_row(ui,\"car-lib-lists-b\",\"Más listas\",&compact[split..],&mut app.actions);return;\n    }\n    mha_tiles(ui,4,cards.len(),|ui,i,r|{\n        let (id,title,thumbs)=&cards[i];")
s=change(s,"    mha_tiles(ui,if artists{5}else{4},visible.len(),|ui,i,r|{\n        let p=visible[i];","    if super::mha_native::mha_car(){\n        let compact=visible.iter().map(|p|Card{title:p.title.clone(),subtitle:String::new(),thumbs:p.thumbs.clone(),target:Target::Playlist(p.id.clone()),round:artists,links:Vec::new()}).collect::<Vec<_>>();\n        let split=compact.len().div_ceil(2);card_row(ui,\"car-lib-collection-a\",if artists{\"Artistas\"}else{\"Álbumes\"},&compact[..split],&mut app.actions);card_row(ui,\"car-lib-collection-b\",\"\",&compact[split..],&mut app.actions);return;\n    }\n    mha_tiles(ui,if artists{5}else{4},visible.len(),|ui,i,r|{\n        let p=visible[i];")
s=change(s,"    let rows = Rows::new(app, now);\n    let Some(e) = &app.explore else { return };","    #[cfg(target_os=\"android\")]\n    if super::mha_native::mha_car(){\n        let Some(e)=&app.explore else{return};\n        let charts=e.charts.clone();let albums=e.new_albums.clone();\n        let groups=e.moods.iter().map(|g|(g.title.clone(),g.moods.iter().map(|m|(m.title.clone(),m.params.clone())).collect())).collect();\n        mobile_mood_previews(app,ui,groups,now);\n        card_row(ui,\"car-charts\",\"Listas y tendencias\",&charts,&mut app.actions);\n        card_row(ui,\"car-new-albums\",\"Álbumes nuevos\",&albums,&mut app.actions);return;\n    }\n    let rows = Rows::new(app, now);\n    let Some(e) = &app.explore else { return };")
s=change(s,"            ui.add_space(8.0);super::mha_native::mha_lyrics_screen_settings(ui);","            ui.add_space(8.0);super::mha_native::mha_layout_settings(ui);\n            if ui.add_enabled(!crate::downloads::scanning(),egui::Button::new(\"Preparar biblioteca para transferir\")).clicked(){std::thread::spawn(crate::downloads::mha_backup_now);app.toast(\"Guardando respaldo portátil. Copia la carpeta completa cuando termine.\".to_owned());}\n            ui.label(\"Copia también .music-mha y .music-mha-library.json. No borres la biblioteca de origen.\");\n            ui.add_space(8.0);super::mha_native::mha_lyrics_screen_settings(ui);")
p.write_text(s)
p=root/"src/ui/widgets.rs";s=p.read_text()
s=change(s,"    let mut res = (false, false);\n    let look = &crate::preset::active().app;\n    ui.add_space(26.0);","    #[cfg(target_os=\"android\")]\n    let arrows=if super::mha_native::mha_car(){None}else{arrows};\n    let mut res = (false, false);\n    let look = &crate::preset::active().app;\n    ui.add_space(26.0);")
p.write_text(s)
p=root/"src/ui/nowplaying.rs";s=p.read_text()
s=change(s,"    if !app.mobile_inline_player() && (content.height()<120.0 || (content.width()>content.height()*1.65 && app.np_tab==NpTab::Art)){","    if super::mha_native::mha_car() || (!app.mobile_inline_player() && (content.height()<120.0 || (content.width()>content.height()*1.65 && app.np_tab==NpTab::Art))){")
s=change(s,"    let listed_video=app.current().is_some_and(|t|t.has_video());","    let listed_video=app.current().is_some_and(|t|t.has_video());")
s=change(s,"    let video_on=app.shown_video().is_some();","    let video_on=app.shown_video().is_some();")
s=change(s,"fn mobile_np_content(app: &mut App, ui: &mut Ui, content: Rect, track: &crate::model::Track, video: Option<&crate::model::Track>, now:f64) {","fn mobile_np_content(app: &mut App, ui: &mut Ui, content: Rect, track: &crate::model::Track, video: Option<&crate::model::Track>, now:f64) {\n    if app.np_tab==NpTab::Art&&video.is_some(){\n        let v=video.unwrap().clone();let r=Rect::from_min_size(pos2(content.right()-142.0,content.top()+4.0),vec2(138.0,34.0));\n        let title=if crate::video::mha_local_stream(&v.id).is_some(){\"Video guardado\"}else{\"Guardar video offline\"};\n        if ui.put(r,egui::Button::new(title)).clicked()&&crate::video::mha_local_stream(&v.id).is_none(){let song=app.current().cloned().unwrap_or_else(||v.clone());app.backend.mha_queue_video(song,v,app.video_quality.min(720));app.toast(\"Video en cola experimental (solo contenido autorizado).\".to_owned());}\n    }")
p.write_text(s)
p=root/"src/downloads.rs";s=p.read_text()
s=change(s,"    {mha_backup_mark(&self::folder());crate::mha_portable::start();}","    {let root=self::folder();*MHA_BACKUP_ROOT.lock().unwrap()=None;crate::mha_portable::start();if mha_backup_path(&root).is_file()||root.join(\".music-mha/biblioteca.sqlite\").is_file(){scan_existing();}else{mha_backup_mark(&root);}}")
s=change(s,"    for e in index.values_mut(){if let Ok(relative)=e.path.strip_prefix(&root){e.path=relative.to_owned();}}","    index.retain(|_,e|e.path.starts_with(&root));\n    for e in index.values_mut(){if let Ok(relative)=e.path.strip_prefix(&root){e.path=relative.to_owned();}}")
s=change(s,"    paths.iter().filter_map(|p|std::fs::metadata(p).ok().map(|m|m.len())).fold(0,u64::saturating_add)","    let audio=paths.iter().filter_map(|p|std::fs::metadata(p).ok().map(|m|m.len())).fold(0,u64::saturating_add);\n    #[cfg(target_os=\"android\")]\n    {return audio.saturating_add(crate::video::mha_video_bytes());}\n    #[cfg(not(target_os=\"android\"))]\n    audio")
p.write_text(s)
p=root/"src/video.rs";s=p.read_text()
s=change(s,"            let got = self.rt.block_on(async {\n                if self.resp.is_none() {","            #[cfg(target_os=\"android\")]\n            if let Some(path)=self.url.borrow().strip_prefix(\"mha-local-video:\"){\n                use std::io::{Read,Seek,SeekFrom};let mut f=std::fs::File::open(path)?;f.seek(SeekFrom::Start(at))?;\n                let remaining=(self.to-at+1).min(1024*1024) as usize;let mut bytes=vec![0;remaining];f.read_exact(&mut bytes)?;buf.extend_from_slice(&bytes);return Ok(true);\n            }\n            let got = self.rt.block_on(async {\n                if self.resp.is_none() {")
s+="\n#[cfg(target_os=\"android\")]\nfn mha_video_dir()->std::path::PathBuf{crate::mha_portable::root().join(\"videos\")}\n#[cfg(target_os=\"android\")]\nfn mha_video_key(id:&str)->String{use sha2::{Digest,Sha256};format!(\"{:x}\",Sha256::digest(id.as_bytes()))}\n#[cfg(target_os=\"android\")]\nfn mha_video_meta(id:&str)->std::path::PathBuf{mha_video_dir().join(format!(\"{}.json\",mha_video_key(id)))}\n#[cfg(target_os=\"android\")]\npub fn mha_video_bytes()->u64{\n    std::fs::read_dir(mha_video_dir()).into_iter().flatten().filter_map(Result::ok).filter(|e|e.path().extension().is_some_and(|x|x==\"mp4\")).filter_map(|e|e.metadata().ok().map(|m|m.len())).fold(0,u64::saturating_add)\n}\n#[cfg(target_os=\"android\")]\npub fn mha_local_stream(id:&str)->Option<VideoStream>{\n    let v:serde_json::Value=serde_json::from_slice(&std::fs::read(mha_video_meta(id)).ok()?).ok()?;\n    let p=mha_video_dir().join(format!(\"{}.mp4\",mha_video_key(id)));\n    if p.metadata().ok()?.len()!=v[\"size\"].as_u64()?{return None}\n    Some(VideoStream{url:format!(\"mha-local-video:{}\",p.display()),width:v[\"width\"].as_u64()? as u32,height:v[\"height\"].as_u64()? as u32,init_end:v[\"init_end\"].as_u64()?,index:(v[\"index_start\"].as_u64()?,v[\"index_end\"].as_u64()?)})\n}\n#[cfg(target_os=\"android\")]\npub fn mha_saved_pair(song:&str)->Option<crate::ytm::MusicVideo>{\n    let p=mha_video_dir().join(format!(\"pair-{}.json\",mha_video_key(song)));\n    let v:crate::model::Track=serde_json::from_slice(&std::fs::read(p).ok()?).ok()?;\n    mha_local_stream(&v.id)?;\n    Some(crate::ytm::MusicVideo{video:v,offset_ms:0})\n}\n#[cfg(target_os=\"android\")]\npub fn mha_save_pair(song:&str,video:&crate::model::Track)->anyhow::Result<()>{\n    let p=mha_video_dir().join(format!(\"pair-{}.json\",mha_video_key(song)));\n    crate::mha_portable::atomic(&p,&serde_json::to_vec(video)?)?;Ok(())\n}\n#[cfg(target_os=\"android\")]\npub fn mha_save_offline(stream:&VideoStream,http:&reqwest::Client,id:&str,ticket:u64,root:&std::path::Path)->anyhow::Result<()>{\n    use std::io::Write;\n    if mha_local_stream(id).is_some(){return Ok(())}\n    let dir=root.join(\"videos\");std::fs::create_dir_all(&dir)?;\n    let key=mha_video_key(id);let path=dir.join(format!(\"{key}.mp4\"));let tmp=dir.join(format!(\"{key}.part\"));\n    let rt=tokio::runtime::Builder::new_current_thread().enable_all().build()?;\n    let url=RefCell::new(stream.url.clone());\n    let download=|from:u64,to:u64|Download{rt:&rt,http,url:&url,from,to,resp:None,tries:0};\n    let result=(||->anyhow::Result<()>{\n        crate::backend::mha_video_checkpoint(ticket)?;\n        anyhow::ensure!(stream.index.1<8*1024*1024,\"Video index too large\");\n        let head=download(0,stream.index.1).all()?;\n        anyhow::ensure!(head.len() as u64==stream.index.1+1,\"Incomplete video header\");\n        let index=head.get(stream.index.0 as usize..).ok_or_else(||anyhow::anyhow!(\"short video index\"))?;\n        let fragments=find(index,&[\"sidx\"]).and_then(|s|parse_index(s,stream.index.1+1)).ok_or_else(||anyhow::anyhow!(\"missing video index\"))?;\n        let last=fragments.last().ok_or_else(||anyhow::anyhow!(\"empty video index\"))?;\n        let size=last.offset.checked_add(last.size as u64).ok_or_else(||anyhow::anyhow!(\"invalid video size\"))?;\n        anyhow::ensure!(size>head.len() as u64&&size<2_000_000_000,\"Unsupported video size\");\n        anyhow::ensure!(crate::downloads::used_bytes().saturating_add(size)<=crate::downloads::limit_gb()*1_000_000_000,\"Music Mha: límite de almacenamiento alcanzado\");\n        let mut file=std::fs::File::create(&tmp)?;file.write_all(&head)?;let mut at=head.len() as u64;\n        while at<size{\n            crate::backend::mha_video_checkpoint(ticket)?;\n            anyhow::ensure!(crate::mha_portable::root()==root,\"Download folder changed\");\n            let end=(at+1024*1024).min(size)-1;let bytes=download(at,end).all()?;\n            anyhow::ensure!(bytes.len() as u64==end-at+1,\"Incomplete video range\");\n            file.write_all(&bytes)?;at=end+1;\n            crate::backend::mha_video_progress(at,size);\n        }\n        file.sync_all()?;drop(file);crate::backend::mha_video_checkpoint(ticket)?;\n        anyhow::ensure!(crate::mha_portable::root()==root,\"Download folder changed\");\n        std::fs::rename(&tmp,&path)?;\n        let meta=serde_json::json!({\"width\":stream.width,\"height\":stream.height,\"init_end\":stream.init_end,\"index_start\":stream.index.0,\"index_end\":stream.index.1,\"size\":size});\n        crate::mha_portable::atomic(&dir.join(format!(\"{key}.json\")),&serde_json::to_vec(&meta)?)?;\n        Ok(())\n    })();\n    if result.is_err(){let _=std::fs::remove_file(&tmp);}\n    result\n}\n"
p.write_text(s)
p=root/"src/backend.rs";s=p.read_text()
s=change(s,"                Req::VideoStream { video_id, max_height } => {\n                    let found = async {","                Req::VideoStream { video_id, max_height } => {\n                    #[cfg(target_os=\"android\")]\n                    if let Some(stream)=crate::video::mha_local_stream(&video_id){return Ok(Some(Resp::VideoStream{video_id,max_height,stream:Some(stream)}));}\n                    let found = async {")
s=change(s,"                Req::MusicVideo(song) => Resp::MusicVideo { video: self.music_video(&song).await?, song: song.id },","                Req::MusicVideo(song) => {\n                    #[cfg(target_os=\"android\")]\n                    if let Some(video)=crate::video::mha_saved_pair(&song.id){return Ok(Some(Resp::MusicVideo{video:Some(video),song:song.id}));}\n                    Resp::MusicVideo { video: self.music_video(&song).await?, song: song.id }\n                },")
s=change(s,"            \"downloads_cancel\"=>{\n                let keys:Vec<_>=q.runs.iter().map(|r|r.key.clone()).collect();","            \"downloads_cancel\"=>{\n                MHA_VIDEO_CANCEL.fetch_add(1,std::sync::atomic::Ordering::Relaxed);\n                let keys:Vec<_>=q.runs.iter().map(|r|r.key.clone()).collect();")
s+="\n#[cfg(target_os=\"android\")]\nstatic MHA_VIDEO_CANCEL:std::sync::atomic::AtomicU64=std::sync::atomic::AtomicU64::new(0);\n#[cfg(target_os=\"android\")]\nstatic MHA_VIDEO_BUSY:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(false);\n#[cfg(target_os=\"android\")]\nstatic MHA_VIDEO_STATUS:std::sync::LazyLock<std::sync::Mutex<String>>=std::sync::LazyLock::new(||std::sync::Mutex::new(String::new()));\n#[cfg(target_os=\"android\")]\npub fn mha_video_status()->String{MHA_VIDEO_STATUS.lock().unwrap().clone()}\n#[cfg(target_os=\"android\")]\npub fn mha_video_progress(at:u64,total:u64){*MHA_VIDEO_STATUS.lock().unwrap()=format!(\"Video: {}% · {:.1}/{:.1} MB\",at.saturating_mul(100)/total.max(1),at as f64/1e6,total as f64/1e6);}\n#[cfg(target_os=\"android\")]\npub fn mha_video_checkpoint(ticket:u64)->anyhow::Result<()>{\n    use std::sync::atomic::Ordering;\n    while MHA_DOWNLOAD_PAUSED.load(Ordering::Relaxed)&&ticket==MHA_VIDEO_CANCEL.load(Ordering::Relaxed){std::thread::sleep(std::time::Duration::from_millis(200));}\n    anyhow::ensure!(ticket==MHA_VIDEO_CANCEL.load(Ordering::Relaxed),\"Video cancelado\");Ok(())\n}\n#[cfg(target_os=\"android\")]\nimpl Backend{\n    pub fn mha_queue_video(&self,song:Track,video:Track,height:u32){\n        use std::sync::atomic::Ordering;\n        if MHA_VIDEO_BUSY.swap(true,Ordering::AcqRel){*MHA_VIDEO_STATUS.lock().unwrap()=\"Ya hay un video en proceso\".into();return}\n        let ticket=MHA_VIDEO_CANCEL.load(Ordering::Relaxed);let this=self.clone();\n        *MHA_VIDEO_STATUS.lock().unwrap()=\"Preparando audio y video…\".into();\n        self.rt.spawn(async move{\n            let result: anyhow::Result<()>=async{\n                let root=crate::mha_portable::root();\n                if !crate::downloads::path(&video.id).is_some(){this.download(&video,None,true,None).await?;}\n                anyhow::ensure!(ticket==MHA_VIDEO_CANCEL.load(Ordering::Relaxed),\"Video cancelado\");\n                if crate::video::mha_local_stream(&video.id).is_none(){\n                    let mut last=None;\n                    for _ in 0..2{\n                        anyhow::ensure!(ticket==MHA_VIDEO_CANCEL.load(Ordering::Relaxed),\"Video cancelado\");\n                        let vd=this.api.visitor_data(false).await?;\n                        let stream=innertube::video_stream(&this.http(),&video.id,&vd,height as u64).await?;\n                        let http=this.http();let id=video.id.clone();let dest=root.clone();\n                        match tokio::task::spawn_blocking(move||crate::video::mha_save_offline(&stream,&http,&id,ticket,&dest)).await?{\n                            Ok(())=>{last=None;break},Err(e)=>{last=Some(e);}\n                        }\n                    }\n                    if let Some(e)=last{return Err(e)}\n                }\n                anyhow::ensure!(crate::mha_portable::root()==root,\"Download folder changed\");\n                crate::video::mha_save_pair(&song.id,&video)?;\n                Ok(())\n            }.await;\n            match result{Ok(())=>{*MHA_VIDEO_STATUS.lock().unwrap()=\"Video guardado para reproducción offline\".into();crate::mha_diag::event(\"video_download\",\"saved\");},Err(e)=>{*MHA_VIDEO_STATUS.lock().unwrap()=format!(\"Video no guardado: {}\",mha_failure(&e));crate::mha_diag::event(\"video_download_error\",mha_failure(&e));}}\n            MHA_VIDEO_BUSY.store(false,Ordering::Release);this.wake();\n        });\n    }\n}\n"
p.write_text(s)
p=root/"src/ui/pages.rs";s=p.read_text()
s=change(s,"            ui.add_space(8.0);super::mha_native::mha_layout_settings(ui);","            ui.add_space(8.0);super::mha_native::mha_layout_settings(ui);\n            let video_status=crate::backend::mha_video_status();if !video_status.is_empty(){ui.label(video_status);ui.horizontal_wrapped(|ui|{if ui.button(\"Pausar\").clicked(){app.backend.mha_download_control(\"downloads_pause\");}if ui.button(\"Continuar\").clicked(){app.backend.mha_download_control(\"downloads_resume\");}if ui.button(\"Cancelar\").clicked(){app.backend.mha_download_control(\"downloads_cancel\");}});}\n            ui.label(\"Video offline experimental: abre un videoclip autorizado y selecciona Guardar video offline.\");")
p.write_text(s)

# Music Mha 0.5.2: full-width compact CarBox UI.
p=root/"Cargo.toml";s=p.read_text()
s=change(s,'\nversion = "0.5.0"\n','\nversion = "0.5.2"\n')
p.write_text(s)
p=root/"src/ui/mha_native.rs";s=p.read_text()
s+='\npub(super) fn mha_car_lyrics_scale()->f32{0.85}\n'
p.write_text(s)
p=root/"src/ui/mod.rs";s=p.read_text()
s=change(s,'return if self.mobile_inline_player() { 0.0 } else if self.np_open && self.current().is_some() { 128.0 } else { 76.0 };','''#[cfg(target_os="android")]
            if mha_native::mha_car(){return if self.current().is_none(){0.0}else if self.np_open{92.0}else{51.0};}
            return if self.mobile_inline_player() { 0.0 } else if self.np_open && self.current().is_some() { 128.0 } else { 76.0 };''')
s=change(s,'if !self.fullscreen && !self.mobile_inline_player() {\n            let pages','if !self.fullscreen && !self.mobile_inline_player() && self.bar_height()>0.0 {\n            let pages')
s=change(s,'top: 26, bottom: 0','top: { #[cfg(target_os="android")] { if mha_native::mha_car(){6}else{26} } #[cfg(not(target_os="android"))] {26} }, bottom: 0')
s=change(s,'                        ui.add_space(6.0);\n                        ui.scope_builder(egui::UiBuilder::new().scope_id(egui::Id::unique("main-page"))','                        ui.add_space(if mha_native::mha_car(){2.0}else{6.0});\n                        ui.scope_builder(egui::UiBuilder::new().scope_id(egui::Id::unique("main-page"))')
s=s.replace('if cfg!(target_os = "android") { 68.0 } else { 0.0 }','if cfg!(target_os = "android") { #[cfg(target_os="android")] {if mha_native::mha_car(){48.0}else{68.0}} #[cfg(not(target_os="android"))] {68.0} } else { 0.0 }')
p.write_text(s)
p=root/"src/ui/shell.rs";s=p.read_text()
# Compact search and transport geometry: preserve the original controls and their handlers.
s=change(s,'    let (r,_) = ui.allocate_exact_size(vec2(w,46.0),Sense::hover());','    let h=if super::mha_native::mha_car(){36.0}else{46.0};\n    let (r,_) = ui.allocate_exact_size(vec2(w,h),Sense::hover());')
s=s.replace('vec2(38.0,44.0)','vec2(38.0,h-2.0)').replace('vec2(40.0,44.0)','vec2(40.0,h-2.0)')
# Limit compact bar changes to the Android player function.
a=s.index('pub fn mobile_player('); b=s.index('\n}',a)+2
t=s[a:b]
t=t.replace('    let r=ui.max_rect();','    let r=ui.max_rect();\n    let car=super::mha_native::mha_car();')
t=t.replace('let y=r.top()+15.0;','let y=r.top()+if car{10.0}else{15.0};')
t=t.replace('vec2(45.0,45.0)','Vec2::splat(if car{33.0}else{45.0})')
t=t.replace('y+5.0','y+2.0').replace('y+56.0','r.bottom()').replace('y+8.0','y+if car{2.0}else{8.0}').replace('y+28.0','y+if car{18.0}else{28.0}').replace('vec2(control,49.0)','vec2(control,if car{36.0}else{49.0})')
s=s[:a]+t+s[b:]
a=s.index('fn mobile_full_transport(');b=s.index('\n}',a)+2;t=s[a:b]
t=t.replace('    let r = ui.max_rect().shrink2','    let car=super::mha_native::mha_car();\n    let r = ui.max_rect().shrink2')
t=t.replace('let y=r.top()+73.0;','let y=r.top()+if car{65.0}else{73.0};').replace('w.min(62.0)','w.min(if car{44.0}else{62.0})').replace('vec2(w.min(52.0),52.0)','vec2(w.min(52.0),if car{44.0}else{52.0})')
s=s[:a]+t+s[b:]
p.write_text(s)
p=root/"src/ui/pages.rs";s=p.read_text()
# Single two-row shelf, shared horizontal scrolling. Draw only visible cards.
a=s.index("fn mha_car_shelf<'a>");b=s.index('\n}',a)+2
s=s[:a]+r'''fn mha_car_shelf<'a>(ui:&mut Ui,id:&str,title:&str,n:usize,item:impl Fn(usize)->&'a Card,acts:&mut Vec<Action>){
    if n==0{return}
    if !title.is_empty(){ui.label(RichText::new(title).font(theme::bold(16.0)).color(theme::text()));}
    let h=ui.available_height().min(ui.ctx().content_rect().height()-120.0);
    let side=((h-52.0)*0.5-17.0).clamp(40.0,100.0).min((ui.available_width()/3.0).max(40.0));
    let rows=if n>1{2}else{1};
    egui::ScrollArea::horizontal().id_salt(("mha-car-shelf",id)).auto_shrink([false,true]).show(ui,|ui|{
        ui.horizontal(|ui|{
            ui.spacing_mut().item_spacing.x=8.0;
            for column in 0..n.div_ceil(rows){
                ui.vertical(|ui|{
                    ui.spacing_mut().item_spacing.y=3.0;
                    for row in 0..rows{
                        let i=column*rows+row;if i>=n{break}
                        let c=item(i);
                        let (r,hit)=ui.allocate_exact_size(vec2(side,side+18.0),Sense::click());
                        if !ui.is_rect_visible(r){continue}
                        let art=Rect::from_min_size(r.min,Vec2::splat(side));
                        widgets::paint_cover(ui,art,&c.thumbs,if c.round{side/2.0}else{4.0},1.0);
                        widgets::text_at_elided(ui,pos2(r.left(),art.bottom()+2.0),&c.title,theme::regular(11.0),theme::text(),side);
                        if hit.clicked(){acts.push(Action::Open(c.target.clone()));}
                        hit.context_menu(|ui|widgets::card_menu_contents(ui,c,false,None,acts));
                    }
                });
            }
        });
    });
}'''+s[b:]
s=s.replace('let split=compact.len().div_ceil(2);card_row(ui,"car-lib-lists-a","Tus listas",&compact[..split],&mut app.actions);card_row(ui,"car-lib-lists-b","Más listas",&compact[split..],&mut app.actions);','card_row(ui,"car-lib-lists","Tus listas",&compact,&mut app.actions);')
s=s.replace('let split=compact.len().div_ceil(2);card_row(ui,"car-lib-collection-a",if artists{"Artistas"}else{"Álbumes"},&compact[..split],&mut app.actions);card_row(ui,"car-lib-collection-b","",&compact[split..],&mut app.actions);','card_row(ui,"car-lib-collection",if artists{"Artistas"}else{"Álbumes"},&compact,&mut app.actions);')
s=change(s,'    let art_side = if mobile { (header_w * 0.68).min(236.0).max(1.0) } else { 232.0 };','''    #[cfg(target_os="android")] let car=super::mha_native::mha_car();
    #[cfg(not(target_os="android"))] let car=false;
    let art_side = if car{(header_w*0.18).clamp(54.0,100.0)}else if mobile { (header_w * 0.68).min(236.0).max(1.0) } else { 232.0 };''')
s=change(s,'let header_layout = if mobile {','let header_layout = if mobile && !car {')
s=change(s,'let full = if mobile { header_w } else { ui.available_width() };','let full = if mobile && !car { header_w } else { ui.available_width() };')
s=change(s,'if mobile { 25.0 } else { look.app.header_title_px }','if car{19.0}else if mobile { 25.0 } else { look.app.header_title_px }')
s=change(s,'    let w=((ui.available_width()-2.0*gap)/3.0).max(1.0);','    let cols=if super::mha_native::mha_car(){4}else{3};\n    let w=((ui.available_width()-(cols-1) as f32*gap)/cols as f32).max(1.0);')
s=change(s,'for line in tabs.chunks(3)','for line in tabs.chunks(cols)')
s=change(s,'let (r,hit)=ui.allocate_exact_size(vec2(w,61.0),Sense::click());','let car=super::mha_native::mha_car();\n                let (r,hit)=ui.allocate_exact_size(vec2(w,if car{43.0}else{61.0}),Sense::click());')
s=s.replace('r.top()+20.0),glyph,22.0','r.top()+if car{13.0}else{20.0}),glyph,if car{17.0}else{22.0}').replace('r.top()+38.0),g,theme::text()','r.top()+if car{25.0}else{38.0}),g,theme::text()')
s=change(s,'let narrow = region.width() < SETTINGS_NARROW;','let narrow = region.width() < SETTINGS_NARROW && { #[cfg(target_os="android")] { !super::mha_native::mha_car() || region.width()<450.0 } #[cfg(not(target_os="android"))] {true} };')
p.write_text(s)
p=root/"src/ui/nowplaying.rs";s=p.read_text()
s=change(s,'    if super::mha_native::mha_car() || (!app.mobile_inline_player() && (content.height()<120.0 || (content.width()>content.height()*1.65 && app.np_tab==NpTab::Art))){',r'''    if super::mha_native::mha_car() && app.np_tab==NpTab::Lyrics{
        let r=content.shrink2(vec2(12.0,4.0));
        let mut child=ui.new_child(egui::UiBuilder::new().max_rect(r));
        child.set_clip_rect(r.intersect(ui.clip_rect()));
        lyrics_panel(app,&mut child,r,now,true);return;
    }
    if super::mha_native::mha_car() && app.np_tab==NpTab::Art && video.is_none(){
        let side=(content.height()-12.0).min(content.width()*0.36).max(1.0);
        let art=Rect::from_min_size(pos2(content.left()+6.0,content.center().y-side/2.0),Vec2::splat(side));
        widgets::paint_cover(ui,art,&track.thumbs,6.0,1.0);
        let info=Rect::from_min_max(pos2(art.right()+14.0,content.top()+4.0),content.max-vec2(6.0,0.0));
        let mut child=ui.new_child(egui::UiBuilder::new().max_rect(info).layout(egui::Layout::top_down(egui::Align::Min)));
        child.set_clip_rect(info.intersect(ui.clip_rect()));
        child.set_max_width(info.width());
        child.label(egui::RichText::new(&track.title).font(theme::bold(20.0)).color(theme::text()));
        child.label(egui::RichText::new(track.artist_line()).font(theme::regular(14.0)).color(theme::text_dim()));
        if info.height()>100.0 {mobile_song_actions(app,&mut child,track);}
        return;
    }
    if super::mha_native::mha_car() || (!app.mobile_inline_player() && (content.height()<120.0 || (content.width()>content.height()*1.65 && app.np_tab==NpTab::Art))){''')
s=change(s,'let own = karaoke::Own { scale: app.lyric_prefs.text_scale,','''let scale=app.lyric_prefs.text_scale;
    #[cfg(target_os="android")]
    let scale=if super::mha_native::mha_car(){scale*super::mha_native::mha_car_lyrics_scale()*(rect.height()/210.0).clamp(0.5,1.0)}else{scale};
    let own = karaoke::Own { scale,''')
p.write_text(s)


# Full-width mode, native media keys and streaming ZIP export.
p=root/"src/ui/pages.rs";s=p.read_text()
s=change(s,'            ui.add_space(8.0);super::mha_native::mha_layout_settings(ui);','            ui.add_space(8.0);\n            if ui.button("Respaldo ZIP").clicked(){crate::downloads::mha_zip_backup();}\n            ui.label(crate::downloads::mha_zip_status());\n            if ui.button("Cancelar ZIP").clicked(){crate::downloads::mha_zip_cancel();}')
s=change(s,'fn settings_appearance(app: &mut App, ui: &mut Ui) {','fn settings_appearance(app: &mut App, ui: &mut Ui) {\n    #[cfg(target_os="android")]\n    super::mha_native::mha_layout_settings(ui);')
s=change(s,'        else if dl.clicked()&&n>0{app.actions.push(Action::DownloadMany(Some(Target::Playlist(id.to_owned())),p.title.clone(),Some(p.tracks.clone())));}','        if dl.clicked()&&n>0{app.actions.push(Action::DownloadMany(Some(Target::Playlist(id.to_owned())),p.title.clone(),Some(p.tracks.clone())));}')
# Local playlist header must also fit the landscape viewport.
a=s.index('fn mha_local_collection(');b=s.index('\n#[cfg(target_os="android")]',a);t=s[a:b]
t=t.replace('let side=(ui.available_width()*0.68).min(225.0);','let car=super::mha_native::mha_car();let side=if car{(ui.available_width()*0.15).clamp(48.0,86.0)}else{(ui.available_width()*0.68).min(225.0)};')
t=t.replace('ui.vertical_centered(|ui|{','ui.with_layout(if car{egui::Layout::left_to_right(egui::Align::Center)}else{egui::Layout::top_down(egui::Align::Center)},|ui|{',1)
t=t.replace('        ui.label(RichText::new(&p.title).font(theme::bold(25.0)));\n        ui.label(RichText::new(format!("{n} canciones · {done} descargadas")).color(theme::text_dim()));','        ui.vertical(|ui|{ui.label(RichText::new(&p.title).font(theme::bold(if car{18.0}else{25.0})));ui.label(RichText::new(format!("{n} canciones · {done} descargadas")).color(theme::text_dim()));});')
s=s[:a]+t+s[b:]
p.write_text(s)
p=root/"src/ui/actions.rs";s=p.read_text()
s=change(s,'            Action::DownloadMany(target, title, tracks) => {','''            Action::DownloadMany(target, title, tracks) => {
                #[cfg(target_os="android")]
                if matches!(&target,Some(Target::Playlist(_) | Target::Album(_))) && !super::mha_native::mha_zip_bypass(){
                    super::mha_native::mha_zip_choice(target,title,tracks);return;
                }''')
p.write_text(s)
p=root/"src/ui/mod.rs";s=p.read_text()
s=change(s,'        mha_local::dialog(self,&ctx);','        mha_local::dialog(self,&ctx);\n        #[cfg(target_os="android")]\n        mha_native::mha_zip_dialog(self,&ctx);')
p.write_text(s)
p=root/"src/ui/mha_native.rs";s=p.read_text()
s+=r'''
type MhaZipChoice=(Option<crate::model::Target>,String,Option<Vec<crate::model::Track>>);
static MHA_ZIP_CHOICE:std::sync::Mutex<Option<MhaZipChoice>>=std::sync::Mutex::new(None);
static MHA_ZIP_BYPASS:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(false);
pub(super) fn mha_zip_bypass()->bool{MHA_ZIP_BYPASS.load(std::sync::atomic::Ordering::Relaxed)}
pub(super) fn mha_zip_choice(t:Option<crate::model::Target>,name:String,tracks:Option<Vec<crate::model::Track>>){*MHA_ZIP_CHOICE.lock().unwrap()=Some((t,name,tracks));}
pub(super) fn mha_zip_dialog(app:&mut App,ctx:&egui::Context){
    if MHA_ZIP_CHOICE.lock().unwrap().is_none(){return}
    let mut pick=0;
    let modal=egui::Modal::new(egui::Id::new("mha-zip-choice")).show(ctx,|ui|{
        ui.set_min_width(220.0);ui.heading("Descargar colección");
        if ui.button("Normal").clicked(){pick=1;}
        if ui.button("ZIP").clicked(){pick=2;}
    });
    if pick==0{if modal.should_close(){MHA_ZIP_CHOICE.lock().unwrap().take();}return}
    let Some((target,title,tracks))=MHA_ZIP_CHOICE.lock().unwrap().take()else{return};
    if pick==2 {
        if let Some(crate::model::Target::Playlist(id) | crate::model::Target::Album(id))=&target{
            if let Some(o)=app.opened(id){let _=crate::mha_art::collection_thumbs(id,&o.c.thumbs,&o.c.tracks);}
            if !crate::downloads::mha_zip_begin(id.clone(),title.clone()){app.toast("Ya hay un respaldo ZIP en proceso.".to_owned());return;}
            if let Some(ts)=tracks.as_ref(){
                if crate::downloads::all_listed(ts){crate::downloads::mha_zip_resolved(id,ts.clone());return;}
                if id.starts_with("mha:"){crate::downloads::mha_zip_resolved(id,ts.clone());}
            }
            app.toast("Preparando canciones para el ZIP.".to_owned());
        }
    }
    MHA_ZIP_BYPASS.store(true,std::sync::atomic::Ordering::Relaxed);
    app.apply(Action::DownloadMany(target,title,tracks));
    MHA_ZIP_BYPASS.store(false,std::sync::atomic::Ordering::Relaxed);
}
'''
# Transport commands also work when Android forwards physical key events to the activity.
s=change(s,'                "prev"=>app.prev(),"next"=>app.next(),','                "prev"=>app.prev(),"next"=>app.next(),\n                "toggle"=>app.toggle(),')
p.write_text(s)
p=root/"src/backend.rs";s=p.read_text()
s=change(s,'        if let Some(Target::Playlist(id))=&target {\n            if let Err(e)=crate::mha_library::register(id,&title,mha_original,Vec::new())','        if let Some(Target::Album(id))=&target {crate::downloads::mha_zip_resolved(id,mha_original.clone());}\n        if let Some(Target::Playlist(id))=&target {\n            crate::downloads::mha_zip_resolved(id,mha_original.clone());\n            if let Err(e)=crate::mha_library::register(id,&title,mha_original,Vec::new())')
p.write_text(s)
p=root/"src/downloads.rs";s=p.read_text()
s+=r'''
#[cfg(target_os="android")]
static MHA_ZIP_WAIT:Mutex<Option<(String,String)>>=Mutex::new(None);
#[cfg(target_os="android")]
static MHA_ZIP_ACTIVE:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(false);
#[cfg(target_os="android")]
fn mha_zip_write_status(v:&str){let _=std::fs::write(crate::data_dir().join("mha-zip-status.txt"),v);}
#[cfg(target_os="android")]
pub fn mha_zip_status()->String{std::fs::read_to_string(crate::data_dir().join("mha-zip-status.txt")).unwrap_or_default()}
#[cfg(target_os="android")]
fn mha_zip_acquire()->bool{
    let base=crate::data_dir();
    if base.join("mha-zip-active").exists()||MHA_ZIP_ACTIVE.swap(true,std::sync::atomic::Ordering::AcqRel){return false}
    let _=std::fs::remove_file(base.join("mha-zip-cancel"));true
}
#[cfg(target_os="android")]
pub fn mha_zip_cancel(){
    let base=crate::data_dir();let _=std::fs::write(base.join("mha-zip-cancel"),b"1");
    if MHA_ZIP_WAIT.lock().unwrap().take().is_some(){MHA_ZIP_ACTIVE.store(false,std::sync::atomic::Ordering::Release);mha_zip_write_status("ZIP cancelado");}
}
#[cfg(target_os="android")]
pub fn mha_zip_begin(id:String,title:String)->bool{
    if !mha_zip_acquire(){return false}
    *MHA_ZIP_WAIT.lock().unwrap()=Some((id,title));mha_zip_write_status("Preparando lista para ZIP…");true
}
#[cfg(target_os="android")]
fn mha_zip_finish_error(msg:&str){mha_zip_write_status(msg);MHA_ZIP_ACTIVE.store(false,std::sync::atomic::Ordering::Release);}
#[cfg(target_os="android")]
fn mha_zip_manifest(title:String,items:Vec<serde_json::Value>,tree:Option<std::path::PathBuf>){
    let base=crate::data_dir();
    let v=serde_json::json!({"title":title,"items":items,"tree":tree});
    if std::fs::write(base.join("mha-zip-request.tmp"),v.to_string()).and_then(|_|std::fs::rename(base.join("mha-zip-request.tmp"),base.join("mha-zip-request.json"))).is_err(){
        mha_zip_finish_error("No se pudo preparar ZIP");return
    }
    // Native picker owns the request until it is finished or cancelled.
    let _=std::fs::write(base.join("mha-zip-active"),b"1");
    MHA_ZIP_ACTIVE.store(false,std::sync::atomic::Ordering::Release);
    mha_zip_write_status("Selecciona dónde guardar el ZIP.");
}
#[cfg(target_os="android")]
fn mha_zip_entry(path:&std::path::Path,name:String)->serde_json::Value{serde_json::json!({"path":path,"name":name})}
#[cfg(target_os="android")]
pub fn mha_zip_resolved(id:&str,tracks:Vec<crate::model::Track>){
    let title={let mut w=MHA_ZIP_WAIT.lock().unwrap();if !w.as_ref().is_some_and(|x|x.0==id){return}w.take().unwrap().1};
    let collection_id=id.to_owned();
    std::thread::spawn(move||{
        if tracks.is_empty(){mha_zip_finish_error("La lista está vacía.");return}
        let began=std::time::Instant::now();
        loop{
            if crate::data_dir().join("mha-zip-cancel").exists(){mha_zip_finish_error("ZIP cancelado");return}
            let ready=tracks.iter().filter(|t|file_for(t).is_some_and(|p|p.is_file())).count();
            if ready==tracks.len(){
                mha_zip_write_status("Preparando portadas, letras e información…");
                match mha_zip_collection(&collection_id,&title,&tracks){
                    Ok(entries)=>mha_zip_manifest(title,entries,None),
                    Err(e)=>mha_zip_finish_error(&format!("No se pudo preparar ZIP: {e}")),
                }
                return
            }
            mha_zip_write_status(&format!("ZIP: {}/{} canciones disponibles",ready,tracks.len()));
            if began.elapsed()>std::time::Duration::from_secs(86400){mha_zip_finish_error("ZIP incompleto: faltan canciones. Reintenta las descargas.");return}
            std::thread::sleep(std::time::Duration::from_secs(3));
        }
    });
}
#[cfg(target_os="android")]
pub fn mha_zip_backup(){
    if !mha_zip_acquire(){mha_zip_write_status("Ya hay un ZIP en proceso.");return}
    std::thread::spawn(||{
        if scanning()||crate::mha_portable::busy(){mha_zip_finish_error("Espera a que termine la recuperación de biblioteca.");return}
        mha_backup_now();
        let root=folder();let mut entries=Vec::new();let mut seen=std::collections::HashSet::new();
        for t in all(){
            if let Some(p)=file_for(&t).filter(|p|p.is_file()){
                if let Ok(rel)=p.strip_prefix(&root){if seen.insert(p.clone()){entries.push(mha_zip_entry(&p,rel.to_string_lossy().into_owned()));}}
            }
        }
        let meta=root.join(".music-mha-library.json");
        if meta.is_file(){entries.push(mha_zip_entry(&meta,".music-mha-library.json".to_owned()));}
        let portable=crate::mha_portable::root();
        if entries.is_empty()&&!portable.is_dir(){mha_zip_finish_error("No hay descargas para respaldar.");return}
        mha_zip_manifest("Music Mha - Respaldo".to_owned(),entries,Some(portable));
    });
}
'''
p.write_text(s)
p=root/"mha-native/MhaActivity.java";s=p.read_text()
s=change(s,'        super.onActivityResult(req,code,data);','''        super.onActivityResult(req,code,data);
        if(req==749){mhaZipResult(code,data);return;}''')
s=change(s,'        if(file("mha-pick-folder").delete())pick();','''        if(file("mha-pick-folder").delete())pick();
        mhaZipPoll();''')
a=s.rfind('\n}')
s=s[:a]+r'''
    private JSONObject mhaZipJob;
    private boolean mhaZipRunning=false;
    private void mhaZipStatus(String message){try{MhaMediaService.atomic(file("mha-zip-status.txt"),message);}catch(Exception ignored){}}
    private void mhaZipDone(String message){
        mhaZipStatus(message);file("mha-zip-active").delete();file("mha-zip-request.json").delete();file("mha-zip-cancel").delete();
        mhaZipRunning=false;mhaZipJob=null;
    }
    private void mhaZipPoll(){
        if(mhaZipRunning||mhaZipJob!=null||!file("mha-zip-request.json").isFile())return;
        if(file("mha-zip-cancel").exists()){mhaZipDone("ZIP cancelado");return;}
        mhaZipJob=MhaMediaService.read(file("mha-zip-request.json"));
        if(mhaZipJob==null){mhaZipDone("Solicitud ZIP inválida");return;}
        file("mha-zip-request.json").delete();
        String name=mhaZipJob.optString("title","Music Mha").replaceAll("[^\\p{L}\\p{N} ._-]","_");
        try{startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT).setType("application/zip").addCategory(Intent.CATEGORY_OPENABLE).putExtra(Intent.EXTRA_TITLE,name+".zip"),749);}
        catch(Exception e){mhaZipDone("No se pudo abrir el explorador.");}
    }
    private void mhaZipCheck()throws IOException{if(file("mha-zip-cancel").exists())throw new IOException("Cancelado");}
    private void mhaZipFile(java.util.zip.ZipOutputStream zip,File src,String entry,byte[] buf,java.util.Set<String> names)throws Exception{
        mhaZipCheck();
        if(!src.isFile())throw new IOException("Archivo no disponible: "+src.getName());
        entry=entry.replace('\\','/');
        if(entry.startsWith("/")||entry.contains("../")||!names.add(entry))throw new IOException("Ruta ZIP no válida o duplicada");
        zip.putNextEntry(new java.util.zip.ZipEntry(entry));
        try(InputStream in=new BufferedInputStream(new FileInputStream(src),buf.length)){
            int n;while((n=in.read(buf))!=-1){mhaZipCheck();zip.write(buf,0,n);}
        }
        zip.closeEntry();
    }
    private void mhaZipTree(java.util.zip.ZipOutputStream zip,File root,File dir,String prefix,byte[] buf,java.util.Set<String> names)throws Exception{
        mhaZipCheck();File[] fs=dir.listFiles();if(fs==null)return;
        for(File f:fs){
            if(!f.getCanonicalPath().startsWith(root.getCanonicalPath()+File.separator)||java.nio.file.Files.isSymbolicLink(f.toPath()))continue;
            String name=prefix+"/"+f.getName();
            if(f.isDirectory())mhaZipTree(zip,root,f,name,buf,names);
            else if(f.isFile()&&!name.endsWith(".tmp")&&!name.endsWith("-shm")&&!name.endsWith("-wal"))mhaZipFile(zip,f,name,buf,names);
        }
    }
    private void mhaZipResult(int code,Intent data){
        if(code!=RESULT_OK||data==null||data.getData()==null||mhaZipJob==null){mhaZipDone("ZIP cancelado");return;}
        final Uri uri=data.getData();final JSONObject job=mhaZipJob;mhaZipRunning=true;
        new Thread(()->{
            String error=null;
            try(OutputStream raw=getContentResolver().openOutputStream(uri,"w")){
                if(raw==null)throw new IOException("Destino inaccesible");
                try(java.util.zip.ZipOutputStream zip=new java.util.zip.ZipOutputStream(new BufferedOutputStream(raw,1024*1024))){
                    zip.setLevel(java.util.zip.Deflater.NO_COMPRESSION);
                    byte[] buffer=new byte[1024*1024];java.util.Set<String> names=new java.util.HashSet<>();
                    org.json.JSONArray items=job.optJSONArray("items");
                    if(items!=null)for(int i=0;i<items.length();i++){
                        JSONObject item=items.getJSONObject(i);
                        mhaZipStatus("Escribiendo ZIP: "+(i+1)+"/"+items.length());
                        mhaZipFile(zip,new File(item.getString("path")),item.getString("name"),buffer,names);
                    }
                    String tree=job.optString("tree","");
                    if(!tree.isEmpty()&&!tree.equals("null")){File root=new File(tree);if(root.isDirectory())mhaZipTree(zip,root,root,".music-mha",buffer,names);}
                    if(names.isEmpty())throw new IOException("No hay archivos");
                    mhaZipCheck();zip.finish();
                }
            }catch(Exception e){error=e.getMessage()==null?"Error de escritura":e.getMessage();try{DocumentsContract.deleteDocument(getContentResolver(),uri);}catch(Exception ignored){}}
            final String result=error==null?"ZIP guardado correctamente":"ZIP no completado: "+error;
            handler.post(()->{mhaZipDone(result);android.widget.Toast.makeText(this,result,android.widget.Toast.LENGTH_LONG).show();});
        },"mha-zip-export").start();
    }
    @Override public boolean dispatchKeyEvent(android.view.KeyEvent e){
        String cmd=null;
        switch(e.getKeyCode()){
            case android.view.KeyEvent.KEYCODE_MEDIA_NEXT:cmd="next";break;
            case android.view.KeyEvent.KEYCODE_MEDIA_PREVIOUS:cmd="prev";break;
            case android.view.KeyEvent.KEYCODE_MEDIA_PLAY:cmd="play";break;
            case android.view.KeyEvent.KEYCODE_MEDIA_PAUSE:cmd="pause";break;
            case android.view.KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE:cmd="toggle";break;
        }
        if(cmd!=null){if(e.getAction()==android.view.KeyEvent.ACTION_DOWN&&e.getRepeatCount()==0){MhaMediaService.diag(this,"physical_media_key "+cmd);MhaMediaService.sendCommand(this,cmd);}return true;}
        return super.dispatchKeyEvent(e);
    }
'''+s[a:]
p.write_text(s)


# Music Mha 0.5.3: media buttons, persistent paired video queue, native share.
p=root/"Cargo.toml";s=p.read_text();s=change(s,'\nversion = "0.5.2"\n','\nversion = "0.5.3"\n');p.write_text(s)
p=root/"src/ui/nowplaying.rs";s=p.read_text()
a=s.index('    if app.np_tab==NpTab::Art&&video.is_some(){',s.index('fn mobile_np_content('))
b=s.index('\n    }',a)+6
s=s[:a]+s[b:]
s=change(s,'let video_on=app.shown_video().is_some();','''let video_on=app.shown_video().is_some();
    let original=app.current().cloned().unwrap_or_else(||track.clone());
    let saved=crate::video::mha_saved_pair(&original.id).is_some()||app.shown_video().is_some_and(|v|crate::video::mha_local_stream(&v.id).is_some());''')
s=change(s,'(icon::PICTURE_IN_PICTURE,video_on)','(icon::PICTURE_IN_PICTURE,saved)')
s=change(s,'}else{app.show_video=true;}},','''}else if !saved{
                    if let Some(v)=app.shown_video().cloned(){
                        crate::mha_diag::event("video_button","download requested");
                        app.backend.mha_queue_video(original.clone(),v,app.video_quality.min(720));
                        app.toast("Video agregado a descargas".to_owned());
                    }
                }},''')
s=change(s,'4=>app.actions.push(Action::Share(crate::model::Target::Song(heard.clone()))),','4=>super::mha_native::mha_share_choice(original.clone()),')
s=change(s,'if let Some(tex)=video_frame(app,ui.ctx(),v){egui::Image::from_texture(&tex).corner_radius(12.0).paint_at(ui,art);}','if let Some(tex)=video_frame(app,ui.ctx(),v){egui::Image::from_texture(&tex).corner_radius(12.0).paint_at(ui,art);}else{widgets::paint_cover(ui,art,&track.thumbs,12.0,1.0);}')
p.write_text(s)
p=root/"src/ui/mha_native.rs";s=p.read_text()
s+=r'''
static MHA_SHARE_CHOICE:std::sync::Mutex<Option<crate::model::Track>>=std::sync::Mutex::new(None);
static MHA_SHARE_WAIT:std::sync::Mutex<Option<(crate::model::Track,std::time::Instant)>>=std::sync::Mutex::new(None);
pub(super) fn mha_share_choice(track:crate::model::Track){*MHA_SHARE_CHOICE.lock().unwrap()=Some(track);}
fn mha_share_send(v:serde_json::Value){
    let base=crate::data_dir();let tmp=base.join("mha-share.tmp");
    if std::fs::write(&tmp,v.to_string()).is_ok(){let _=std::fs::rename(tmp,base.join("mha-share.json"));}
}
pub(super) fn mha_share_dialog(app:&mut App,ctx:&egui::Context){
    let pending=MHA_SHARE_WAIT.lock().unwrap().clone();
    if let Some((t,at))=pending{
        if let Some(p)=crate::downloads::file_for(&t).filter(|p|p.is_file()){
            MHA_SHARE_WAIT.lock().unwrap().take();
            mha_share_send(serde_json::json!({"path":p,"title":t.title}));
        }else if at.elapsed()>std::time::Duration::from_secs(600){
            MHA_SHARE_WAIT.lock().unwrap().take();app.toast("No se pudo preparar el audio para compartir".to_owned());
        }else{ctx.request_repaint_after(std::time::Duration::from_secs(1));}
    }
    let Some(t)=MHA_SHARE_CHOICE.lock().unwrap().clone()else{return};
    let mut pick=0;
    let local=crate::downloads::file_for(&t).filter(|p|p.is_file());
    let modal=egui::Modal::new(egui::Id::new("mha-share-choice")).show(ctx,|ui|{
        ui.set_min_width(235.0);ui.heading("Compartir canción");
        if ui.button("Compartir enlace").clicked(){pick=1;}
        if ui.button(if local.is_some(){"Compartir archivo"}else{"Descargar audio y compartir"}).clicked(){pick=2;}
    });
    if pick==0{if modal.should_close(){MHA_SHARE_CHOICE.lock().unwrap().take();}return}
    MHA_SHARE_CHOICE.lock().unwrap().take();
    if pick==1{
        mha_share_send(serde_json::json!({"text":format!("https://music.youtube.com/watch?v={}",t.id),"title":t.title}));
    }else if let Some(p)=local{
        mha_share_send(serde_json::json!({"path":p,"title":t.title}));
    }else{
        *MHA_SHARE_WAIT.lock().unwrap()=Some((t.clone(),std::time::Instant::now()));
        app.apply(Action::Download(t));app.toast("Preparando audio para compartir".to_owned());
    }
}
'''
p.write_text(s)
p=root/"src/ui/mod.rs";s=p.read_text()
s=change(s,'        mha_native::mha_zip_dialog(self,&ctx);','        mha_native::mha_zip_dialog(self,&ctx);\n        #[cfg(target_os="android")]\n        mha_native::mha_share_dialog(self,&ctx);')
s=change(s,'backend.mha_start_lyrics();','backend.mha_start_lyrics();backend.mha_start_video_queue();')
p.write_text(s)
p=root/"src/backend.rs";s=p.read_text()
# Explicit requests and all audio downloads schedule paired video discovery separately.
s=change(s,'    pub fn mha_queue_video(&self,song:Track,video:Track,height:u32){','    fn mha_queue_video_legacy(&self,song:Track,video:Track,height:u32){')
s=change(s,'        // One save of a song at a time:','''        #[cfg(target_os="android")]
        if !t.has_video(){self.mha_enqueue_pair(t.clone(),None,720,false);}
        // One save of a song at a time:''')
s=change(s,'        let skipped = listed.len() - todo.len();','''        #[cfg(target_os="android")]
        for t in &listed{self.mha_enqueue_pair(t.clone(),None,720,false);}
        let skipped = listed.len() - todo.len();''')
s+=r'''
#[cfg(target_os="android")]
#[derive(Clone,serde::Serialize,serde::Deserialize)]
struct MhaVideoJob{song:Track,video:Option<Track>,height:u32}
#[cfg(target_os="android")]
static MHA_PAIR_WORKER:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(false);
#[cfg(target_os="android")]
fn mha_pair_key(id:&str)->String{use sha2::{Digest,Sha256};format!("{:x}",Sha256::digest(id.as_bytes()))}
#[cfg(target_os="android")]
fn mha_pair_queue()->std::path::PathBuf{crate::data_dir().join("mha-video-queue")}
#[cfg(target_os="android")]
fn mha_pair_done(id:&str)->std::path::PathBuf{crate::data_dir().join("mha-video-checked").join(mha_pair_key(id))}
#[cfg(target_os="android")]
fn mha_pair_enqueue(job:MhaVideoJob,force:bool){
    if crate::video::mha_saved_pair(&job.song.id).is_some(){return}
    let done=mha_pair_done(&job.song.id);
    if !force&&done.exists(){return}
    let dir=mha_pair_queue();let _=std::fs::create_dir_all(&dir);
    let path=dir.join(format!("{}.json",mha_pair_key(&job.song.id)));
    if !force&&path.exists(){return}
    let _=crate::mha_portable::atomic(&path,&serde_json::to_vec(&job).unwrap_or_default());
}
#[cfg(target_os="android")]
impl Backend{
    fn mha_enqueue_pair(&self,song:Track,video:Option<Track>,height:u32,force:bool){
        mha_pair_enqueue(MhaVideoJob{song,video,height},force);
    }
    pub fn mha_queue_video(&self,song:Track,video:Track,height:u32){
        self.mha_enqueue_pair(song,Some(video),height,true);
        *MHA_VIDEO_STATUS.lock().unwrap()="Video en cola".into();
        self.mha_start_video_queue();
    }
    pub fn mha_recover_videos(&self){
        std::thread::spawn(||{
            let tracks=crate::downloads::all();let n=tracks.len();
            for t in tracks{if !t.has_video(){mha_pair_enqueue(MhaVideoJob{song:t,video:None,height:720},false);}}
            crate::mha_diag::event("video_recovery",&format!("library={n}"));
            *MHA_VIDEO_STATUS.lock().unwrap()=format!("Recuperación programada: {n} canciones");
        });
        self.mha_start_video_queue();
    }
    pub fn mha_start_video_queue(&self){
        use std::sync::atomic::Ordering;
        if MHA_PAIR_WORKER.swap(true,Ordering::AcqRel){return}
        let this=self.clone();
        self.rt.spawn(async move{
            loop{
                tokio::time::sleep(std::time::Duration::from_secs(2)).await;
                if MHA_DOWNLOAD_PAUSED.load(Ordering::Relaxed)||crate::downloads::scanning()||crate::mha_portable::busy(){continue}
                let pending=std::fs::read_dir(mha_pair_queue()).into_iter().flatten().filter_map(Result::ok).map(|e|e.path()).filter(|p|p.extension().is_some_and(|x|x=="json")).collect::<Vec<_>>();
                let Some(path)=pending.first()else{continue};
                let Ok(job)=std::fs::read(path).ok().and_then(|b|serde_json::from_slice::<MhaVideoJob>(&b).ok()).ok_or(())else{let _=std::fs::remove_file(path);continue};
                let ticket=MHA_VIDEO_CANCEL.load(Ordering::Relaxed);
                let song=job.song;
                *MHA_VIDEO_STATUS.lock().unwrap()=format!("Videos pendientes: {} · {}",pending.len(),song.title);
                crate::mha_diag::event("video_download_request",&song.id);
                let mut final_result=Err(anyhow::anyhow!("Video no disponible"));
                let mut unavailable=false;
                for _ in 0..2{
                    if ticket!=MHA_VIDEO_CANCEL.load(Ordering::Relaxed){break}
                    let result: anyhow::Result<bool>=async{
                        if crate::video::mha_saved_pair(&song.id).is_some(){return Ok(true)}
                        let video=match job.video.clone(){Some(v)=>v,None=>match this.music_video(&song).await?{Some(v)=>v.video,None=>return Ok(false)}};
                        let root=crate::mha_portable::root();
                        if crate::downloads::path(&song.id).is_none(){this.download(&song,None,true,None).await?;}
                        if crate::downloads::path(&video.id).is_none(){this.download(&video,None,true,None).await?;}
                        anyhow::ensure!(ticket==MHA_VIDEO_CANCEL.load(Ordering::Relaxed),"Video cancelado");
                        if crate::video::mha_local_stream(&video.id).is_none(){
                            let vd=this.api.visitor_data(false).await?;
                            let stream=innertube::video_stream(&this.http(),&video.id,&vd,job.height.min(720) as u64).await?;
                            let http=this.http();let id=video.id.clone();let dest=root.clone();
                            tokio::task::spawn_blocking(move||crate::video::mha_save_offline(&stream,&http,&id,ticket,&dest)).await??;
                        }
                        anyhow::ensure!(crate::mha_portable::root()==root,"Download folder changed");
                        crate::video::mha_save_pair(&song.id,&video)?;Ok(true)
                    }.await;
                    match result{Ok(true)=>{final_result=Ok(());break},Ok(false)=>{unavailable=true;break},Err(e)=>{final_result=Err(e);}}
                }
                if ticket!=MHA_VIDEO_CANCEL.load(Ordering::Relaxed){let _=std::fs::remove_file(path);continue}
                let state=if unavailable{"sin_video"}else if final_result.is_ok(){"guardado"}else{"error"};
                let done=mha_pair_done(&song.id);if let Some(parent)=done.parent(){let _=std::fs::create_dir_all(parent);}
                if std::fs::write(done,state).is_ok(){let _=std::fs::remove_file(path);}
                if let Err(e)=&final_result{if !unavailable{crate::mha_diag::event("video_download_error",&format!("id={} cause={}",song.id,mha_failure(e)));}}
                crate::mha_diag::event("video_download",&format!("id={} status={state}",song.id));
                *MHA_VIDEO_STATUS.lock().unwrap()=format!("Video: {state} · {}",song.title);this.wake();
            }
        });
    }
}
'''
p.write_text(s)
p=root/"src/ui/pages.rs";s=p.read_text()
s=change(s,'if now-at>=2.0{used=crate::downloads::used_bytes();ui.data_mut(|d|d.insert_temp(id,(now,used)));}','if now-at>=2.0{used=crate::downloads::mha_usage_cached();ui.data_mut(|d|d.insert_temp(id,(now,used)));}')
s=change(s,'            ui.label("Video offline experimental: abre un videoclip autorizado y selecciona Guardar video offline.");','            if ui.button("Recuperar videos de descargas existentes").clicked(){app.backend.mha_recover_videos();}\n            ui.label("Descarga audio y video disponible. Usa el icono de video para guardar el videoclip.");')
s=change(s,'            ui.add_space(8.0);super::mha_native::mha_lyrics_screen_settings(ui);','')
s=change(s,'fn settings_lyrics(app: &mut App, ui: &mut Ui) {','fn settings_lyrics(app: &mut App, ui: &mut Ui) {\n    #[cfg(target_os="android")]\n    super::mha_native::mha_lyrics_screen_settings(ui);')
# Move library recovery and migration controls to Storage.
a=s.index('            if ui.add_enabled(!crate::downloads::scanning(),egui::Button::new("Escanear y recuperar canciones existentes"))')
b=s.index('            let path=crate::data_dir().join("mha-download-timeout.txt");',a)
block=s[a:b]
# Keep download/video/ZIP controls within Downloads.
keep=[]
for line in block.splitlines(True):
    if 'mha_zip_' in line or 'Respaldo ZIP' in line or 'Cancelar ZIP' in line or 'video_status' in line or 'Recuperar videos' in line or 'Descarga audio y video' in line:
        keep.append(line)
move=''.join(line for line in block.splitlines(True) if line not in keep)
s=s[:a]+''.join(keep)+s[b:]
s=change(s,'fn settings_storage(app: &mut App, ui: &mut Ui) {','fn settings_storage(app: &mut App, ui: &mut Ui) {\n    #[cfg(target_os="android")]\n    settings_section(ui,"Biblioteca offline",None,None,|ui|{\n'+move+'\n    });')
p.write_text(s)
p=root/"src/downloads.rs";s=p.read_text()
s+=r'''
#[cfg(target_os="android")]
pub fn mha_usage_cached()->u64{
    use std::sync::atomic::{AtomicBool,AtomicU64,Ordering};
    static VALUE:AtomicU64=AtomicU64::new(0);
    static RUNNING:AtomicBool=AtomicBool::new(false);
    static LAST:std::sync::Mutex<Option<std::time::Instant>>=std::sync::Mutex::new(None);
    let mut last=LAST.lock().unwrap();
    if last.is_none_or(|t|t.elapsed().as_secs()>20)&&!RUNNING.swap(true,Ordering::AcqRel){
        *last=Some(std::time::Instant::now());
        std::thread::spawn(||{VALUE.store(used_bytes(),Ordering::Release);RUNNING.store(false,Ordering::Release);});
    }
    VALUE.load(Ordering::Acquire)
}
'''
p.write_text(s)
p=root/"mha-native/MhaActivity.java";s=p.read_text()
s=change(s,'        mhaZipPoll();','        mhaZipPoll();\n        mhaSharePoll();')
a=s.rfind('\n}')
s=s[:a]+r'''
    private void mhaSharePoll(){
        File request=file("mha-share.json");
        if(!request.isFile())return;
        JSONObject job=MhaMediaService.read(request);request.delete();
        if(job==null)return;
        try{
            Intent send=new Intent(Intent.ACTION_SEND);
            if(job.has("path")){
                File src=new File(job.getString("path")).getCanonicalFile();
                String name=src.getName().toLowerCase(java.util.Locale.ROOT);
                if(!src.isFile()||!(name.endsWith(".m4a")||name.endsWith(".opus")||name.endsWith(".mp3")||name.endsWith(".aac")||name.endsWith(".flac")||name.endsWith(".ogg")))throw new IOException("Audio no disponible");
                Uri uri=ShareAudio.register(this,src);
                send.setType(ShareAudio.mime(src));send.putExtra(Intent.EXTRA_STREAM,uri);
                send.setClipData(ClipData.newRawUri(src.getName(),uri));send.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            }else{send.setType("text/plain");send.putExtra(Intent.EXTRA_TEXT,job.getString("text"));}
            startActivity(Intent.createChooser(send,"Compartir canción"));
        }catch(Exception e){android.widget.Toast.makeText(this,"No se pudo compartir el audio",0).show();}
    }
    public static class ShareAudio extends ContentProvider{
        private static final java.util.Map<String,File> files=new java.util.concurrent.ConcurrentHashMap<>();
        static Uri register(Context c,File f){
            String key=java.util.UUID.randomUUID().toString();files.put(key,f);
            return new Uri.Builder().scheme("content").authority(c.getPackageName()+".shareaudio").appendPath(key).appendPath(f.getName()).build();
        }
        static String mime(File f){String n=f.getName().toLowerCase(java.util.Locale.ROOT);
            if(n.endsWith(".mp3"))return "audio/mpeg";if(n.endsWith(".m4a"))return "audio/mp4";if(n.endsWith(".aac"))return "audio/aac";if(n.endsWith(".flac"))return "audio/flac";return "audio/ogg";}
        private File get(Uri uri){java.util.List<String> p=uri.getPathSegments();File f=p.size()==2?files.get(p.get(0)):null;if(f==null||!f.isFile())throw new IllegalArgumentException("Audio no disponible");return f;}
        @Override public boolean onCreate(){return true;}
        @Override public String getType(Uri uri){return mime(get(uri));}
        @Override public ParcelFileDescriptor openFile(Uri uri,String mode)throws FileNotFoundException{
            if(!"r".equals(mode))throw new FileNotFoundException("Solo lectura");return ParcelFileDescriptor.open(get(uri),ParcelFileDescriptor.MODE_READ_ONLY);}
        @Override public android.database.Cursor query(Uri uri,String[] projection,String selection,String[] args,String order){
            File f=get(uri);String[] cols=projection==null?new String[]{OpenableColumns.DISPLAY_NAME,OpenableColumns.SIZE}:projection;
            android.database.MatrixCursor c=new android.database.MatrixCursor(cols);Object[] row=new Object[cols.length];
            for(int i=0;i<cols.length;i++){if(OpenableColumns.DISPLAY_NAME.equals(cols[i]))row[i]=f.getName();else if(OpenableColumns.SIZE.equals(cols[i]))row[i]=f.length();}
            c.addRow(row);return c;
        }
        @Override public Uri insert(Uri uri,ContentValues values){throw new UnsupportedOperationException();}
        @Override public int update(Uri uri,ContentValues values,String selection,String[] args){throw new UnsupportedOperationException();}
        @Override public int delete(Uri uri,String selection,String[] args){throw new UnsupportedOperationException();}
    }
'''+s[a:]
p.write_text(s)
p=root/"mha-native/repackage.py";s=p.read_text()
s=change(s,'tree.write(work/"AndroidManifest.xml",encoding="utf-8",xml_declaration=True)','ET.SubElement(app,"provider",{a("name"):"com.hacktex.ytmrs.port.MhaActivity$ShareAudio",a("authorities"):"com.hacktex.ytmrs.port.shareaudio",a("exported"):"false",a("grantUriPermissions"):"true"})\ntree.write(work/"AndroidManifest.xml",encoding="utf-8",xml_declaration=True)')
p.write_text(s)


# Music Mha 0.5.4: independent cancellable video queue and confirmed library cleanup.
p=root/"Cargo.toml";s=p.read_text();s=change(s,'\nversion = "0.5.3"\n','\nversion = "0.5.4"\n');p.write_text(s)
p=root/"src/backend.rs";s=p.read_text()
# The 20-second listener now owns automatic pairing; explicit audio-only downloads
# (including share) must never implicitly create video jobs.
s=change(s,'        #[cfg(target_os="android")]\n        if !t.has_video(){self.mha_enqueue_pair(t.clone(),None,720,false);}\n        // One save of a song at a time:','        #[cfg(target_os="android")]\n        anyhow::ensure!(!mha_purge_busy(),"Limpieza de biblioteca en curso");\n        // One save of a song at a time:')
s=change(s,'        #[cfg(target_os="android")]\n        for t in &listed{self.mha_enqueue_pair(t.clone(),None,720,false);}\n        let skipped = listed.len() - todo.len();','        let skipped = listed.len() - todo.len();')
# Global notification controls remain able to stop both audio and video.
s=change(s,'    pub fn mha_download_control(&self,cmd:&str){','''    pub fn mha_download_control(&self,cmd:&str){
        match cmd{"downloads_cancel"=>self.mha_video_control("cancel"),"downloads_pause"=>self.mha_video_control("pause"),"downloads_resume"=>self.mha_video_control("resume"),_=>{}}
''')
s=change(s,'                MHA_VIDEO_CANCEL.fetch_add(1,std::sync::atomic::Ordering::Relaxed);\n','')
s=change(s,'        q.mha_paused=MHA_DOWNLOAD_PAUSED.load(std::sync::atomic::Ordering::Relaxed);\n        let _=self.tx.send(q.snapshot());','        q.mha_paused=MHA_DOWNLOAD_PAUSED.load(std::sync::atomic::Ordering::Relaxed);\n        mha_queue_persist(&q);\n        let _=self.tx.send(q.snapshot());')
s=change(s,'while MHA_DOWNLOAD_PAUSED.load(Ordering::Relaxed)&&ticket==MHA_VIDEO_CANCEL.load(Ordering::Relaxed)','while mha_pair_paused()&&ticket==MHA_VIDEO_CANCEL.load(Ordering::Relaxed)')
# Replace only the 0.5.3 queue implementation; preserve existing offline video helpers.
a=s.index('#[cfg(target_os="android")]\n#[derive(Clone,serde::Serialize,serde::Deserialize)]\nstruct MhaVideoJob')
s=s[:a]+r'''
#[cfg(target_os="android")]
#[derive(Clone,serde::Serialize,serde::Deserialize)]
struct MhaVideoJob{song:Track,video:Option<Track>,height:u32}
#[cfg(target_os="android")]
static MHA_PAIR_WORKER:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(false);
#[cfg(target_os="android")]
static MHA_PAIR_ACTIVE:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(false);
#[cfg(target_os="android")]
static MHA_PAIR_RECOVERY:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(false);
#[cfg(target_os="android")]
static MHA_PAIR_LOCK:std::sync::Mutex<()>=std::sync::Mutex::new(());
#[cfg(target_os="android")]
static MHA_PAIR_PAUSED:std::sync::LazyLock<std::sync::atomic::AtomicBool>=std::sync::LazyLock::new(||{
    // An old 0.5.3 queue must never restart downloading immediately after update.
    let state=std::fs::read_to_string(crate::data_dir().join("mha-video-paused")).ok();
    let paused=state.as_deref().map(|s|s.trim()=="1").unwrap_or_else(||mha_pair_queue().is_dir());
    std::sync::atomic::AtomicBool::new(paused)
});
#[cfg(target_os="android")]
static MHA_PURGE_BUSY:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(false);
#[cfg(target_os="android")]
static MHA_PURGE_STATUS:std::sync::Mutex<String>=std::sync::Mutex::new(String::new());
#[cfg(target_os="android")]
static MHA_PAIR_COUNTS:std::sync::Mutex<(usize,usize,usize,usize)>=std::sync::Mutex::new((0,0,0,0));
#[cfg(target_os="android")]
pub fn mha_pair_counts()->(usize,usize,usize,usize){*MHA_PAIR_COUNTS.lock().unwrap()}
#[cfg(target_os="android")]
pub fn mha_purge_busy()->bool{MHA_PURGE_BUSY.load(std::sync::atomic::Ordering::Acquire)}
#[cfg(target_os="android")]
pub fn mha_purge_status()->String{MHA_PURGE_STATUS.lock().unwrap().clone()}
#[cfg(target_os="android")]
pub fn mha_pair_paused()->bool{MHA_PAIR_PAUSED.load(std::sync::atomic::Ordering::Acquire)}
#[cfg(target_os="android")]
fn mha_pair_pause(on:bool){
    MHA_PAIR_PAUSED.store(on,std::sync::atomic::Ordering::Release);
    let _=std::fs::write(crate::data_dir().join("mha-video-paused"),if on{b"1"}else{b"0"});
}
#[cfg(target_os="android")]
pub fn mha_auto_video()->bool{crate::data_dir().join("mha-auto-video").is_file()}
#[cfg(target_os="android")]
pub fn mha_set_auto_video(on:bool){
    let p=crate::data_dir().join("mha-auto-video");
    if on{let _=std::fs::write(p,b"1");}else{let _=std::fs::remove_file(p);}
}
#[cfg(target_os="android")]
fn mha_pair_key(id:&str)->String{use sha2::{Digest,Sha256};format!("{:x}",Sha256::digest(id.as_bytes()))}
#[cfg(target_os="android")]
fn mha_pair_queue()->std::path::PathBuf{crate::data_dir().join("mha-video-queue")}
#[cfg(target_os="android")]
fn mha_pair_done(id:&str)->std::path::PathBuf{crate::data_dir().join("mha-video-checked").join(mha_pair_key(id))}
#[cfg(target_os="android")]
fn mha_pair_enqueue(job:MhaVideoJob,force:bool,ticket:u64){
    use std::sync::atomic::Ordering;
    if mha_purge_busy()||ticket!=MHA_VIDEO_CANCEL.load(Ordering::Acquire){return}
    let _lock=MHA_PAIR_LOCK.lock().unwrap();
    if mha_purge_busy()||ticket!=MHA_VIDEO_CANCEL.load(Ordering::Acquire){return}
    if crate::video::mha_saved_pair(&job.song.id).is_some(){return}
    let done=mha_pair_done(&job.song.id);
    if !force&&done.exists(){return}
    let path=mha_pair_queue().join(format!("{}.json",mha_pair_key(&job.song.id)));
    let exists=path.exists();
    if !force&&exists{return}
    if let Ok(bytes)=serde_json::to_vec(&job){
        if crate::mha_portable::atomic(&path,&bytes).is_ok()&&!exists{MHA_PAIR_COUNTS.lock().unwrap().0+=1;}
    }
}
#[cfg(target_os="android")]
fn mha_pair_cancel(){
    use std::sync::atomic::Ordering;
    mha_pair_pause(true);
    MHA_VIDEO_CANCEL.fetch_add(1,Ordering::AcqRel);
    let _lock=MHA_PAIR_LOCK.lock().unwrap();
    let dir=mha_pair_queue();
    if dir.exists(){
        let old=crate::data_dir().join(format!("mha-video-cancelled-{}",crate::unix_secs()));
        if std::fs::rename(&dir,&old).is_ok(){
            std::thread::spawn(move||{let _=std::fs::remove_dir_all(old);});
        }else{
            // Keep paused and remove only queue entries, never downloaded media.
            std::thread::spawn(move||{
                let _lock=MHA_PAIR_LOCK.lock().unwrap();
                let _=std::fs::remove_dir_all(dir);
            });
        }
    }
    MHA_PAIR_COUNTS.lock().unwrap().0=0;
    *MHA_VIDEO_STATUS.lock().unwrap()="Recuperación cancelada; descargas guardadas conservadas".into();
    crate::mha_diag::event("video_control","cancel");
}
#[cfg(target_os="android")]
struct MhaPairActive;
#[cfg(target_os="android")]
impl Drop for MhaPairActive{fn drop(&mut self){MHA_PAIR_ACTIVE.store(false,std::sync::atomic::Ordering::Release);}}
#[cfg(target_os="android")]
struct MhaRecoveryActive;
#[cfg(target_os="android")]
impl Drop for MhaRecoveryActive{fn drop(&mut self){MHA_PAIR_RECOVERY.store(false,std::sync::atomic::Ordering::Release);}}
#[cfg(target_os="android")]
impl Backend{
    pub fn mha_video_control(&self,cmd:&str){
        match cmd{
            "pause"=>{mha_pair_pause(true);*MHA_VIDEO_STATUS.lock().unwrap()="Videos en pausa".into();},
            "resume"=>{if !mha_purge_busy(){mha_pair_pause(false);*MHA_VIDEO_STATUS.lock().unwrap()="Reanudando videos".into();}},
            "cancel"=>mha_pair_cancel(),
            _=>return,
        }
        crate::mha_diag::event("video_control",cmd);self.wake();
    }
    pub fn mha_auto_pair(&self,song:Track,height:u32){
        if !mha_auto_video()||mha_purge_busy(){return}
        let ticket=MHA_VIDEO_CANCEL.load(std::sync::atomic::Ordering::Acquire);
        std::thread::spawn(move||{mha_pair_enqueue(MhaVideoJob{song,video:None,height},false,ticket);});
    }
    pub fn mha_queue_video(&self,song:Track,video:Track,height:u32){
        if mha_purge_busy(){return}
        let ticket=MHA_VIDEO_CANCEL.load(std::sync::atomic::Ordering::Acquire);
        // An explicit new request is allowed after cancellation, but must not
        // silently unpause the other jobs.
        std::thread::spawn(move||{mha_pair_enqueue(MhaVideoJob{song,video:Some(video),height},true,ticket);});
        *MHA_VIDEO_STATUS.lock().unwrap()=if mha_pair_paused(){"Video en cola (en pausa)"}else{"Video en cola"}.into();
        self.mha_start_video_queue();
    }
    pub fn mha_recover_videos(&self){
        use std::sync::atomic::Ordering;
        if mha_purge_busy()||MHA_PAIR_RECOVERY.swap(true,Ordering::AcqRel){return}
        let ticket=MHA_VIDEO_CANCEL.load(Ordering::Acquire);
        mha_pair_pause(false);
        *MHA_VIDEO_STATUS.lock().unwrap()="Preparando recuperación de videos".into();
        std::thread::spawn(move||{
            let _active=MhaRecoveryActive;
            let tracks=crate::downloads::all();let n=tracks.len();
            for t in tracks{
                while mha_pair_paused()&&ticket==MHA_VIDEO_CANCEL.load(Ordering::Acquire){std::thread::sleep(std::time::Duration::from_millis(200));}
                if ticket!=MHA_VIDEO_CANCEL.load(Ordering::Acquire)||mha_purge_busy(){return}
                if !t.has_video(){mha_pair_enqueue(MhaVideoJob{song:t,video:None,height:720},false,ticket);}
            }
            crate::mha_diag::event("video_recovery",&format!("library={n}"));
        });
        self.mha_start_video_queue();
    }
    pub fn mha_start_video_queue(&self){
        use std::sync::atomic::Ordering;
        if MHA_PAIR_WORKER.swap(true,Ordering::AcqRel){return}
        let this=self.clone();
        self.rt.spawn(async move{
            let initial=std::fs::read_dir(mha_pair_queue()).into_iter().flatten().filter_map(Result::ok).filter(|e|e.path().extension().is_some_and(|x|x=="json")).count();
            MHA_PAIR_COUNTS.lock().unwrap().0=initial;
            loop{
                tokio::time::sleep(std::time::Duration::from_millis(750)).await;
                if mha_pair_paused()||mha_purge_busy()||crate::downloads::scanning()||crate::mha_portable::busy(){continue}
                let ticket=MHA_VIDEO_CANCEL.load(Ordering::Acquire);
                let next={
                    let _lock=MHA_PAIR_LOCK.lock().unwrap();
                    if mha_pair_paused()||ticket!=MHA_VIDEO_CANCEL.load(Ordering::Acquire){None}else{
                        std::fs::read_dir(mha_pair_queue()).into_iter().flatten().filter_map(Result::ok).map(|e|e.path()).find(|p|p.extension().is_some_and(|x|x=="json"))
                        .and_then(|path|std::fs::read(&path).ok().and_then(|b|serde_json::from_slice::<MhaVideoJob>(&b).ok()).map(|job|(path,job)))
                    }
                };
                let Some((path,job))=next else{continue};
                MHA_PAIR_ACTIVE.store(true,Ordering::Release);let _active=MhaPairActive;
                if mha_purge_busy()||ticket!=MHA_VIDEO_CANCEL.load(Ordering::Acquire){continue}
                let song=job.song;
                *MHA_VIDEO_STATUS.lock().unwrap()=format!("Video: {}",song.title);
                crate::mha_diag::event("video_download_request",&song.id);
                let mut result=Err(anyhow::anyhow!("Video no disponible"));
                let mut unavailable=false;
                for _ in 0..2{
                    if ticket!=MHA_VIDEO_CANCEL.load(Ordering::Acquire){break}
                    while mha_pair_paused()&&ticket==MHA_VIDEO_CANCEL.load(Ordering::Acquire){tokio::time::sleep(std::time::Duration::from_millis(200)).await;}
                    if ticket!=MHA_VIDEO_CANCEL.load(Ordering::Acquire){break}
                    let attempt: anyhow::Result<bool>=async{
                        if crate::video::mha_saved_pair(&song.id).is_some(){return Ok(true)}
                        let video=match job.video.clone(){Some(v)=>v,None=>match this.music_video(&song).await?{Some(v)=>v.video,None=>return Ok(false)}};
                        while mha_pair_paused()&&ticket==MHA_VIDEO_CANCEL.load(Ordering::Acquire){tokio::time::sleep(std::time::Duration::from_millis(200)).await;}
                        anyhow::ensure!(ticket==MHA_VIDEO_CANCEL.load(Ordering::Acquire),"Video cancelado");
                        let root=crate::mha_portable::root();
                        // Audio is saved by the ordinary queue. Reuse it for the clip
                        // instead of storing a duplicate audio rendition.
                        if crate::downloads::path(&song.id).is_none(){
                            this.download(&song,None,true,None).await?;
                        }
                        while mha_pair_paused()&&ticket==MHA_VIDEO_CANCEL.load(Ordering::Acquire){tokio::time::sleep(std::time::Duration::from_millis(200)).await;}
                        anyhow::ensure!(ticket==MHA_VIDEO_CANCEL.load(Ordering::Acquire),"Video cancelado");
                        if crate::video::mha_local_stream(&video.id).is_none(){
                            let vd=this.api.visitor_data(false).await?;
                            let stream=innertube::video_stream(&this.http(),&video.id,&vd,job.height.min(720) as u64).await?;
                            let http=this.http();let id=video.id.clone();let dest=root.clone();
                            tokio::task::spawn_blocking(move||crate::video::mha_save_offline(&stream,&http,&id,ticket,&dest)).await??;
                        }
                        anyhow::ensure!(ticket==MHA_VIDEO_CANCEL.load(Ordering::Acquire),"Video cancelado");
                        anyhow::ensure!(crate::mha_portable::root()==root,"Download folder changed");
                        crate::downloads::link_video(&song.id,&video.id);
                        crate::video::mha_save_pair(&song.id,&video)?;Ok(true)
                    }.await;
                    match attempt{Ok(true)=>{result=Ok(());break},Ok(false)=>{unavailable=true;break},Err(e)=>{result=Err(e);}}
                }
                let _lock=MHA_PAIR_LOCK.lock().unwrap();
                if ticket!=MHA_VIDEO_CANCEL.load(Ordering::Acquire){continue}
                let state=if unavailable{"sin_video"}else if result.is_ok(){"guardado"}else{"error"};
                let done=mha_pair_done(&song.id);if let Some(parent)=done.parent(){let _=std::fs::create_dir_all(parent);}
                if std::fs::write(done,state).is_ok()&&std::fs::remove_file(&path).is_ok(){
                    let mut c=MHA_PAIR_COUNTS.lock().unwrap();c.0=c.0.saturating_sub(1);
                    if unavailable{c.2+=1;}else if result.is_ok(){c.1+=1;}else{c.3+=1;}
                }
                if let Err(e)=&result{if !unavailable{crate::mha_diag::event("video_download_error",&format!("id={} cause={}",song.id,mha_failure(e)));}}
                crate::mha_diag::event("video_download",&format!("id={} status={state}",song.id));
                *MHA_VIDEO_STATUS.lock().unwrap()=format!("Video: {state} · {}",song.title);this.wake();
            }
        });
    }
    pub fn mha_purge_library(&self,video:bool){
        use std::sync::atomic::Ordering;
        if MHA_PURGE_BUSY.swap(true,Ordering::AcqRel){return}
        *MHA_PURGE_STATUS.lock().unwrap()="Deteniendo operaciones antes de borrar".into();
        self.mha_video_control("cancel");
        if !video{self.mha_download_control("downloads_cancel");}
        let this=self.clone();
        std::thread::spawn(move||{
            let result=(||->anyhow::Result<String>{
                for _ in 0..300{
                    let saving=!this.batch.lock().unwrap().saving.is_empty();
                    if !MHA_PAIR_ACTIVE.load(Ordering::Acquire)&&!MHA_PAIR_RECOVERY.load(Ordering::Acquire)&&!saving{break}
                    std::thread::sleep(std::time::Duration::from_millis(200));
                }
                anyhow::ensure!(!MHA_PAIR_ACTIVE.load(Ordering::Acquire)&&!MHA_PAIR_RECOVERY.load(Ordering::Acquire)&&this.batch.lock().unwrap().saving.is_empty(),"Todavía hay transferencias activas. Intenta nuevamente.");
                anyhow::ensure!(!crate::downloads::scanning()&&!crate::downloads::migrating()&&!crate::mha_portable::busy()&&!crate::data_dir().join("mha-zip-active").exists()&&!crate::downloads::mha_zip_busy(),"Hay una operación de biblioteca o ZIP activa.");
                if video{
                    let n=crate::video::mha_purge_videos()?;
                    let checked=crate::data_dir().join("mha-video-checked");
                    if checked.is_dir(){std::fs::remove_dir_all(checked)?;}
                    *MHA_PAIR_COUNTS.lock().unwrap()=(0,0,0,0);
                    Ok(format!("Biblioteca de videos borrada: {n} archivos. Audio conservado."))
                }else{
                    let (n,failed)=crate::downloads::mha_purge_audio()?;
                    Ok(format!("Música borrada: {n} archivos; omitidos o errores: {failed}. Listas y videos conservados."))
                }
            })();
            *MHA_PURGE_STATUS.lock().unwrap()=result.unwrap_or_else(|e|format!("No se completó el borrado: {e}"));
            MHA_PURGE_BUSY.store(false,Ordering::Release);this.wake();
        });
    }
}
'''
p.write_text(s)
p=root/"src/ui/mod.rs";s=p.read_text()
s=change(s,'                if self.mobile_auto_download && !crate::downloads::is_listed(&t) && !self.jam.guest(){\n                    self.actions.push(Action::Download(t));\n                }','''                if self.mobile_auto_download && !self.jam.guest() && !crate::backend::mha_purge_busy(){
                    if crate::backend::mha_auto_video(){self.backend.mha_auto_pair(t.clone(),self.video_quality.min(720));}
                    if !crate::downloads::is_listed(&t){self.actions.push(Action::Download(t));}
                }''')
p.write_text(s)
p=root/"src/ui/pages.rs";s=p.read_text()
s=change(s,'    ui.checkbox(&mut app.mobile_auto_download,"Descargar canciones escuchadas (20 s)");','''    ui.checkbox(&mut app.mobile_auto_download,"Descarga automática después de 20 s");
    let mut auto_video=crate::backend::mha_auto_video();
    if ui.add_enabled(app.mobile_auto_download,egui::Checkbox::new(&mut auto_video,"Incluir videos en descarga automática")).changed(){crate::backend::mha_set_auto_video(auto_video);}
    ui.label("Desactivado: solo audio. Si desactivas los 20 s, no se descargan automáticamente ni música ni videos.");''')
s=change(s,'            let video_status=crate::backend::mha_video_status();if !video_status.is_empty(){ui.label(video_status);ui.horizontal_wrapped(|ui|{if ui.button("Pausar").clicked(){app.backend.mha_download_control("downloads_pause");}if ui.button("Continuar").clicked(){app.backend.mha_download_control("downloads_resume");}if ui.button("Cancelar").clicked(){app.backend.mha_download_control("downloads_cancel");}});}','''            ui.heading("Recuperación de videos");
            let (pending,done,none,failed)=crate::backend::mha_pair_counts();
            ui.label(format!("Pendientes: {pending} · Guardados: {done} · Sin video: {none} · Fallidos: {failed}"));
            ui.label(if crate::backend::mha_pair_paused(){"En pausa"}else{"Cola habilitada"});
            ui.label(crate::backend::mha_video_status());
            ui.horizontal_wrapped(|ui|{
                if ui.button("Pausar videos").clicked(){app.backend.mha_video_control("pause");}
                if ui.add_enabled(!crate::backend::mha_purge_busy(),egui::Button::new("Continuar videos")).clicked(){app.backend.mha_video_control("resume");}
                if ui.button("Cancelar videos").clicked(){app.backend.mha_video_control("cancel");}
            });''')
s=change(s,'            if ui.button("Recuperar videos de descargas existentes").clicked(){app.backend.mha_recover_videos();}','''            if ui.add_enabled(!crate::backend::mha_purge_busy(),egui::Button::new("Recuperar videos de descargas existentes")).clicked(){app.backend.mha_recover_videos();}
            ui.add_space(8.0);ui.heading("Eliminar descargas");
            let purge_id=egui::Id::new("mha-confirm-purge");
            let mut purge=ui.ctx().data(|d|d.get_temp::<u8>(purge_id)).unwrap_or(0);
            let enabled=!crate::backend::mha_purge_busy()&&!crate::downloads::scanning()&&!crate::downloads::migrating()&&!crate::downloads::mha_zip_busy();
            if ui.add_enabled(enabled,egui::Button::new("Borrar biblioteca de videos")).clicked(){purge=1;}
            if ui.add_enabled(enabled,egui::Button::new("Borrar biblioteca de música")).clicked(){purge=2;}
            if purge!=0{
                let modal=egui::Modal::new(purge_id).show(ui.ctx(),|ui|{
                    ui.heading(if purge==1{"¿Borrar todos los videos guardados?"}else{"¿Borrar toda la música descargada?"});
                    ui.label(if purge==1{"Se eliminan los videos offline de la carpeta actual. Se conserva el audio."}else{"Se eliminan los archivos de audio indexados de la carpeta actual, incluidos los importados. Se conservan listas, favoritos, letras, portadas y archivos de video."});
                    ui.label("Esta acción no se puede deshacer.");
                    ui.horizontal(|ui|{
                        if ui.button("No borrar").clicked(){purge=0;}
                        if ui.button("Confirmar borrado").clicked(){
                            let video=purge==1;purge=0;
                            if !video{app.mobile_auto_download=false;}
                            app.backend.mha_purge_library(video);
                        }
                    });
                });
                if modal.should_close(){purge=0;}
            }
            ui.ctx().data_mut(|d|d.insert_temp(purge_id,purge));
            ui.label(crate::backend::mha_purge_status());''')
s=change(s,'            ui.label("Descarga audio y video disponible. Usa el icono de video para guardar el videoclip.");','            ui.label("Los videos manuales y la recuperación funcionan independientemente de la descarga automática de 20 s.");')
p.write_text(s)
p=root/"src/downloads.rs";s=p.read_text()
s+=r'''
#[cfg(target_os="android")]
pub fn mha_zip_busy()->bool{MHA_ZIP_ACTIVE.load(std::sync::atomic::Ordering::Acquire)||crate::data_dir().join("mha-zip-active").exists()}
#[cfg(target_os="android")]
pub fn mha_purge_audio()->anyhow::Result<(usize,usize)>{
    let _save=MHA_SAVE_ONE.lock().unwrap_or_else(|e|e.into_inner());
    let root=folder().canonicalize()?;
    let paths:std::collections::HashSet<PathBuf>=STATE.read().unwrap().index.values().map(|e|e.path.clone()).collect();
    let mut removed=std::collections::HashSet::new();let mut failed=0;let mut n=0;
    for p in paths{
        let ext=p.extension().and_then(|x|x.to_str()).unwrap_or("").to_ascii_lowercase();
        if !matches!(ext.as_str(),"m4a"|"opus"|"mp3"|"aac"|"flac"|"ogg"|"wav"|"webm"){failed+=1;continue}
        match p.canonicalize(){
            Ok(real) if real.starts_with(&root)&&!real.starts_with(root.join(".music-mha"))&&real.is_file()=>{
                if std::fs::remove_file(&p).is_ok(){removed.insert(p);n+=1;}else{failed+=1;}
            }
            Err(e) if e.kind()==std::io::ErrorKind::NotFound&&p.starts_with(&root)=>{removed.insert(p);}
            _=>{failed+=1;}
        }
    }
    {
        let mut st=STATE.write().unwrap();
        st.index.retain(|_,e|!removed.contains(&e.path));
        let ids:std::collections::HashSet<String>=st.index.keys().cloned().collect();
        st.gone.retain(|id|ids.contains(id));st.saved.retain(|id|ids.contains(id));st.relink();
    }
    LOOKS.fetch_add(1,std::sync::atomic::Ordering::Relaxed);
    write_index();mha_backup_mark(&folder());mha_backup_now();
    Ok((n,failed))
}
'''
p.write_text(s)
p=root/"src/video.rs";s=p.read_text()
s+=r'''
#[cfg(target_os="android")]
pub fn mha_purge_videos()->anyhow::Result<usize>{
    let dir=mha_video_dir();
    if !dir.exists(){return Ok(0)}
    anyhow::ensure!(!std::fs::symlink_metadata(&dir)?.file_type().is_symlink(),"Carpeta de video no válida");
    let root=crate::mha_portable::root().canonicalize()?;
    anyhow::ensure!(dir.canonicalize()?==root.join("videos"),"Carpeta de video no válida");
    let mut count=0;
    for e in std::fs::read_dir(&dir)?{
        let e=e?;let p=e.path();
        if e.file_type()?.is_file()&&p.extension().is_some_and(|x|x=="mp4"||x=="json"||x=="part"||x=="mha-tmp"){
            if p.extension().is_some_and(|x|x=="mp4"){count+=1;}
            std::fs::remove_file(p)?;
        }
    }
    Ok(count)
}
'''
p.write_text(s)


# Music Mha 0.5.5: dedicated landscape player and full-width car browsing.
p=root/"Cargo.toml";s=p.read_text()
s=change(s,'\nversion = "0.5.4"\n','\nversion = "0.5.5"\n')
p.write_text(s)
p=root/"src/ui/mod.rs";s=p.read_text()
# Use the actual root rect rather than the old now-playing overlay + desktop
# transport panel. There is exactly one surface and one set of touch coordinates.
s=change(s,'        // How far each album or playlist being downloaded has got, for its cover\'s veil.',r'''        #[cfg(target_os="android")]
        if mha_native::mha_car() && self.np_open && self.current().is_some() {
            self.settings_open=false;
            theme::set_mode(&ctx,false);
            let rect=screen.intersect(ui.max_rect());
            let mut player=ui.new_child(egui::UiBuilder::new().scope_id(egui::Id::new("mha-car-player-root")).max_rect(rect));
            player.set_clip_rect(rect);
            nowplaying::mha_car_player(self,&mut player,rect,now);
            self.draw_dialog(&ctx);
            mha_local::dialog(self,&ctx);
            mha_native::mha_zip_dialog(self,&ctx);
            mha_native::mha_share_dialog(self,&ctx);
            shell::toast(self,&ctx,now);
            self.autoscroll.after_frame(&ctx);
            return;
        }
        // How far each album or playlist being downloaded has got, for its cover's veil.''')
# The car player allocates transport itself. Root browsing still has its mini bar.
s=change(s,'if mha_native::mha_car(){return if self.current().is_none(){0.0}else if self.np_open{92.0}else{51.0};}','if mha_native::mha_car(){return if self.current().is_none()||self.np_open{0.0}else{58.0};}')
p.write_text(s)
p=root/"src/ui/nowplaying.rs";s=p.read_text()
s+=r'''
#[cfg(target_os="android")]
fn mha_car_button(ui:&mut Ui,r:Rect,label:&str,active:bool)->bool{
    let hit=ui.interact(r,ui.scope_id().with(label),Sense::click());
    let fill=if active{Color32::from_rgb(118,64,150)}else if hit.is_pointer_button_down_on(){Color32::from_gray(85)}else{Color32::from_rgba_unmultiplied(48,43,57,224)};
    ui.painter().rect_filled(r,5.0,fill);
    ui.painter().text(r.center(),egui::Align2::CENTER_CENTER,label,theme::semibold((r.height()*0.39).clamp(10.0,16.0)),Color32::WHITE);
    hit.clicked()
}
#[cfg(target_os="android")]
fn mha_car_audio_only(app:&mut App,ui:&Ui){
    app.show_video=false;
    app.actions.push(Action::SongVideo(false));
    app.np_tab=NpTab::Art;
    app.video_frame=None;
    app.video=None;
    app.glow=None;
    app.restore_art();
    ui.ctx().data_mut(|d|{
        d.remove::<String>(egui::Id::new("mha-car-video-id"));
        d.remove::<bool>(egui::Id::new("mha-car-video-parked"));
    });
    ui.ctx().request_repaint();
}
#[cfg(target_os="android")]
fn mha_car_transport(app:&mut App,ui:&mut Ui,r:Rect){
    if r.width()<10.0||r.height()<20.0{return}
    let total=app.audio.status.duration().map(|d|d.as_secs_f32()).or(app.current().and_then(|t|t.duration).map(|d|d as f32)).unwrap_or(0.0);
    let pos=app.seek_drag.unwrap_or(app.audio.status.position_smooth().as_secs_f32()).clamp(0.0,total.max(0.0));
    let seek_h=(r.height()*0.25).clamp(14.0,24.0);
    let seek=Rect::from_min_size(r.min,vec2(r.width(),seek_h));
    let line=Rect::from_center_size(seek.center(),vec2(seek.width(),4.0));
    let hit=ui.interact(seek,ui.scope_id().with("mha-car-seek"),Sense::click_and_drag());
    ui.painter().rect_filled(line,2.0,Color32::from_white_alpha(75));
    if total>0.0{
        let x=line.left()+line.width()*pos/total;
        ui.painter().rect_filled(Rect::from_min_max(line.min,pos2(x,line.bottom())),2.0,app.accent_color());
        ui.painter().circle_filled(pos2(x,line.center().y),5.0,Color32::WHITE);
        if (hit.clicked()||hit.dragged()||hit.drag_stopped())&&let Some(p)=hit.interact_pointer_pos(){
            let at=((p.x-seek.left())/seek.width()).clamp(0.0,1.0)*total;
            if hit.dragged(){app.seek_drag=Some(at);}else{app.seek_drag=None;app.actions.push(Action::Seek(at));}
        }
        if hit.drag_stopped()&&let Some(at)=app.seek_drag.take(){app.actions.push(Action::Seek(at));}
    }
    let font=theme::regular(11.0);
    ui.painter().text(pos2(r.left(),seek.bottom()),egui::Align2::LEFT_TOP,super::fmt_time(pos as u32),font.clone(),Color32::WHITE);
    ui.painter().text(pos2(r.right(),seek.bottom()),egui::Align2::RIGHT_TOP,super::fmt_time(total as u32),font,Color32::WHITE);
    let row=Rect::from_min_max(pos2(r.left(),seek.bottom()+13.0),r.max);
    let w=row.width()/5.0;
    let size=(row.height()-3.0).max(10.0).min(w-3.0).min(53.0);
    for (i,glyph) in [icon::SHUFFLE,icon::SKIP_BACK,if app.playing(){icon::PAUSE}else{icon::PLAY},icon::SKIP_FORWARD,icon::REPEAT].into_iter().enumerate(){
        let cell=Rect::from_min_size(pos2(row.left()+w*i as f32,row.top()),vec2(w,row.height()));
        let hit=ui.interact(cell,ui.scope_id().with(("mha-car-transport",i)),Sense::click());
        let active=match i{0=>app.queue.shuffled(),4=>!matches!(app.queue.repeat,super::Repeat::Off),_=>false};
        if i==2{ui.painter().circle_filled(cell.center(),size/2.0,Color32::WHITE);}
        else if active||hit.is_pointer_button_down_on(){ui.painter().rect_filled(cell.shrink(3.0),5.0,Color32::from_white_alpha(35));}
        widgets::icon_at(ui,cell.center(),if i==4&&matches!(app.queue.repeat,super::Repeat::One){icon::REPEAT_1}else{glyph},(size*0.55).clamp(12.0,28.0),if i==2{Color32::from_gray(20)}else if active{app.accent_color()}else{Color32::WHITE});
        if hit.clicked(){match i{0=>app.toggle_shuffle(),1=>app.prev(),2=>app.toggle(),3=>app.next(),_=>app.queue.repeat=app.queue.repeat.next()}}
    }
}
#[cfg(target_os="android")]
fn mha_car_video(app:&mut App,ui:&mut Ui,area:Rect,video:&crate::model::Track,now:f64){
    let id=egui::Id::new("mha-car-video-id");
    let touched=egui::Id::new("mha-car-video-touched");
    let parked=egui::Id::new("mha-car-video-parked");
    let fill_id=egui::Id::new("mha-car-video-fill");
    let fresh=ui.ctx().data(|d|d.get_temp::<String>(id)).as_deref()!=Some(video.id.as_str());
    if fresh{ui.ctx().data_mut(|d|{d.insert_temp(id,video.id.clone());d.insert_temp(touched,now);});}
    ui.painter().rect_filled(area,0.0,Color32::BLACK);
    // This Android box exposes no reliable vehicle-speed signal. Video is for
    // parked use only, never infer that a stationary-looking UI means parked.
    if !ui.ctx().data(|d|d.get_temp::<bool>(parked)).unwrap_or(false){
        let center=area.center();
        ui.painter().text(center-vec2(0.0,38.0),egui::Align2::CENTER_CENTER,"Video solo con el vehículo estacionado",theme::bold(17.0),Color32::WHITE);
        let bw=(area.width()*0.39).min(220.0);
        if mha_car_button(ui,Rect::from_center_size(center+vec2(-bw*0.56,15.0),vec2(bw,42.0)),"Solo audio",false){mha_car_audio_only(app,ui);}
        if mha_car_button(ui,Rect::from_center_size(center+vec2(bw*0.56,15.0),vec2(bw,42.0)),"Estoy estacionado",true){
            ui.ctx().data_mut(|d|{d.insert_temp(parked,true);d.insert_temp(touched,now);});
            ui.ctx().request_repaint();
        }
        return;
    }
    let fit_fill=ui.ctx().data(|d|d.get_temp::<bool>(fill_id)).unwrap_or(true);
    if let Some(tex)=video_frame(app,ui.ctx(),video){
        let [w,h]=tex.size();let source=vec2(w.max(1) as f32,h.max(1) as f32);
        let scale=if fit_fill{(area.width()/source.x).max(area.height()/source.y)}else{(area.width()/source.x).min(area.height()/source.y)};
        let target=Rect::from_center_size(area.center(),source*scale);
        let painter=ui.painter().with_clip_rect(area);
        painter.image(tex.id(),target,Rect::from_min_max(pos2(0.0,0.0),pos2(1.0,1.0)),Color32::WHITE);
    }else{
        let side=area.height().min(area.width())*0.58;
        widgets::paint_cover(ui,Rect::from_center_size(area.center(),Vec2::splat(side)),&video.thumbs,4.0,1.0);
        ui.painter().text(pos2(area.center().x,area.bottom()-24.0),egui::Align2::CENTER_CENTER,"Preparando video…",theme::regular(14.0),Color32::WHITE);
    }
    let last=ui.ctx().data(|d|d.get_temp::<f64>(touched)).unwrap_or(now);
    let show=fresh||!app.playing()||app.seek_drag.is_some()||now-last<4.0;
    // The video owns the entire surface. When controls are up, only the center
    // acts as a dismiss target; the overlay buttons get their own hit regions.
    let tap_area=if show{Rect::from_min_max(area.min+vec2(0.0,area.height()*0.22),area.max-vec2(0.0,area.height()*0.32))}else{area};
    if ui.interact(tap_area,ui.scope_id().with("mha-car-video-tap"),Sense::click()).clicked(){
        ui.ctx().data_mut(|d|d.insert_temp(touched,if show&&app.playing(){now-5.0}else{now}));
        ui.ctx().request_repaint();
    }
    if !show{return}
    ui.ctx().request_repaint_after(Duration::from_millis(150));
    let head_h=(area.height()*0.19).clamp(38.0,58.0);
    let tail_h=(area.height()*0.29).clamp(66.0,105.0);
    let head=Rect::from_min_size(area.min,vec2(area.width(),head_h));
    let tail=Rect::from_min_max(pos2(area.left(),area.bottom()-tail_h),area.max);
    ui.painter().rect_filled(head,0.0,Color32::from_black_alpha(185));
    ui.painter().rect_filled(tail,0.0,Color32::from_black_alpha(185));
    let inset=8.0;
    let bw=(area.width()*0.22).clamp(78.0,145.0);
    let bh=(head_h-2.0*inset).max(24.0);
    let audio=Rect::from_min_size(pos2(head.right()-bw-inset,head.top()+inset),vec2(bw,bh));
    if mha_car_button(ui,audio,"Solo audio",true){mha_car_audio_only(app,ui);return}
    let mode=Rect::from_min_size(pos2(audio.left()-bw-6.0,head.top()+inset),vec2(bw,bh));
    if mha_car_button(ui,mode,if fit_fill{"Ajustar video"}else{"Llenar pantalla"},false){
        ui.ctx().data_mut(|d|{d.insert_temp(fill_id,!fit_fill);d.insert_temp(touched,now);});
    }
    let dl=Rect::from_min_size(pos2(head.left()+inset,head.top()+inset),vec2((bw*0.62).max(50.0),bh));
    let saved=crate::video::mha_local_stream(&video.id).is_some();
    if mha_car_button(ui,dl,if saved{"Guardado"}else{"Guardar"},saved)&&!saved{
        if let Some(song)=app.current().cloned(){app.backend.mha_queue_video(song,video.clone(),app.video_quality.min(720));app.toast("Video agregado a descargas".to_owned());}
        ui.ctx().data_mut(|d|d.insert_temp(touched,now));
    }
    let text_x=dl.right()+8.0;
    widgets::text_at_elided(ui,pos2(text_x,head.top()+9.0),&video.title,theme::semibold(14.0),Color32::WHITE,(mode.left()-text_x-5.0).max(1.0));
    widgets::text_at_elided(ui,pos2(text_x,head.top()+26.0),&video.artist_line(),theme::regular(11.0),Color32::from_gray(215),(mode.left()-text_x-5.0).max(1.0));
    let controls=tail.shrink2(vec2(12.0,5.0));
    mha_car_transport(app,ui,controls);
    if ui.input(|i|i.pointer.any_down())&&ui.rect_contains_pointer(tail){ui.ctx().data_mut(|d|d.insert_temp(touched,now));}
}
#[cfg(target_os="android")]
pub(super) fn mha_car_player(app:&mut App,ui:&mut Ui,area:Rect,now:f64){
    let Some(track)=app.current().cloned()else{return};
    if let Some(video)=app.shown_video().cloned(){
        mha_car_video(app,ui,area,&video,now);return;
    }
    ui.ctx().data_mut(|d|{d.remove::<String>(egui::Id::new("mha-car-video-id"));d.remove::<bool>(egui::Id::new("mha-car-video-parked"));});
    if app.video.take().is_some(){app.video_frame=None;app.glow=None;app.restore_art();}
    ui.painter().rect_filled(area,0.0,Color32::from_rgb(24,20,33));
    let r=area.shrink2(vec2(10.0,8.0));
    let head_h=(r.height()*0.13).clamp(32.0,46.0);
    let header=Rect::from_min_size(r.min,vec2(r.width(),head_h));
    let back=Rect::from_min_size(header.min,vec2(45.0,head_h));
    if mha_car_button(ui,back,"‹",false){app.np_open=false;return}
    let tab_w=((r.width()-55.0)/3.0).min(118.0);
    let tabs=[("Reproductor",NpTab::Art),("Letras",NpTab::Lyrics),("Cola",NpTab::UpNext)];
    for (i,(label,tab)) in tabs.into_iter().enumerate(){
        let rect=Rect::from_min_size(pos2(header.right()-(3-i) as f32*(tab_w+4.0),header.top()),vec2(tab_w,head_h));
        if mha_car_button(ui,rect,label,app.np_tab==tab){app.np_tab=tab;}
    }
    widgets::text_at_elided(ui,pos2(back.right()+8.0,header.center().y-9.0),&track.title,theme::semibold(14.0),Color32::WHITE,(header.width()-3.0*(tab_w+4.0)-65.0).max(1.0));
    let bar_h=(r.height()*0.28).clamp(68.0,104.0);
    let transport=Rect::from_min_max(pos2(r.left()+4.0,r.bottom()-bar_h),r.max-vec2(4.0,0.0));
    let content=Rect::from_min_max(pos2(r.left(),header.bottom()+7.0),pos2(r.right(),transport.top()-8.0));
    if app.np_tab==NpTab::Lyrics{
        let mut child=ui.new_child(egui::UiBuilder::new().max_rect(content));child.set_clip_rect(content);
        lyrics_panel(app,&mut child,content,now,true);
    }else if app.np_tab==NpTab::UpNext{
        let mut child=ui.new_child(egui::UiBuilder::new().max_rect(content));child.set_clip_rect(content);
        super::shell::queue_list(app,&mut child,"mha-car-queue");
    }else{
        let side=content.height().min(content.width()*0.37).max(1.0);
        let art=Rect::from_center_size(pos2(content.left()+side/2.0,content.center().y),Vec2::splat(side));
        widgets::paint_cover(ui,art,&track.thumbs,5.0,1.0);
        let info=Rect::from_min_max(pos2(art.right()+14.0,content.top()),content.max);
        let tw=info.width().max(1.0);
        widgets::text_at_elided(ui,info.min+vec2(0.0,4.0),&track.title,theme::bold((info.height()*0.14).clamp(17.0,25.0)),Color32::WHITE,tw);
        widgets::text_at_elided(ui,info.min+vec2(0.0,32.0),&track.artist_line(),theme::regular(14.0),Color32::from_gray(210),tw);
        let button_h=(info.height()*0.24).clamp(26.0,42.0);
        let switch=Rect::from_min_size(pos2(info.left(),info.top()+52.0),vec2((tw*0.58).max(1.0),button_h));
        let has=track.has_video()||app.song_video().is_some();
        if mha_car_button(ui,switch,if app.show_video&&!has{"Buscando video…"}else{"Ver video"},has){
            if track.has_video(){if !app.show_video{app.actions.push(Action::ToggleVideo);}else{app.play_listed_upload();}}
            else{app.actions.push(Action::SongVideo(true));}
        }
        let ar=Rect::from_min_max(pos2(info.left(),switch.bottom()+4.0),info.max);
        if ar.height()>=38.0{
            let mut child=ui.new_child(egui::UiBuilder::new().max_rect(ar).layout(egui::Layout::top_down(egui::Align::Min)));
            child.set_clip_rect(ar);child.set_max_width(ar.width());
            mobile_song_actions(app,&mut child,&track);
            let jump=ui.ctx().data(|d|d.get_temp::<bool>(egui::Id::unique("mha-scroll-queue"))).unwrap_or(false);
            if jump{ui.ctx().data_mut(|d|d.insert_temp(egui::Id::unique("mha-scroll-queue"),false));app.np_tab=NpTab::UpNext;}
        }
    }
    ui.painter().rect_filled(transport.expand2(vec2(4.0,3.0)),5.0,Color32::from_rgb(39,34,50));
    mha_car_transport(app,ui,transport);
}
'''
p.write_text(s)
p=root/"src/ui/pages.rs";s=p.read_text()
# The old shelf sized cards from remaining vertical room and capped them at
# 100 points, leaving half the horizontal screen unused. Use width instead.
s=change(s,'    let h=ui.available_height().min(ui.ctx().content_rect().height()-120.0);\n    let side=((h-52.0)*0.5-17.0).clamp(40.0,100.0).min((ui.available_width()/3.0).max(40.0));\n    let rows=if n>1{2}else{1};','''    let rows=if n>1{2}else{1};
    let room=ui.available_width().max(1.0);
    let visible=n.div_ceil(rows).clamp(3,6);
    let side=((room-8.0*(visible-1) as f32)/visible as f32).max(1.0);
    let label_h=22.0;''')
s=change(s,'ui.allocate_exact_size(vec2(side,side+18.0),Sense::click())','ui.allocate_exact_size(vec2(side,side+label_h),Sense::click())')
s=change(s,'&c.title,theme::regular(11.0),theme::text(),side);','&c.title,theme::semibold(13.0),theme::text(),side);')
# Make the search top result a shallow, full-width row in car mode.
s=change(s,'fn top_result(ui: &mut Ui, c: &Card, liked: bool, pick: bool, acts: &mut Vec<Action>) {','''fn top_result(ui: &mut Ui, c: &Card, liked: bool, pick: bool, acts: &mut Vec<Action>) {
    #[cfg(target_os="android")]
    if super::mha_native::mha_car(){
        ui.label(RichText::new(crate::tr!("nav-top-result")).font(theme::bold(18.0)));
        let w=ui.available_width().max(1.0);
        let h=(ui.ctx().content_rect().height()*0.22).clamp(60.0,92.0);
        let (r,hit)=ui.allocate_exact_size(vec2(w,h),Sense::click());
        ui.painter().rect_filled(r,5.0,theme::glass(0.13));
        let art=Rect::from_min_size(r.min+vec2(5.0,5.0),Vec2::splat(h-10.0));
        paint_cover(ui,art,&c.thumbs,5.0,1.0);
        let pc=pos2(r.right()-h*0.5,r.center().y);
        let play=ui.interact(Rect::from_center_size(pc,Vec2::splat(h*0.76)),hit.id.with("car-top-play"),Sense::click());
        let active=widgets::active_state(ui,&c.target);
        ui.painter().circle_filled(pc,h*0.32,Color32::WHITE);
        widgets::play_pause_glyph(ui,pc,12.0,Color32::from_gray(20),active==Some(true));
        let x=art.right()+12.0;let tw=(pc.x-h*0.5-x).max(1.0);
        widgets::text_at_elided(ui,pos2(x,r.top()+h*0.18),&c.title,theme::bold(20.0),theme::text(),tw);
        widgets::text_at_elided(ui,pos2(x,r.top()+h*0.58),&c.subtitle,theme::regular(13.0),theme::text_dim(),tw);
        if play.clicked(){acts.push(match &c.target{_ if active.is_some()=>Action::TogglePlay,Target::Song(t)=>Action::Radio(t.clone()),t=>Action::PlayCollection(t.clone(),false)});}
        else if hit.clicked(){acts.push(match &c.target{Target::Song(t) if pick=>Action::TransferPick(t.clone()),t=>Action::Open(t.clone())});}
        hit.context_menu(|ui|widgets::card_menu_contents(ui,c,liked,None,acts));
        return;
    }''')
s=change(s,'    if ui.available_width() >= TOP_RESULT_W + TOP_RESULT_GAP + SONGS_MIN_W {','''    let car_search={#[cfg(target_os="android")]{super::mha_native::mha_car()}#[cfg(not(target_os="android"))]{false}};
    if !car_search && ui.available_width() >= TOP_RESULT_W + TOP_RESULT_GAP + SONGS_MIN_W {''')
s=change(s,'            ui.add_space(26.0);\n            songs(ui, acts);','            ui.add_space(if car_search{6.0}else{26.0});\n            songs(ui, acts);')
# Shorter vertical gaps make the first few results immediately visible.
a=s.index('fn search(app:');b=s.index('\n/// The videos the search page shows',a)
t=s[a:b].replace('ui.add_space(26.0);','ui.add_space(if car_search{10.0}else{26.0});')
# car_search must be in scope before the closures.
t=t.replace('    let car_search={#[cfg(target_os="android")]{super::mha_native::mha_car()}#[cfg(not(target_os="android"))]{false}};\n','')
t=t.replace('    let pick = super::transfer::pick_banner(app, ui);','    let car_search={#[cfg(target_os="android")]{super::mha_native::mha_car()}#[cfg(not(target_os="android"))]{false}};\n    let pick = super::transfer::pick_banner(app, ui);',1)
s=s[:a]+t+s[b:]
# Use all the available page width in the car, but preserve original phone layout.
s=change(s,'        ui.set_max_width((ui.available_width() - if cfg!(target_os = "android") { 2.0 } else { 20.0 }).max(0.0));','''        let gap={#[cfg(target_os="android")]{if super::mha_native::mha_car(){4.0}else{2.0}}#[cfg(not(target_os="android"))]{20.0}};
        ui.set_max_width((ui.available_width()-gap).max(0.0));''')
p.write_text(s)

# Compact car navigation and mini-player with larger hit targets.
p=root/"src/ui/shell.rs";s=p.read_text()
a=s.index('pub fn mobile_nav(');b=s.index('\n}',a)+2;t=s[a:b]
t=t.replace('vec2(w,if car{46.0}else{54.0})','vec2(w,if car{r.height()}else{54.0})')
t=t.replace('theme::regular(10.0),color,(w-5.0).max(10.0)','theme::regular(if car{12.0}else{10.0}),color,(w-5.0).max(10.0)')
s=s[:a]+t+s[b:]
a=s.index('pub fn mobile_player(');b=s.index('\n}',a)+2;t=s[a:b]
t=t.replace('let control=36.0_f32.min((r.width()*0.10).max(27.0));','let control=if car{(r.width()*0.095).clamp(36.0,58.0)}else{36.0_f32.min((r.width()*0.10).max(27.0))};')
t=t.replace('vec2(control,if car{36.0}else{49.0})','vec2(control,if car{(r.bottom()-y-4.0).max(25.0)}else{49.0})')
s=s[:a]+t+s[b:]
p.write_text(s)


# Music Mha 0.5.6: original animated appearance, height-aware shelves,
# track-specific cover art and lower-cost video rendering on CarBox.
p=root/"Cargo.toml";s=p.read_text();s=change(s,'\nversion = "0.5.5"\n','\nversion = "0.5.6"\n');p.write_text(s)
p=root/"src/ui/mod.rs";s=p.read_text()
s=change(s,'            theme::set_mode(&ctx,false);\n            let rect=screen.intersect(ui.max_rect());','            theme::set_mode(&ctx,false);\n            shell::background_clock(self,now);\n            let rect=screen.intersect(ui.max_rect());')
# Track the actual car video view, rather than pausing work just because a
# song has a video associated with it.
s=change(s,'        if mha_native::mha_car() && self.np_open && self.current().is_some() {','''        if mha_native::mha_car() && self.np_open && self.current().is_some() {
            crate::video::mha_car_video_visible(self.shown_video().is_some()&&self.playing());''')
s=change(s,"        // How far each album or playlist being downloaded has got, for its cover's veil.","        #[cfg(target_os=\"android\")]\n        crate::video::mha_car_video_visible(false);\n        // How far each album or playlist being downloaded has got, for its cover's veil.")
p.write_text(s)
p=root/"src/ui/shell.rs";s=p.read_text()
s=change(s,'fn mobile_progress_wave(app:&App,ui:&Ui,line:Rect,ratio:f32,animated:bool){','pub(super) fn mobile_progress_wave(app:&App,ui:&Ui,line:Rect,ratio:f32,animated:bool){')
s=change(s,'    let h=if super::mha_native::mha_car(){36.0}else{46.0};','    let car=super::mha_native::mha_car();\n    if car{ui.add_space(8.0);}\n    let h=if car{52.0}else{46.0};')
s=change(s,'let edit=ui.put(editrect,egui::TextEdit::singleline(&mut app.search_text).hint_text(if local{"Busca en tu biblioteca"}else{crate::tr!("nav-search-music")}).desired_width(editrect.width()));','let edit=ui.put(editrect,egui::TextEdit::singleline(&mut app.search_text).hint_text(if local{"Busca en tu biblioteca"}else{crate::tr!("nav-search-music")}).desired_width(editrect.width()).font(egui::TextStyle::Body).min_size(editrect.size()));')
# Preserve collection artwork on cards, but never use it to render a song.
s=change(s,'if let Some(t)=&track {widgets::paint_cover(ui,art,&t.thumbs,6.0,1.0);}','if let Some(t)=&track {widgets::paint_cover(ui,art,&crate::mha_art::mha_song_thumbs(t),6.0,1.0);}')
p.write_text(s)
p=root/"src/mha_art.rs";s=p.read_text()
s+=r'''
pub fn mha_song_thumbs(t:&Track)->Vec<Thumb>{
    // Local tags and per-track artwork always win over collection artwork.
    let mut thumbs=t.thumbs.iter().filter(|x|!x.url.starts_with("mha-collection:")&&!x.url.starts_with("mha-track:")).cloned().collect::<Vec<_>>();
    if crate::downloads::mha_index_has(&t.id){return local_thumbs(t)}
    if thumbs.is_empty(){thumbs=local_thumbs(t);}
    thumbs
}
'''
p.write_text(s)
p=root/"src/ui/nowplaying.rs";s=p.read_text()
s=change(s,'    let fill=if active{Color32::from_rgb(118,64,150)}else if hit.is_pointer_button_down_on(){Color32::from_gray(85)}else{Color32::from_rgba_unmultiplied(48,43,57,224)};','''    let accent=ui.ctx().data(|d|d.get_temp::<Color32>(egui::Id::unique("accent"))).unwrap_or(Color32::from_rgb(180,153,230));
    let fill=if active{theme::lerp_color(Color32::from_gray(24),accent,0.63)}else if hit.is_pointer_button_down_on(){theme::with_alpha(accent,0.55)}else{theme::glass(0.15)};''')
a=s.index('fn mha_car_transport(');b=s.index('\n}',a)+2;t=s[a:b]
t=t.replace('        let x=line.left()+line.width()*pos/total;\n        ui.painter().rect_filled(Rect::from_min_max(line.min,pos2(x,line.bottom())),2.0,app.accent_color());\n        ui.painter().circle_filled(pos2(x,line.center().y),5.0,Color32::WHITE);','        super::shell::mobile_progress_wave(app,ui,line,pos/total,app.playing()&&app.seek_drag.is_none()&&app.shown_video().is_none());')
t=t.replace('if i==2{ui.painter().circle_filled(cell.center(),size/2.0,Color32::WHITE);}','if i==2{ui.painter().circle_filled(cell.center(),size/2.0,app.accent_color());}')
t=t.replace('else if active||hit.is_pointer_button_down_on(){ui.painter().rect_filled(cell.shrink(3.0),5.0,Color32::from_white_alpha(35));}','else if active||hit.is_pointer_button_down_on(){ui.painter().rect_filled(cell.shrink(3.0),5.0,theme::with_alpha(app.accent_color(),0.24));}')
s=s[:a]+t+s[b:]
a=s.index('pub(super) fn mha_car_player(');t=s[a:]
t=t.replace('d.remove::<bool>(egui::Id::new("mha-car-video-parked"));','')
t=t.replace('    ui.painter().rect_filled(area,0.0,Color32::from_rgb(24,20,33));','    backdrop(app,ui,area,area,now,None);')
t=t.replace('        widgets::paint_cover(ui,art,&track.thumbs,5.0,1.0);','''        let thumbs=crate::mha_art::mha_song_thumbs(&track);
        widgets::paint_cover(ui,art,&thumbs,5.0,1.0);
        let px=(side*ui.ctx().pixels_per_point()) as u32;
        if let Some((tex,shown))=cover_clip(app,ui.ctx(),&track,px,now){
            egui::Image::from_texture(&tex).corner_radius(5.0).tint(Color32::WHITE.gamma_multiply(shown)).paint_at(ui,art);
        }''')
t=t.replace('    ui.painter().rect_filled(transport.expand2(vec2(4.0,3.0)),5.0,Color32::from_rgb(39,34,50));','    ui.painter().rect_filled(transport.expand2(vec2(4.0,3.0)),5.0,theme::glass(0.12));')
s=s[:a]+t
# Retain a parked-use confirmation for the session, not each song or audio switch.
s=s.replace('        d.remove::<bool>(egui::Id::new("mha-car-video-parked"));\n','')
# A separate car playback quality is used at the request site, without changing
# the phone preference or discarding existing downloads.
s=change(s,'max_height: app.video_quality });\n    }\n    // On its way at another quality','max_height: { #[cfg(target_os="android")] { if super::mha_native::mha_car(){super::mha_native::mha_car_quality()}else{app.video_quality} } #[cfg(not(target_os="android"))] {app.video_quality} } });\n    }\n    // On its way at another quality')
# Skip backdrop/ambient/content analysis for full-screen car video. The frame
# is already the background and these CPU passes are redundant.
s=change(s,'        if app.look().background.video_backdrop && ctx.input(|i| i.time) - app.video_art_at > 0.25 {','        let car_video={#[cfg(target_os="android")]{super::mha_native::mha_car()&&app.np_open}#[cfg(not(target_os="android"))]{false}};\n        if !car_video && app.look().background.video_backdrop && ctx.input(|i| i.time) - app.video_art_at > 0.25 {')
s=change(s,'        if app.ambient_light {\n            let colors = crate::video::glow_colors','        if !car_video && app.ambient_light {\n            let colors = crate::video::glow_colors')
s=change(s,'        if app.video_fill && app.video_full && now - app.video_content_at > 0.5 {','        if !car_video && app.video_fill && app.video_full && now - app.video_content_at > 0.5 {')
p.write_text(s)
p=root/"src/ui/mha_native.rs";s=p.read_text()
s+=r'''
static MHA_CAR_QUALITY:std::sync::LazyLock<std::sync::atomic::AtomicU32>=std::sync::LazyLock::new(||{
    let q=std::fs::read_to_string(crate::data_dir().join("mha-car-quality.txt")).ok().and_then(|s|s.trim().parse::<u32>().ok()).filter(|v|[360,480,720,1080].contains(v)).unwrap_or(480);
    std::sync::atomic::AtomicU32::new(q)
});
pub(super) fn mha_car_quality()->u32{MHA_CAR_QUALITY.load(std::sync::atomic::Ordering::Relaxed)}
pub(super) fn mha_car_quality_settings(ui:&mut egui::Ui,app:&mut App){
    let before=mha_car_quality();let mut q=before;
    ui.label("Resolución de video CarBox");
    ui.horizontal_wrapped(|ui|{for h in [360,480,720,1080]{ui.radio_value(&mut q,h,format!("{h}p"));}});
    if q!=before{
        MHA_CAR_QUALITY.store(q,std::sync::atomic::Ordering::Relaxed);
        let _=std::fs::write(crate::data_dir().join("mha-car-quality.txt"),q.to_string());
        if mha_car(){app.video=None;app.video_frame=None;ui.ctx().request_repaint();}
    }
    ui.label("Motor actual: OpenH264 (software). Los archivos existentes conservan su resolución original.");
}
'''
p.write_text(s)
p=root/"src/ui/pages.rs";s=p.read_text()
s=change(s,'    page_title(ui, crate::tr!("nav-explore"));','''    #[cfg(target_os="android")]
    if !super::mha_native::mha_car(){page_title(ui,crate::tr!("nav-explore"));}
    #[cfg(not(target_os="android"))]
    page_title(ui, crate::tr!("nav-explore"));''')
s=change(s,'    let visible=n.div_ceil(rows).clamp(3,6);\n    let side=((room-8.0*(visible-1) as f32)/visible as f32).max(1.0);\n    let label_h=22.0;','''    // The scroll area's clipped viewport is the real visible page height.
    // Use height as the hard limit, even when only a few covers are present.
    let clip=ui.clip_rect().intersect(ui.ctx().content_rect());
    let label_h=18.0;
    let heading=if title.is_empty(){0.0}else{22.0};
    let budget=(clip.height()-heading-12.0).max(1.0);
    let max_side=((budget-3.0*(rows-1) as f32)/rows as f32-label_h).max(1.0);
    let home=id.starts_with("mha-")&&!id.starts_with("mha-car");
    let cols=if home{7.0}else{6.0};
    let width_side=((room-8.0*(cols-1.0))/cols).max(1.0);
    let side=max_side.min(width_side);''')
s=change(s,'fn settings_videos(app: &mut App, ui: &mut Ui) {','fn settings_videos(app: &mut App, ui: &mut Ui) {\n    #[cfg(target_os="android")]\n    super::mha_native::mha_car_quality_settings(ui,app);')
p.write_text(s)
p=root/"src/ui/playback.rs";s=p.read_text()
# The original art request uses the song identifier. Explicitly strip synthetic
# collection thumbnails before requesting the song's accent and background.
s=change(s,'        let (key, url) = (track.id.clone(), backend::art_url(track));','''        #[cfg(target_os="android")]
        let (key,url)={let mut t=track.clone();t.thumbs.retain(|x|!x.url.starts_with("mha-collection:"));(t.id.clone(),backend::art_url(&t))};
        #[cfg(not(target_os="android"))]
        let (key, url) = (track.id.clone(), backend::art_url(track));''')
p.write_text(s)
p=root/"src/video.rs";s=p.read_text()
# Reuse a local file handle per decoder thread. Keep the range reader bounded.
s=change(s,'use std::io::{Read,Seek,SeekFrom};let mut f=std::fs::File::open(path)?;f.seek(SeekFrom::Start(at))?;\n                let remaining=(self.to-at+1).min(1024*1024) as usize;let mut bytes=vec![0;remaining];f.read_exact(&mut bytes)?;buf.extend_from_slice(&bytes);return Ok(true);','''use std::io::{Read,Seek,SeekFrom};
                thread_local!{static LOCAL:std::cell::RefCell<Option<(String,std::fs::File)>>=const{std::cell::RefCell::new(None)};}
                let remaining=(self.to-at+1).min(4*1024*1024) as usize;
                LOCAL.with(|slot|->anyhow::Result<()>{
                    let mut cached=slot.borrow_mut();
                    if cached.as_ref().is_none_or(|(name,_)|name!=path){*cached=Some((path.to_owned(),std::fs::File::open(path)?));}
                    let f=&mut cached.as_mut().unwrap().1;
                    f.seek(SeekFrom::Start(at))?;
                    let old=buf.len();buf.resize(old+remaining,0);f.read_exact(&mut buf[old..])?;Ok(())
                })?;return Ok(true);''')
# At 720p/1080p software fallback, downsample the RGB conversion for the car.
# H.264 decoding itself is still software; existing downloaded data is untouched.
s=change(s,'                let frame = Frame { pts, image: to_image(&yuv, track.colors) };','''                #[cfg(target_os="android")]
                let image=if MHA_CAR_VIDEO_VISIBLE.load(Ordering::Relaxed){
                    let (_,h)=yuv.dimensions();let step=if h>540{2}else{1};
                    scaled_image(&yuv,step,track.colors)
                }else{to_image(&yuv,track.colors)};
                #[cfg(not(target_os="android"))]
                let image=to_image(&yuv,track.colors);
                let frame = Frame { pts, image };''')
s+=r'''
#[cfg(target_os="android")]
static MHA_CAR_VIDEO_VISIBLE:std::sync::atomic::AtomicBool=std::sync::atomic::AtomicBool::new(false);
#[cfg(target_os="android")]
pub fn mha_car_video_visible(on:bool){MHA_CAR_VIDEO_VISIBLE.store(on,std::sync::atomic::Ordering::Relaxed);}
#[cfg(target_os="android")]
pub fn mha_car_video_busy()->bool{MHA_CAR_VIDEO_VISIBLE.load(std::sync::atomic::Ordering::Relaxed)}
'''
# Record actual playback throughput and dropped frames; aggregate once per 5s.
s=change(s,'        let mut due = None;\n        while frames.front().is_some_and(|f| f.pts <= now) {\n            due = frames.pop_front();\n        }\n        due','''        let mut due = None;
        #[cfg(target_os="android")]
        let mut dropped=0u64;
        while frames.front().is_some_and(|f| f.pts <= now) {
            #[cfg(target_os="android")]
            if due.is_some(){dropped+=1;}
            due = frames.pop_front();
        }
        #[cfg(target_os="android")]
        if due.is_some(){
            static METRICS:std::sync::Mutex<Option<(std::time::Instant,u64,u64)>>=std::sync::Mutex::new(None);
            let mut metrics=METRICS.lock().unwrap();
            let m=metrics.get_or_insert_with(||(std::time::Instant::now(),0,0));
            m.1+=1;m.2+=dropped;
            if m.0.elapsed().as_secs()>=5{
                crate::mha_diag::event("video_perf",&format!("decoder=OpenH264 height={} fps={:.1} dropped_due={} queued={}",self.height,m.1 as f64/m.0.elapsed().as_secs_f64(),m.2,frames.len()));
                *m=(std::time::Instant::now(),0,0);
            }
        }
        due''')
p.write_text(s)
p=root/"src/backend.rs";s=p.read_text()
s=change(s,'if mha_pair_paused()||mha_purge_busy()||crate::downloads::scanning()||crate::mha_portable::busy(){continue}','if mha_pair_paused()||mha_purge_busy()||crate::downloads::scanning()||crate::mha_portable::busy()||crate::video::mha_car_video_busy(){continue}')
p.write_text(s)


# Music Mha 0.5.7 — adaptive car layout and local audio transfer.
p=root/"Cargo.toml";s=p.read_text();s=change(s,'\nversion = "0.5.6"\n','\nversion = "0.5.7"\n');p.write_text(s)
p=root/"src/ui/responses.rs";s=p.read_text()
s=change(s,'            Resp::VideoStream { video_id, max_height, stream } => {\n                // Not one asked for before the quality changed.','''            Resp::VideoStream { video_id, max_height, stream } => {
                #[cfg(target_os="android")]
                let expected=if super::mha_native::mha_car(){super::mha_native::mha_car_quality()}else{self.video_quality};
                #[cfg(not(target_os="android"))]
                let expected=self.video_quality;
                // Match the same resolution used by the request.''')
s=change(s,'                    && max_height == self.video_quality','                    && max_height == expected')
p.write_text(s)
p=root/"src/ui/nowplaying.rs";s=p.read_text()
# Retry at most twice and then expose an explicit retry/audio control.
a=s.index('fn mha_car_video(');b=s.index('\n#[cfg(target_os="android")]\npub(super) fn mha_car_player',a);t=s[a:b]
t=t.replace('if fresh{ui.ctx().data_mut(|d|{d.insert_temp(id,video.id.clone());d.insert_temp(touched,now);});}','''let retry_id=egui::Id::new("mha-car-video-retry");
    if fresh{ui.ctx().data_mut(|d|{d.insert_temp(id,video.id.clone());d.insert_temp(touched,now);d.insert_temp(retry_id,(now,0u8));});}''')
t=t.replace('    if let Some(tex)=video_frame(app,ui.ctx(),video){','''    let frame=video_frame(app,ui.ctx(),video);
    if frame.is_none(){
        let (at,tries)=ui.ctx().data(|d|d.get_temp::<(f64,u8)>(retry_id)).unwrap_or((now,0));
        if now-at>12.0&&tries<2{
            app.video=None;app.video_frame=None;
            ui.ctx().data_mut(|d|d.insert_temp(retry_id,(now,tries+1)));
            crate::mha_diag::event("car_video_retry",&format!("id={} try={}",video.id,tries+1));
        }
        ui.ctx().request_repaint_after(std::time::Duration::from_millis(200));
    }
    if let Some(tex)=frame{''')
t=t.replace('ui.painter().text(pos2(area.center().x,area.bottom()-24.0),egui::Align2::CENTER_CENTER,"Preparando video…",theme::regular(14.0),Color32::WHITE);','''let tries=ui.ctx().data(|d|d.get_temp::<(f64,u8)>(retry_id)).map_or(0,|x|x.1);
        let retry=Rect::from_center_size(pos2(area.center().x,area.center().y+30.0),vec2(170.0,38.0));
        if tries>=2 {
            if mha_car_button(ui,retry,"Reintentar video",true){app.video=None;app.video_frame=None;ui.ctx().data_mut(|d|d.insert_temp(retry_id,(now,0u8)));}
        }else{ui.painter().text(pos2(area.center().x,area.bottom()-24.0),egui::Align2::CENTER_CENTER,"Preparando video…",theme::regular(14.0),Color32::WHITE);}''')
t=t.replace('let show=fresh||!app.playing()||app.seek_drag.is_some()||now-last<4.0;','let show=fresh||app.video_frame.is_none()||!app.playing()||app.seek_drag.is_some()||now-last<4.0;')
s=s[:a]+t+s[b:]
a=s.index('pub(super) fn mha_car_player(');t=s[a:]
t=t.replace('    widgets::text_at_elided(ui,pos2(back.right()+8.0,header.center().y-9.0),&track.title,theme::semibold(14.0),Color32::WHITE,(header.width()-3.0*(tab_w+4.0)-65.0).max(1.0));','')
a2=t.index('        widgets::text_at_elided(ui,info.min+vec2(0.0,4.0)');b2=t.index('            let mut child=ui.new_child',a2)
t=t[:a2]+r'''        let h=info.height();
        let title_size=(h*0.18).clamp(17.0,29.0);
        widgets::text_at_elided(ui,info.min+vec2(0.0,h*0.06),&track.title,theme::bold(title_size),Color32::WHITE,tw);
        widgets::text_at_elided(ui,info.min+vec2(0.0,h*0.06+title_size+4.0),&track.artist_line(),theme::regular(15.0),Color32::from_gray(230),tw);
        if let Some(album)=&track.album{
            widgets::text_at_elided(ui,info.min+vec2(0.0,h*0.06+title_size+24.0),&album.name,theme::regular(13.0),Color32::from_gray(205),tw);
        }
        let action_y=(info.top()+h*0.52).max(info.top()+title_size+40.0).min(info.bottom()-40.0);
        let ar=Rect::from_min_size(pos2(info.left(),action_y),vec2(tw,40.0));
        if ar.height()>=38.0{
'''+t[b2:]
a2=t.index('    }\n    ui.painter().rect_filled(transport')
t=t[:a2]+r'''        if info.bottom()-ar.bottom()>=32.0{
            if let Some(next)=app.queue.index.and_then(|i|app.queue.tracks.get(i+1)){
                let next_rect=Rect::from_min_max(pos2(info.left(),ar.bottom()+5.0),info.max);
                ui.painter().rect_filled(next_rect,5.0,theme::glass(0.11));
                widgets::text_at_elided(ui,next_rect.min+vec2(8.0,2.0),"Siguiente canción",theme::regular(10.0),Color32::from_gray(210),tw-16.0);
                widgets::text_at_elided(ui,next_rect.min+vec2(8.0,15.0),&format!("{} · {}",next.title,next.artist_line()),theme::semibold(13.0),Color32::WHITE,tw-16.0);
                if ui.interact(next_rect,ui.scope_id().with("car-next-preview"),Sense::click()).clicked(){app.np_tab=NpTab::UpNext;}
            }
        }
'''+t[a2:]
s=s[:a]+t
p.write_text(s)
p=root/"src/ui/pages.rs";s=p.read_text()
s=s.replace('if cards.len()>=12{break;}','if cards.len()>=if super::mha_native::mha_car(){20}else{12}{break;}')
s=change(s,'    let cols=if home{7.0}else{6.0};\n    let width_side=((room-8.0*(cols-1.0))/cols).max(1.0);\n    let side=max_side.min(width_side);','''    let cols=(room/(max_side+8.0)).ceil().max(if home{7.0}else{6.0}).min(12.0);
    let side=max_side.min(((room-8.0*(cols-1.0))/cols).max(1.0));
    let shown=(n.div_ceil(rows) as f32).min(cols).max(1.0);
    let gap=if shown>1.0{((room-side*shown)/(shown-1.0)).clamp(8.0,32.0)}else{8.0};''')
a=s.index("fn mha_car_shelf<'a>");b=s.index('\n}',a)+2;t=s[a:b];t=t.replace('ui.spacing_mut().item_spacing.x=8.0;','ui.spacing_mut().item_spacing.x=gap;');s=s[:a]+t+s[b:]
# Translate the remaining preview action according to the actual selected locale.
s=s.replace('if app.locale.hl.starts_with("es"){"Ver todas las listas"}else{"See all playlists"}','"Ver todas las listas"')
s=change(s,'fn settings_downloads(app: &mut App, ui: &mut Ui) {','''fn settings_downloads(app: &mut App, ui: &mut Ui) {
    #[cfg(target_os="android")]
    {
        settings_section(ui,"Transferencia Wi-Fi",None,None,|ui|{
            if ui.button("Recibir por Wi-Fi").clicked(){super::mha_lan::receive();}
            if ui.button("Enviar biblioteca por Wi-Fi").clicked(){super::mha_lan::send_all();}
            ui.label("Music Mha en ambos dispositivos · misma red Wi-Fi.");
        });
    }''')
p.write_text(s)
p=root/"src/ui/shell.rs";s=p.read_text()
s=change(s,'.font(egui::TextStyle::Body).min_size(editrect.size())','.font(egui::TextStyle::Body).vertical_align(egui::Align::Center).min_size(editrect.size())')
p.write_text(s)
p=root/"src/ui/mod.rs";s=p.read_text()
s=change(s,'mod responses;','mod responses;\n#[cfg(target_os="android")]\nmod mha_lan;')
s=s.replace('mha_native::mha_share_dialog(self,&ctx);','mha_native::mha_share_dialog(self,&ctx);\n        #[cfg(target_os="android")]\n        mha_lan::dialog(&ctx);')
p.write_text(s)
p=root/"src/ui/mha_native.rs";s=p.read_text()
s=change(s,'        if ui.button("Compartir enlace").clicked(){pick=1;}','        if ui.button("Compartir enlace").clicked(){pick=1;}\n        if ui.button("Enviar por Wi-Fi").clicked(){pick=3;}')
s=change(s,'    if pick==1{\n        mha_share_send','    if pick==3{super::mha_lan::send(t.title.clone(),vec![t],false);return}\n    if pick==1{\n        mha_share_send')
p.write_text(s)
p=root/"src/ui/actions.rs";s=p.read_text()
s=change(s,'            Action::Share(target) => {\n                self.share_pending = Some(share_url(&target));','''            Action::Share(target) => {
                #[cfg(target_os="android")]
                {
                    match target{
                        Target::Song(t)=>super::mha_native::mha_share_choice(t),
                        target=>super::mha_lan::collection(self,target),
                    }
                    return;
                }
                #[cfg(not(target_os="android"))]
                {self.share_pending = Some(share_url(&target));''')
s=change(s,'                self.toast(crate::tr!("status-link-copied"));\n            }\n            Action::Pin','                self.toast(crate::tr!("status-link-copied"));}\n            }\n            Action::Pin')
p.write_text(s)
# Indexed import: use only locally authorized audio; never overwrite an existing file.
p=root/"src/downloads.rs";s=p.read_text()
s+=r'''
#[cfg(target_os="android")]
pub fn mha_lan_import(mut t:Track,tmp:&Path,ext:&str)->anyhow::Result<bool>{
    use sha2::{Digest,Sha256};
    let _save=MHA_SAVE_ONE.lock().unwrap_or_else(|e|e.into_inner());
    anyhow::ensure!(!crate::backend::mha_purge_busy()&&!scanning()&&!migrating(),"Biblioteca ocupada");
    if path(&t.id).is_some_and(|p|p.is_file()){return Ok(false)}
    anyhow::ensure!(mha_audio_valid(tmp),"Archivo de audio no compatible");
    let root=folder();let dir=root.join("Music Mha WiFi");std::fs::create_dir_all(&dir)?;
    anyhow::ensure!(dir.canonicalize()?.starts_with(root.canonicalize()?),"Carpeta no válida");
    let key=format!("{:x}",Sha256::digest(t.id.as_bytes()));
    let dest=dir.join(format!("{key}.{ext}"));
    anyhow::ensure!(!dest.exists(),"Archivo de destino ya existe sin índice");
    std::fs::rename(tmp,&dest)?;
    t.thumbs=crate::mha_art::local_thumbs(&t);
    let id=t.id.clone();
    let e=Entry{path:dest.clone(),duration_ms:t.duration.map(|n|n as u64*1000).unwrap_or_else(||mha_duration(&dest)),loudness_db:None,stands_for:None,videos:Vec::new(),song:None,track:Some(t.clone()),list:None};
    {let mut st=STATE.write().unwrap();st.index.insert(id.clone(),e);st.gone.remove(&id);st.saved.push(id.clone());st.relink();}
    write_index();LOOKS.fetch_add(1,std::sync::atomic::Ordering::Relaxed);
    if let Ok(tags)=read_tags(&dest){if let Some(bytes)=tags.cover{crate::mha_art::save(&id,&[],&bytes);}}
    Ok(true)
}
'''
p.write_text(s)
(root/"src/ui/mha_lan.rs").write_text(r'''
// Music Mha local transfer v1. Explicit opt-in on a trusted private network.
// No cloud, no ZIP, no remote-supplied paths; files verified before indexing.
use super::*;
use crate::model::{Track,Target};
use std::{io::{Read,Write},net::{TcpListener,TcpStream,UdpSocket,SocketAddr,Ipv4Addr},sync::{Mutex,atomic::{AtomicBool,Ordering}},time::{Duration,Instant},path::PathBuf};
use sha2::{Digest,Sha256};
const PORT:u16=47680;
const DISC:u16=47681;
static BUSY:AtomicBool=AtomicBool::new(false);
static CANCEL:AtomicBool=AtomicBool::new(false);
static PAUSE:AtomicBool=AtomicBool::new(false);
static SHOW:AtomicBool=AtomicBool::new(false);
static APPROVAL:Mutex<Option<bool>>=Mutex::new(None);
static OFFER:Mutex<String>=Mutex::new(String::new());
static STATUS:Mutex<String>=Mutex::new(String::new());
static CODE:Mutex<String>=Mutex::new(String::new());
static ADDRESS:Mutex<String>=Mutex::new(String::new());
static PEERS:Mutex<Vec<String>>=Mutex::new(Vec::new());
static DISCOVERING:AtomicBool=AtomicBool::new(false);
static PLAN:Mutex<Option<(String,Vec<Track>,bool)>>=Mutex::new(None);
static LINK:Mutex<Option<String>>=Mutex::new(None);
fn status(s:impl Into<String>){*STATUS.lock().unwrap()=s.into();}
fn checkpoint()->anyhow::Result<()>{
    while PAUSE.load(Ordering::Relaxed)&&!CANCEL.load(Ordering::Relaxed){std::thread::sleep(Duration::from_millis(150));}
    anyhow::ensure!(!CANCEL.load(Ordering::Relaxed),"Transferencia cancelada");Ok(())
}
struct Finish;
impl Drop for Finish{fn drop(&mut self){BUSY.store(false,Ordering::Release);OFFER.lock().unwrap().clear();CODE.lock().unwrap().clear();}}
fn begin()->bool{
    if BUSY.swap(true,Ordering::AcqRel){return false}
    CANCEL.store(false,Ordering::Release);PAUSE.store(false,Ordering::Release);true
}
fn put(s:&mut TcpStream,b:&[u8])->anyhow::Result<()>{
    anyhow::ensure!(b.len()<=1024*1024,"Mensaje demasiado largo");
    s.write_all(&(b.len() as u32).to_be_bytes())?;s.write_all(b)?;Ok(())
}
fn get(s:&mut TcpStream)->anyhow::Result<Vec<u8>>{
    let mut n=[0;4];s.read_exact(&mut n)?;let n=u32::from_be_bytes(n) as usize;
    anyhow::ensure!(n<=1024*1024,"Mensaje demasiado largo");let mut b=vec![0;n];s.read_exact(&mut b)?;Ok(b)
}
fn put_json(s:&mut TcpStream,v:&serde_json::Value)->anyhow::Result<()>{put(s,&serde_json::to_vec(v)?)}
fn get_json(s:&mut TcpStream)->anyhow::Result<serde_json::Value>{Ok(serde_json::from_slice(&get(s)?)?)}
fn ext_ok(s:&str)->bool{matches!(s,"m4a"|"opus"|"ogg"|"webm"|"aac"|"mp3"|"flac"|"wav")}
fn configure(s:&TcpStream)->anyhow::Result<()>{s.set_read_timeout(Some(Duration::from_secs(120)))?;s.set_write_timeout(Some(Duration::from_secs(120)))?;Ok(())}
fn local_ip()->String{
    UdpSocket::bind("0.0.0.0:0").ok().and_then(|s|{s.connect("192.0.2.1:9").ok()?;Some(s.local_addr().ok()?.ip().to_string())}).unwrap_or_else(||"Consulta la IP Wi-Fi del dispositivo".into())
}
pub(super) fn send(title:String,tracks:Vec<Track>,list:bool){
    if BUSY.load(Ordering::Acquire){return}
    *PLAN.lock().unwrap()=Some((title,tracks,list));
    SHOW.store(true,Ordering::Release);status("Selecciona el receptor y escribe su código.");
    discover();
}
pub(super) fn send_all(){
    if BUSY.load(Ordering::Acquire){return}
    SHOW.store(true,Ordering::Release);status("Preparando biblioteca…");
    std::thread::spawn(||send("Biblioteca Music Mha".into(),crate::downloads::all(),false));
}
pub(super) fn collection(app:&mut App,target:Target){
    match target{
        Target::Song(t)=>super::mha_native::mha_share_choice(t),
        Target::Playlist(id)=>{
            let p=super::mha_local::playlist(app,&id).or_else(||crate::mha_library::list_by_id(&format!("mha:download:{id}")));
            if let Some(p)=p{*LINK.lock().unwrap()=(!id.starts_with("mha:")).then(||format!("https://music.youtube.com/playlist?list={}",crate::ytm::list_id(&id)));send(p.title,p.tracks,true);}
            else{app.toast("Descarga la lista antes de transferirla por Wi-Fi".to_owned());}
        }
        Target::Album(id)|Target::Artist(id)=>{
            let is_artist=matches!(&app.page,Page::Artist(x) if x==&id);
            let all=crate::downloads::all();
            let tracks:Vec<_>=all.into_iter().filter(|t|t.album.as_ref().and_then(|a|a.id.as_deref())==Some(id.as_str())||t.artists.iter().any(|a|a.id.as_deref()==Some(id.as_str()))).collect();
            let title=tracks.first().and_then(|t|if is_artist{t.artists.first().map(|a|a.name.clone())}else{t.album.as_ref().map(|a|a.name.clone())}).unwrap_or_else(||"Colección Music Mha".into());
            send(title,tracks,false);
        }
        _=>app.toast("Esta colección no tiene audio local para transferir".to_owned())
    }
}
fn discover(){
    if DISCOVERING.swap(true,Ordering::AcqRel){return}
    std::thread::spawn(||{
        let _= (||->anyhow::Result<()>{
            let s=UdpSocket::bind("0.0.0.0:0")?;s.set_broadcast(true)?;s.set_read_timeout(Some(Duration::from_millis(400)))?;
            PEERS.lock().unwrap().clear();
            for _ in 0..4{
                let _=s.send_to(b"MHA_DISCOVER_1",(Ipv4Addr::BROADCAST,DISC));
                let mut b=[0;128];
                while let Ok((n,addr))=s.recv_from(&mut b){
                    if &b[..n]==b"MHA_RECEIVER_1"{
                        let ip=addr.ip().to_string();let mut peers=PEERS.lock().unwrap();if !peers.contains(&ip){peers.push(ip);}
                    }
                }
            }Ok(())
        })();DISCOVERING.store(false,Ordering::Release);
    });
}
pub(super) fn receive(){
    if !begin(){SHOW.store(true,Ordering::Release);return}
    PLAN.lock().unwrap().take();LINK.lock().unwrap().take();
    SHOW.store(true,Ordering::Release);
    std::thread::spawn(||{
        let _finish=Finish;
        let result=(||->anyhow::Result<()>{
            anyhow::ensure!(!crate::downloads::scanning()&&!crate::downloads::migrating()&&!crate::backend::mha_purge_busy(),"Biblioteca ocupada");
            let mut random=[0u8;4];getrandom::fill(&mut random).map_err(|_|anyhow::anyhow!("No se pudo generar código"))?;
            let code=format!("{:06}",u32::from_le_bytes(random)%1_000_000);
            *CODE.lock().unwrap()=code.clone();*ADDRESS.lock().unwrap()=local_ip();
            let listener=TcpListener::bind(("0.0.0.0",PORT))?;listener.set_nonblocking(true)?;
            let udp=UdpSocket::bind(("0.0.0.0",DISC)).ok();if let Some(u)=&udp{let _=u.set_nonblocking(true);}
            status("Visible en esta red. Esperando otro Music Mha.");
            let started=Instant::now();
            loop{
                checkpoint()?;
                anyhow::ensure!(started.elapsed()<Duration::from_secs(600),"Tiempo de recepción agotado");
                if let Some(u)=&udp{let mut b=[0u8;128];if let Ok((n,addr))=u.recv_from(&mut b){if &b[..n]==b"MHA_DISCOVER_1"{let _=u.send_to(b"MHA_RECEIVER_1",addr);}}}
                match listener.accept(){
                    Ok((mut s,peer))=>{
                        configure(&s)?;s.set_read_timeout(Some(Duration::from_secs(10)))?;
                        let hello=match get_json(&mut s){Ok(v)=>v,Err(_)=>continue};
                        if hello["protocol"]!="MHA1"||hello["code"].as_str()!=Some(code.as_str()){let _=put(&mut s,b"denied");continue}
                        let count=hello["count"].as_u64().unwrap_or(0);
                        if count==0||count>250_000{let _=put(&mut s,b"denied");continue}
                        let title=hello["title"].as_str().unwrap_or("Music Mha").chars().take(160).collect::<String>();
                        *APPROVAL.lock().unwrap()=None;*OFFER.lock().unwrap()=format!("{peer} quiere enviar {count} canciones: {title}");
                        let at=Instant::now();
                        let approved=loop{checkpoint()?;if let Some(v)=APPROVAL.lock().unwrap().take(){break v}if at.elapsed()>Duration::from_secs(60){break false}std::thread::sleep(Duration::from_millis(100));};
                        OFFER.lock().unwrap().clear();
                        if !approved{let _=put(&mut s,b"denied");continue}
                        configure(&s)?;put(&mut s,b"ok")?;
                        return receive_files(&mut s,count,&title,hello["playlist"].as_bool().unwrap_or(false))
                    }
                    Err(e) if e.kind()==std::io::ErrorKind::WouldBlock=>std::thread::sleep(Duration::from_millis(80)),
                    Err(e)=>return Err(e.into())
                }
            }
        })();
        if let Err(e)=result{status(format!("Recepción detenida: {e}"));}
    });
}
fn receive_files(s:&mut TcpStream,count:u64,title:&str,list:bool)->anyhow::Result<()>{
    let mut imported=0u64;let mut skipped=0u64;let mut tracks=Vec::new();
    let root=crate::downloads::folder();let staging=root.join(".music-mha").join("wifi-staging");
    std::fs::create_dir_all(&staging)?;
    anyhow::ensure!(staging.canonicalize()?.starts_with(root.canonicalize()?),"Carpeta no válida");
    let started=Instant::now();let mut transferred=0u64;
    for i in 0..count{
        checkpoint()?;
        let head=get_json(s)?;
        let t:Track=serde_json::from_value(head["track"].clone())?;
        anyhow::ensure!(!t.id.is_empty()&&t.id.len()<512,"Identificador no válido");
        let ext=head["ext"].as_str().unwrap_or("");
        let len=head["size"].as_u64().unwrap_or(0);
        anyhow::ensure!(ext_ok(ext)&&len>128&&len<=2*1024*1024*1024,"Audio no válido");
        if crate::downloads::path(&t.id).is_some_and(|p|p.is_file()){put(s,b"skip")?;skipped+=1;tracks.push(t);continue}
        put(s,b"send")?;
        let key=format!("{:x}",Sha256::digest(t.id.as_bytes()));
        let tmp=staging.join(format!("{key}.part"));
        let result=(||->anyhow::Result<bool>{
            let mut file=std::fs::OpenOptions::new().write(true).create_new(true).open(&tmp)?;
            let mut hash=Sha256::new();let mut remaining=len;let mut buf=vec![0u8;256*1024];
            while remaining>0{
                checkpoint()?;let n=remaining.min(buf.len() as u64) as usize;
                s.read_exact(&mut buf[..n])?;file.write_all(&buf[..n])?;hash.update(&buf[..n]);remaining-=n as u64;transferred+=n as u64;
                status(format!("Recibiendo {}/{} · {:.1} MB/s · {}",i+1,count,transferred as f64/1e6/started.elapsed().as_secs_f64().max(0.1),t.title));
            }
            file.sync_all()?;drop(file);
            let expected=get(s)?;
            anyhow::ensure!(expected==hash.finalize().to_vec(),"Verificación SHA-256 fallida");
            crate::downloads::mha_lan_import(t.clone(),&tmp,ext)
        })();
        let _=std::fs::remove_file(&tmp);
        match result{Ok(true)=>{imported+=1;tracks.push(t);put(s,b"ok")?;},Ok(false)=>{skipped+=1;tracks.push(t);put(s,b"ok")?;},Err(e)=>{let _=put(s,b"error");return Err(e)}}
    }
    if list&&!tracks.is_empty(){crate::mha_library::create(title,tracks)?;}
    put(s,b"complete")?;
    status(format!("Recibido: {imported} canciones nuevas · {skipped} existentes"));Ok(())
}
fn start_send(addr:String,code:String){
    if !begin(){return}
    let Some((title,tracks,list))=PLAN.lock().unwrap().take()else{BUSY.store(false,Ordering::Release);return};
    std::thread::spawn(move||{
        let _finish=Finish;
        let result=(||->anyhow::Result<()>{
            let ip:Ipv4Addr=addr.trim().parse()?;
            anyhow::ensure!(ip.is_private()||ip.is_link_local(),"Usa la dirección IPv4 privada del receptor");
            anyhow::ensure!(code.len()==6&&code.bytes().all(|b|b.is_ascii_digit()),"Código no válido");
            let mut items=Vec::new();let mut seen=std::collections::HashSet::new();
            for t in tracks{
                checkpoint()?;if !seen.insert(t.id.clone()){continue}
                if let Some(p)=crate::downloads::file_for(&t).filter(|p|p.is_file()){
                    let ext=p.extension().and_then(|v|v.to_str()).unwrap_or("").to_ascii_lowercase();
                    if ext_ok(&ext){if let Ok(m)=p.metadata(){if m.len()>128&&m.len()<=2*1024*1024*1024{items.push((t,p,ext,m.len()));}}}
                }
            }
            anyhow::ensure!(!items.is_empty(),"No hay archivos descargados para enviar");
            let mut s=TcpStream::connect_timeout(&SocketAddr::from((ip,PORT)),Duration::from_secs(8))?;
            configure(&s)?;put_json(&mut s,&serde_json::json!({"protocol":"MHA1","code":code,"count":items.len(),"title":title,"playlist":list}))?;
            status("Esperando autorización del receptor…");anyhow::ensure!(get(&mut s)?==b"ok","El receptor rechazó la transferencia");
            let count=items.len();let mut skipped=0;let mut sent=0;let mut bytes=0u64;let start=Instant::now();
            for (i,(t,p,ext,len)) in items.into_iter().enumerate(){
                checkpoint()?;put_json(&mut s,&serde_json::json!({"track":t,"ext":ext,"size":len}))?;
                let reply=get(&mut s)?;if reply==b"skip"{skipped+=1;continue}anyhow::ensure!(reply==b"send","Respuesta no válida");
                let mut file=std::fs::File::open(p)?;let mut hash=Sha256::new();let mut remaining=len;let mut buf=vec![0u8;256*1024];
                while remaining>0{checkpoint()?;let n=remaining.min(buf.len() as u64) as usize;file.read_exact(&mut buf[..n])?;s.write_all(&buf[..n])?;hash.update(&buf[..n]);remaining-=n as u64;bytes+=n as u64;
                    status(format!("Enviando {}/{} · {:.1} MB/s · {}",i+1,count,bytes as f64/1e6/start.elapsed().as_secs_f64().max(0.1),t.title));}
                put(&mut s,&hash.finalize())?;anyhow::ensure!(get(&mut s)?==b"ok","El receptor no guardó el archivo");sent+=1;
            }
            anyhow::ensure!(get(&mut s)?==b"complete","Recepción no confirmada");
            status(format!("Enviado: {sent} canciones · {skipped} ya existentes"));Ok(())
        })();
        if let Err(e)=result{status(format!("Envío detenido: {e}. Puedes reenviar la selección; se omiten archivos existentes."));}
    });
}
pub(super) fn dialog(ctx:&egui::Context){
    if !SHOW.load(Ordering::Acquire){return}
    ctx.request_repaint_after(Duration::from_millis(250));
    let busy=BUSY.load(Ordering::Acquire);let code=CODE.lock().unwrap().clone();let offer=OFFER.lock().unwrap().clone();
    let id=egui::Id::new("mha-wifi-dialog");
    let mut addr=ctx.data(|d|d.get_temp::<String>(id.with("addr"))).unwrap_or_default();
    let mut pin=ctx.data(|d|d.get_temp::<String>(id.with("pin"))).unwrap_or_default();
    egui::Modal::new(id).show(ctx,|ui|{
        ui.set_min_width(280.0);ui.heading("Music Mha · Wi-Fi");
        ui.label(STATUS.lock().unwrap().clone());
        if !code.is_empty(){ui.label(format!("IP: {}",ADDRESS.lock().unwrap()));ui.heading(format!("Código: {code}"));}
        if !offer.is_empty(){ui.label(&offer);ui.horizontal(|ui|{if ui.button("Aceptar").clicked(){*APPROVAL.lock().unwrap()=Some(true);}if ui.button("Rechazar").clicked(){*APPROVAL.lock().unwrap()=Some(false);}});}
        if !busy&&PLAN.lock().unwrap().is_some(){
            if ui.button("Buscar dispositivos").clicked(){discover();}
            for peer in PEERS.lock().unwrap().iter(){if ui.button(format!("Music Mha · {peer}")).clicked(){addr=peer.clone();}}
            ui.label("IP del receptor");ui.text_edit_singleline(&mut addr);
            ui.label("Código de 6 dígitos");ui.text_edit_singleline(&mut pin);
            if ui.button("Enviar audio por Wi-Fi").clicked(){start_send(addr.clone(),pin.clone());}
            if let Some(link)=LINK.lock().unwrap().clone(){if ui.button("Copiar enlace").clicked(){ctx.copy_text(link);}}
        }
        ui.label("Solo red privada de confianza. Audio autorizado; conexión local sin cifrado.");
        if busy{ui.horizontal(|ui|{
            let paused=PAUSE.load(Ordering::Relaxed);
            if ui.button(if paused{"Continuar"}else{"Pausar"}).clicked(){PAUSE.store(!paused,Ordering::Release);}
            if ui.button("Cancelar").clicked(){CANCEL.store(true,Ordering::Release);PAUSE.store(false,Ordering::Release);status("Cancelando transferencia…");}
        });}
        if ui.button(if busy{"Detener y cerrar"}else{"Cerrar"}).clicked(){CANCEL.store(true,Ordering::Release);PAUSE.store(false,Ordering::Release);SHOW.store(false,Ordering::Release);PLAN.lock().unwrap().take();LINK.lock().unwrap().take();}
    });
    ctx.data_mut(|d|{d.insert_temp(id.with("addr"),addr);d.insert_temp(id.with("pin"),pin);});
}
''')


# 0.5.8: authenticated encrypted LAN protocol v2, resumable media, native decoder.
p=root/"Cargo.toml";s=p.read_text();s=change(s,'\nversion = "0.5.7"\n','\nversion = "0.5.8"\n');s=change(s,'sha2 = "0.10.9"','sha2 = "0.10.9"\nspake2 = "0.4"');p.write_text(s)
p=root/"src/downloads.rs";s=p.read_text()
s+=r'''
#[cfg(target_os="android")]
pub fn mha_lan_lyrics(id:&str)->Option<std::path::PathBuf>{
    let p=lyrics_file(id)?;if p.is_file(){Some(p)}else{let q=crate::data_dir().join("lyrics").join(p.file_name()?);q.is_file().then_some(q)}
}
#[cfg(target_os="android")]
pub fn mha_lan_import_lyrics(id:&str,p:&Path)->anyhow::Result<()>{
    let bytes=std::fs::read(p)?;
    let set:LyricsSet=serde_json::from_slice(&bytes)?;
    anyhow::ensure!(!set.sources.is_empty(),"Letras vacías");
    let dest=lyrics_file(id).ok_or_else(||anyhow::anyhow!("Identificador no válido"))?;
    if !dest.exists(){crate::mha_portable::atomic(&dest,&bytes)?;}
    crate::mha_portable::update_lyrics(&[(id.to_owned(),1,0)]);
    Ok(())
}
'''
p.write_text(s)
p=root/"src/video.rs";s=p.read_text()
s+=r'''
#[cfg(target_os="android")]
pub fn mha_lan_video(t:&crate::model::Track)->Option<(crate::model::Track,std::path::PathBuf,serde_json::Value)>{
    let v=mha_saved_pair(&t.id).map(|v|v.video).or_else(||mha_local_stream(&t.id).map(|_|t.clone()))?;
    let meta=serde_json::from_slice(&std::fs::read(mha_video_meta(&v.id)).ok()?).ok()?;
    Some((v.clone(),mha_video_dir().join(format!("{}.mp4",mha_video_key(&v.id))),meta))
}
#[cfg(target_os="android")]
pub fn mha_lan_import_video(song:&str,v:&crate::model::Track,meta:&serde_json::Value,tmp:&std::path::Path)->anyhow::Result<()>{
    if mha_local_stream(&v.id).is_some(){return mha_save_pair(song,v)}
    let size=tmp.metadata()?.len();
    anyhow::ensure!(meta["size"].as_u64()==Some(size),"Tamaño de video inválido");
    let end=meta["index_end"].as_u64().ok_or_else(||anyhow::anyhow!("Falta índice"))?;
    let start=meta["index_start"].as_u64().ok_or_else(||anyhow::anyhow!("Falta índice"))?;
    let init=meta["init_end"].as_u64().ok_or_else(||anyhow::anyhow!("Falta cabecera"))?;
    anyhow::ensure!(init<start&&start<=end&&end<size&&end<8*1024*1024,"Índice inválido");
    let mut bytes=vec![0;end as usize+1];use std::io::Read;std::fs::File::open(tmp)?.read_exact(&mut bytes)?;
    anyhow::ensure!(find(&bytes[..=init as usize],&["moov"]).and_then(parse_track).is_some(),"Video H264 inválido");
    anyhow::ensure!(find(&bytes[start as usize..],&["sidx"]).and_then(|s|parse_index(s,end+1)).is_some(),"Índice de video inválido");
    let dir=mha_video_dir();std::fs::create_dir_all(&dir)?;
    let dest=dir.join(format!("{}.mp4",mha_video_key(&v.id)));
    anyhow::ensure!(!dest.exists(),"Ya existe un video sin índice");
    std::fs::rename(tmp,&dest)?;
    crate::mha_portable::atomic(&mha_video_meta(&v.id),&serde_json::to_vec(meta)?)?;
    crate::downloads::link_video(song,&v.id);mha_save_pair(song,v)
}
'''
p.write_text(s)
p=root/"src/ui/mha_lan.rs";s=p.read_text()
s=change(s,'static LINK:Mutex<Option<String>>=Mutex::new(None);','''static LINK:Mutex<Option<String>>=Mutex::new(None);
static OPTIONS:Mutex<(bool,bool,bool)>=Mutex::new((true,true,true));
static SOCKET:Mutex<Option<TcpStream>>=Mutex::new(None);
fn stop(){CANCEL.store(true,Ordering::Release);PAUSE.store(false,Ordering::Release);if let Some(s)=SOCKET.lock().unwrap().as_ref(){let _=s.shutdown(std::net::Shutdown::Both);}}
''')
s=change(s,'BUSY.store(false,Ordering::Release);OFFER.lock().unwrap().clear();CODE.lock().unwrap().clear();','SOCKET.lock().unwrap().take();BUSY.store(false,Ordering::Release);OFFER.lock().unwrap().clear();CODE.lock().unwrap().clear();')
# Authenticated PAKE, distinct directional keys, monotonically numbered AEAD records.
a=s.index('fn put(s:&mut TcpStream');b=s.index('fn ext_ok(',a)
s=s[:a]+r'''
fn raw_put(s:&mut TcpStream,b:&[u8])->anyhow::Result<()>{
    anyhow::ensure!(b.len()<=1024*1024+64,"Mensaje demasiado largo");
    s.write_all(&(b.len() as u32).to_be_bytes())?;s.write_all(b)?;Ok(())
}
fn raw_get(s:&mut TcpStream)->anyhow::Result<Vec<u8>>{
    let mut n=[0;4];s.read_exact(&mut n)?;let n=u32::from_be_bytes(n) as usize;
    anyhow::ensure!(n<=1024*1024+64,"Mensaje demasiado largo");let mut b=vec![0;n];s.read_exact(&mut b)?;Ok(b)
}
use chacha20poly1305::{ChaCha20Poly1305,KeyInit,aead::Aead};
struct Secure{socket:TcpStream,tx:ChaCha20Poly1305,rx:ChaCha20Poly1305,send:u64,recv:u64}
fn nonce(n:u64)->[u8;12]{let mut out=[0;12];out[4..].copy_from_slice(&n.to_be_bytes());out}
fn secure(mut socket:TcpStream,code:&str,client:bool)->anyhow::Result<Secure>{
    use spake2::{Spake2,Ed25519Group,Identity,Password};
    let p=Password::new(code.as_bytes());let a=Identity::new(b"Music Mha sender v2");let b=Identity::new(b"Music Mha receiver v2");
    let (state,msg)=if client{Spake2::<Ed25519Group>::start_a(&p,&a,&b)}else{Spake2::<Ed25519Group>::start_b(&p,&a,&b)};
    raw_put(&mut socket,&msg)?;let remote=raw_get(&mut socket)?;
    let key=state.finish(&remote).map_err(|_|anyhow::anyhow!("Código incorrecto o protocolo incompatible"))?;
    let hk=hkdf::Hkdf::<Sha256>::new(Some(b"Music Mha LAN v2"),&key);
    let mut keys=[0u8;64];hk.expand(b"sender to receiver / receiver to sender",&mut keys).map_err(|_|anyhow::anyhow!("Error de clave"))?;
    let (a,b)=keys.split_at(32);let (tx,rx)=if client{(a,b)}else{(b,a)};
    let mut s=Secure{socket,tx:ChaCha20Poly1305::new_from_slice(tx).unwrap(),rx:ChaCha20Poly1305::new_from_slice(rx).unwrap(),send:0,recv:0};
    put(&mut s,b"MHA2-confirm")?;anyhow::ensure!(get(&mut s)?==b"MHA2-confirm","Código incorrecto");
    *SOCKET.lock().unwrap()=Some(s.socket.try_clone()?);Ok(s)
}
fn put(s:&mut Secure,b:&[u8])->anyhow::Result<()>{
    anyhow::ensure!(b.len()<=1024*1024,"Mensaje demasiado largo");
    let n=nonce(s.send);let sealed=s.tx.encrypt((&n).into(),b).map_err(|_|anyhow::anyhow!("Error de cifrado"))?;
    s.send=s.send.checked_add(1).ok_or_else(||anyhow::anyhow!("Límite de sesión"))?;raw_put(&mut s.socket,&sealed)
}
fn get(s:&mut Secure)->anyhow::Result<Vec<u8>>{
    let b=raw_get(&mut s.socket)?;let n=nonce(s.recv);
    let plain=s.rx.decrypt((&n).into(),b.as_slice()).map_err(|_|anyhow::anyhow!("Verificación de sesión fallida"))?;
    s.recv=s.recv.checked_add(1).ok_or_else(||anyhow::anyhow!("Límite de sesión"))?;Ok(plain)
}
fn put_json(s:&mut Secure,v:&serde_json::Value)->anyhow::Result<()>{put(s,&serde_json::to_vec(v)?)}
fn get_json(s:&mut Secure)->anyhow::Result<serde_json::Value>{Ok(serde_json::from_slice(&get(s)?)?)}
'''+s[b:]
s=s.replace('MHA_DISCOVER_1','MHA_DISCOVER_2').replace('MHA_RECEIVER_1','MHA_RECEIVER_2')
s=change(s,'Ok((mut s,peer))=>{\n                        configure(&s)?;s.set_read_timeout(Some(Duration::from_secs(10)))?;\n                        let hello=match get_json(&mut s){Ok(v)=>v,Err(_)=>continue};\n                        if hello["protocol"]!="MHA1"||hello["code"].as_str()!=Some(code.as_str()){let _=put(&mut s,b"denied");continue}','''Ok((socket,peer))=>{
                        configure(&socket)?;socket.set_read_timeout(Some(Duration::from_secs(10)))?;
                        let mut s=match secure(socket,&code,false){Ok(v)=>v,Err(_)=>{std::thread::sleep(Duration::from_secs(1));continue}};
                        let hello=match get_json(&mut s){Ok(v)=>v,Err(_)=>continue};
                        if hello["protocol"]!="MHA2"{let _=put(&mut s,b"denied");continue}''')
s=s.replace('configure(&s)?;put(&mut s,b"ok")?;','configure(&s.socket)?;put(&mut s,b"ok")?;')
s=s.replace('quiere enviar {count} canciones','quiere enviar {count} archivos')
a=s.index('fn receive_files(');b=s.index('pub(super) fn dialog(',a)
s=s[:a]+r'''
#[derive(Clone)]
struct Item{track:Track,path:PathBuf,kind:String,ext:String,video:Option<Track>,meta:serde_json::Value}
fn digest(p:&std::path::Path)->anyhow::Result<(u64,String)>{
    let mut f=std::fs::File::open(p)?;let mut hash=Sha256::new();let mut size=0u64;let mut buf=vec![0;256*1024];
    loop{checkpoint()?;let n=f.read(&mut buf)?;if n==0{break}hash.update(&buf[..n]);size+=n as u64;}
    Ok((size,format!("{:x}",hash.finalize())))
}
fn receive_files(s:&mut Secure,count:u64,title:&str,list:bool)->anyhow::Result<()>{
    let root=crate::downloads::folder();let staging=crate::mha_portable::root().join("wifi-staging");
    std::fs::create_dir_all(&staging)?;
    anyhow::ensure!(staging.canonicalize()?.starts_with(root.canonicalize()?),"Carpeta no válida");
    let(mut imported,mut skipped)=(0u64,0u64);let mut tracks=Vec::new();let started=Instant::now();let mut bytes=0u64;
    for i in 0..count{
        checkpoint()?;anyhow::ensure!(crate::downloads::folder()==root,"Cambió la carpeta de descargas");
        let head=get_json(s)?;let t:Track=serde_json::from_value(head["track"].clone())?;
        anyhow::ensure!(!t.id.is_empty()&&t.id.len()<512,"Identificador no válido");
        let kind=head["kind"].as_str().unwrap_or("");let ext=head["ext"].as_str().unwrap_or("");
        let len=head["size"].as_u64().unwrap_or(0);let hash=head["hash"].as_str().unwrap_or("");
        anyhow::ensure!(hash.len()==64&&hash.bytes().all(|b|b.is_ascii_hexdigit())&&len>0&&len<=2*1024*1024*1024,"Archivo no válido");
        anyhow::ensure!(match kind{"audio"=>ext_ok(ext),"video"=>ext=="mp4","lyrics"=>ext=="json"&&len<=16*1024*1024,_=>false},"Tipo no válido");
        let video:Option<Track>=serde_json::from_value(head["video"].clone())?;
        let exists=match kind{"audio"=>crate::downloads::path(&t.id).is_some_and(|p|p.is_file()),"video"=>video.as_ref().is_some_and(|v|crate::video::mha_local_stream(&v.id).is_some()),"lyrics"=>crate::downloads::mha_has_lyrics(&t.id),_=>false};
        if exists{
            if kind=="video"{if let Some(v)=&video{crate::video::mha_save_pair(&t.id,v)?;}}
            if kind=="audio"{tracks.push(t);}
            put_json(s,&serde_json::json!({"skip":true}))?;skipped+=1;continue
        }
        let key=format!("{:x}",Sha256::digest(format!("{}:{kind}:{hash}",t.id).as_bytes()));
        let tmp=staging.join(format!("{key}.{ext}.part"));
        anyhow::ensure!(!std::fs::symlink_metadata(&tmp).is_ok_and(|m|m.file_type().is_symlink()),"Archivo temporal no válido");
        let mut file=std::fs::OpenOptions::new().create(true).append(true).open(&tmp)?;
        let mut at=file.metadata()?.len();
        if at>len{file.set_len(0)?;at=0;}
        put_json(s,&serde_json::json!({"offset":at}))?;
        while at<len{
            checkpoint()?;let chunk=get(s)?;anyhow::ensure!(!chunk.is_empty()&&chunk.len()<=256*1024&&at+chunk.len() as u64<=len,"Fragmento inválido");
            file.write_all(&chunk)?;at+=chunk.len() as u64;bytes+=chunk.len() as u64;
            status(format!("Recibiendo {}/{} · {}% · {:.1} MB/s · {}",i+1,count,at*100/len,bytes as f64/1e6/started.elapsed().as_secs_f64().max(0.1),t.title));
        }
        file.sync_all()?;drop(file);
        let (_,actual)=digest(&tmp)?;
        if actual!=hash{let _=std::fs::remove_file(&tmp);let _=put(s,b"error");anyhow::bail!("Verificación SHA-256 fallida")}
        // A final name with the correct extension is necessary for audio tag validation.
        let ready=staging.join(format!("{key}.{ext}"));std::fs::rename(&tmp,&ready)?;
        let result=match kind{
            "audio"=>crate::downloads::mha_lan_import(t.clone(),&ready,ext).map(|_|()),
            "video"=>crate::video::mha_lan_import_video(&t.id,video.as_ref().ok_or_else(||anyhow::anyhow!("Falta video"))?,&head["meta"],&ready),
            "lyrics"=>crate::downloads::mha_lan_import_lyrics(&t.id,&ready),
            _=>unreachable!()
        };
        if let Err(e)=result{if ready.exists(){let _=std::fs::rename(&ready,&tmp);}let _=put(s,b"error");return Err(e)}
        let _=std::fs::remove_file(ready);imported+=1;if kind=="audio"{tracks.push(t);}put(s,b"ok")?;
    }
    if list&&!tracks.is_empty(){crate::mha_library::create(title,tracks)?;}
    crate::downloads::mha_backup_now();
    put(s,b"complete")?;status(format!("Recibido: {imported} archivos nuevos · {skipped} existentes"));Ok(())
}
fn start_send(addr:String,code:String){
    if !begin(){return}
    let Some((title,tracks,list))=PLAN.lock().unwrap().clone()else{BUSY.store(false,Ordering::Release);return};
    let (audio,videos,lyrics)=*OPTIONS.lock().unwrap();
    std::thread::spawn(move||{
        let _finish=Finish;
        let result=(||->anyhow::Result<()>{
            let ip:Ipv4Addr=addr.trim().parse()?;
            anyhow::ensure!(ip.is_private()||ip.is_link_local(),"Usa la IPv4 privada del receptor");
            anyhow::ensure!(code.len()==6&&code.bytes().all(|b|b.is_ascii_digit()),"Código no válido");
            let mut items=Vec::new();let mut seen=std::collections::HashSet::new();
            for t in tracks{
                checkpoint()?;if !seen.insert(t.id.clone()){continue}
                if audio{if let Some(p)=crate::downloads::file_for(&t).filter(|p|p.is_file()){
                    let ext=p.extension().and_then(|v|v.to_str()).unwrap_or("").to_ascii_lowercase();
                    if ext_ok(&ext){items.push(Item{track:t.clone(),path:p,kind:"audio".into(),ext,video:None,meta:serde_json::Value::Null});}
                }}
                if videos{if let Some((v,p,m))=crate::video::mha_lan_video(&t){items.push(Item{track:t.clone(),path:p,kind:"video".into(),ext:"mp4".into(),video:Some(v),meta:m});}}
                if lyrics{if let Some(p)=crate::downloads::mha_lan_lyrics(&t.id){items.push(Item{track:t.clone(),path:p,kind:"lyrics".into(),ext:"json".into(),video:None,meta:serde_json::Value::Null});}}
            }
            anyhow::ensure!(!items.is_empty(),"No hay archivos de los tipos seleccionados");
            let socket=TcpStream::connect_timeout(&SocketAddr::from((ip,PORT)),Duration::from_secs(8))?;configure(&socket)?;
            let mut s=secure(socket,&code,true)?;
            put_json(&mut s,&serde_json::json!({"protocol":"MHA2","count":items.len(),"title":title,"playlist":list}))?;
            status("Esperando autorización del receptor…");anyhow::ensure!(get(&mut s)?==b"ok","El receptor rechazó la transferencia");
            let count=items.len();let(mut skipped,mut sent,mut bytes)=(0,0,0u64);let start=Instant::now();
            for (i,item) in items.into_iter().enumerate(){
                checkpoint()?;status(format!("Verificando {}/{} · {}",i+1,count,item.track.title));
                let(len,hash)=digest(&item.path)?;
                put_json(&mut s,&serde_json::json!({"track":item.track,"kind":item.kind,"ext":item.ext,"size":len,"hash":hash,"video":item.video,"meta":item.meta}))?;
                let reply=get_json(&mut s)?;if reply["skip"]==true{skipped+=1;continue}
                let mut at=reply["offset"].as_u64().ok_or_else(||anyhow::anyhow!("Respuesta inválida"))?;
                anyhow::ensure!(at<=len,"Punto de reanudación inválido");
                use std::io::{Seek,SeekFrom};let mut file=std::fs::File::open(item.path)?;file.seek(SeekFrom::Start(at))?;
                let mut buf=vec![0u8;256*1024];
                while at<len{checkpoint()?;let n=(len-at).min(buf.len() as u64) as usize;file.read_exact(&mut buf[..n])?;put(&mut s,&buf[..n])?;at+=n as u64;bytes+=n as u64;
                    status(format!("Enviando {}/{} · {}% · {:.1} MB/s · {}",i+1,count,at*100/len,bytes as f64/1e6/start.elapsed().as_secs_f64().max(0.1),item.track.title));}
                anyhow::ensure!(get(&mut s)?==b"ok","El receptor no guardó el archivo");sent+=1;
            }
            anyhow::ensure!(get(&mut s)?==b"complete","Recepción no confirmada");
            PLAN.lock().unwrap().take();status(format!("Enviado: {sent} archivos · {skipped} ya existentes"));Ok(())
        })();
        if let Err(e)=result{status(format!("Envío detenido: {e}. Reintenta la misma selección para continuar."));}
    });
}
'''+s[b:]
s=change(s,'            if ui.button("Enviar audio por Wi-Fi").clicked(){start_send(addr.clone(),pin.clone());}','''            {let mut o=OPTIONS.lock().unwrap();ui.checkbox(&mut o.0,"Música");ui.checkbox(&mut o.1,"Videos guardados");ui.checkbox(&mut o.2,"Letras offline");}
            if ui.button("Enviar por Wi-Fi").clicked(){start_send(addr.clone(),pin.clone());}''')
s=s.replace('Solo red privada de confianza. Audio autorizado; conexión local sin cifrado.','Conexión cifrada y autenticada por código. Solo contenido autorizado.')
s=s.replace('CANCEL.store(true,Ordering::Release);PAUSE.store(false,Ordering::Release);status("Cancelando transferencia…");','stop();status("Cancelando transferencia…");')
s=s.replace('CANCEL.store(true,Ordering::Release);PAUSE.store(false,Ordering::Release);SHOW.store(false,Ordering::Release);','stop();SHOW.store(false,Ordering::Release);')
p.write_text(s)
# Native MediaCodec for local H.264, with the existing software decoder as fallback.
p=root/"src/video.rs";s=p.read_text()
s=change(s,'                if let Err(e) = run(&stream, &http, &clock, &s) {','''                #[cfg(target_os="android")]
                if let Some(path)=stream.url.strip_prefix("mha-local-video:"){
                    match mha_codec::run(path,&clock,&s){
                        Ok(())=>return,
                        Err(e)=>{crate::mha_diag::event("video_decoder_fallback",&format!("{e}"));s.frames.lock().unwrap().clear();}
                    }
                }
                if let Err(e) = run(&stream, &http, &clock, &s) {''')
s+=r'''
#[cfg(target_os="android")]
#[path="mha_codec.rs"]
mod mha_codec;
'''
p.write_text(s)
(root/"src/mha_codec.rs").write_text(r'''
// Android NDK MediaExtractor + MediaCodec, standard YUV420 output buffers.
// Vendor-specific opaque layouts deliberately fall back to OpenH264.
use super::*;
use std::{ffi::{c_void,c_char,CStr},os::fd::AsRawFd,ptr};
type P=*mut c_void;
#[repr(C)]
struct Info{offset:i32,size:i32,pts:i64,flags:u32}
#[link(name="mediandk")]
unsafe extern "C"{
    fn AMediaExtractor_new()->P;
    fn AMediaExtractor_delete(p:P)->i32;
    fn AMediaExtractor_setDataSourceFd(p:P,fd:i32,offset:i64,length:i64)->i32;
    fn AMediaExtractor_getTrackCount(p:P)->usize;
    fn AMediaExtractor_getTrackFormat(p:P,i:usize)->P;
    fn AMediaExtractor_selectTrack(p:P,i:usize)->i32;
    fn AMediaExtractor_readSampleData(p:P,b:*mut u8,n:usize)->isize;
    fn AMediaExtractor_getSampleTime(p:P)->i64;
    fn AMediaExtractor_advance(p:P)->bool;
    fn AMediaExtractor_seekTo(p:P,t:i64,mode:i32)->i32;
    fn AMediaFormat_delete(p:P)->i32;
    fn AMediaFormat_getString(p:P,k:*const c_char,out:*mut *const c_char)->bool;
    fn AMediaFormat_getInt32(p:P,k:*const c_char,out:*mut i32)->bool;
    fn AMediaFormat_setInt32(p:P,k:*const c_char,v:i32);
    fn AMediaCodec_createDecoderByType(mime:*const c_char)->P;
    fn AMediaCodec_configure(p:P,f:P,s:P,c:P,flags:u32)->i32;
    fn AMediaCodec_start(p:P)->i32;
    fn AMediaCodec_stop(p:P)->i32;
    fn AMediaCodec_delete(p:P)->i32;
    fn AMediaCodec_flush(p:P)->i32;
    fn AMediaCodec_dequeueInputBuffer(p:P,t:i64)->isize;
    fn AMediaCodec_getInputBuffer(p:P,i:usize,n:*mut usize)->*mut u8;
    fn AMediaCodec_queueInputBuffer(p:P,i:usize,offset:i64,size:usize,pts:u64,flags:u32)->i32;
    fn AMediaCodec_dequeueOutputBuffer(p:P,info:*mut Info,t:i64)->isize;
    fn AMediaCodec_getOutputBuffer(p:P,i:usize,n:*mut usize)->*mut u8;
    fn AMediaCodec_releaseOutputBuffer(p:P,i:usize,render:bool)->i32;
    fn AMediaCodec_getOutputFormat(p:P)->P;
}
struct Extract(P);impl Drop for Extract{fn drop(&mut self){unsafe{AMediaExtractor_delete(self.0);}}}
struct Format(P);impl Drop for Format{fn drop(&mut self){unsafe{AMediaFormat_delete(self.0);}}}
struct Codec(P,bool);impl Drop for Codec{fn drop(&mut self){unsafe{if self.1{AMediaCodec_stop(self.0);}AMediaCodec_delete(self.0);}}}
fn ok(n:i32)->anyhow::Result<()>{anyhow::ensure!(n==0,"MediaCodec status {n}");Ok(())}
fn val(f:P,k:&CStr,default:i32)->i32{let mut v=default;unsafe{AMediaFormat_getInt32(f,k.as_ptr(),&mut v);}v}
struct Layout{w:usize,h:usize,stride:usize,slice:usize,kind:i32}
impl Layout{
    fn read(p:P)->anyhow::Result<Self>{
        let w=val(p,c"width",0);let h=val(p,c"height",0);let stride=val(p,c"stride",w).max(w);let slice=val(p,c"slice-height",h).max(h);let kind=val(p,c"color-format",0);
        anyhow::ensure!(w>0&&h>0&&w<=4096&&h<=4096&&stride<=8192&&slice<=8192&&matches!(kind,19|21),"Formato de salida no compatible ({kind})");
        // Avoid interpreting cropped or proprietary buffers as linear YUV.
        anyhow::ensure!(val(p,c"crop-left",0)==0&&val(p,c"crop-top",0)==0,"Recorte de hardware no compatible");
        Ok(Self{w:w as usize,h:h as usize,stride:stride as usize,slice:slice as usize,kind})
    }
    fn image(&self,b:&[u8])->anyhow::Result<egui::ColorImage>{
        let ylen=self.stride*self.slice;let cs=self.stride.div_ceil(2);let ch=self.slice.div_ceil(2);
        let needed=if self.kind==19{ylen+2*cs*ch}else{ylen+self.stride*ch};
        anyhow::ensure!(b.len()>=needed,"Buffer YUV incompleto");
        let step=if self.h>720{2}else{1};let w=self.w/step;let h=self.h/step;let mut pixels=Vec::with_capacity(w*h);
        for row in 0..h{for col in 0..w{
            let x=col*step;let y=row*step;let yy=(b[y*self.stride+x] as i32-16).max(0);
            let(u,v)=if self.kind==19{let i=(y/2)*cs+x/2;(b[ylen+i],b[ylen+cs*ch+i])}else{let i=ylen+(y/2)*self.stride+(x/2)*2;(b[i],b[i+1])};
            let u=u as i32-128;let v=v as i32-128;
            let c=|n:i32|((n+128)>>8).clamp(0,255) as u8;
            pixels.push(egui::Color32::from_rgb(c(298*yy+459*v),c(298*yy-55*u-136*v),c(298*yy+541*u)));
        }}
        Ok(egui::ColorImage{size:[w,h],source_size:egui::vec2(w as f32,h as f32),pixels})
    }
}
pub(super) fn run(path:&str,status:&AudioStatus,shared:&Shared)->anyhow::Result<()>{
    unsafe{
        let file=std::fs::File::open(path)?;let e=Extract(AMediaExtractor_new());anyhow::ensure!(!e.0.is_null(),"Extractor no disponible");
        ok(AMediaExtractor_setDataSourceFd(e.0,file.as_raw_fd(),0,file.metadata()?.len() as i64))?;
        let mut found=None;
        for i in 0..AMediaExtractor_getTrackCount(e.0){
            let raw=AMediaExtractor_getTrackFormat(e.0,i);if raw.is_null(){continue}let f=Format(raw);let mut mime=ptr::null();
            if AMediaFormat_getString(f.0,c"mime".as_ptr(),&mut mime)&&!mime.is_null()&&CStr::from_ptr(mime).to_bytes()==b"video/avc"{found=Some((i,f));break}
        }
        let(i,f)=found.ok_or_else(||anyhow::anyhow!("No hay pista H264"))?;ok(AMediaExtractor_selectTrack(e.0,i))?;
        let mut c=Codec(AMediaCodec_createDecoderByType(c"video/avc".as_ptr()),false);anyhow::ensure!(!c.0.is_null(),"MediaCodec no disponible");
        AMediaFormat_setInt32(f.0,c"color-format".as_ptr(),19);
        ok(AMediaCodec_configure(c.0,f.0,ptr::null_mut(),ptr::null_mut(),0))?;ok(AMediaCodec_start(c.0))?;c.1=true;
        let mut layout=None;let mut eos=false;let mut last=status.position_smooth().as_secs_f64();let mut seen=std::time::Instant::now();
        ok(AMediaExtractor_seekTo(e.0,(last*1e6) as i64,0))?;
        let mut first=true;
        while !shared.stop.load(Ordering::Relaxed){
            let now=status.position_smooth().as_secs_f64();
            if (now-last).abs()>1.5{
                ok(AMediaCodec_flush(c.0))?;ok(AMediaExtractor_seekTo(e.0,(now*1e6) as i64,0))?;
                shared.frames.lock().unwrap().clear();eos=false;seen=std::time::Instant::now();
            }
            last=now;
            if shared.frames.lock().unwrap().len()>=READY{std::thread::sleep(Duration::from_millis(10));continue}
            if !eos{
                let i=AMediaCodec_dequeueInputBuffer(c.0,2000);
                if i>=0{
                    let mut cap=0;let p=AMediaCodec_getInputBuffer(c.0,i as usize,&mut cap);
                    anyhow::ensure!(!p.is_null()&&cap>0,"Buffer de entrada no disponible");
                    let n=AMediaExtractor_readSampleData(e.0,p,cap);
                    if n<0{ok(AMediaCodec_queueInputBuffer(c.0,i as usize,0,0,0,4))?;eos=true;}
                    else{let pts=AMediaExtractor_getSampleTime(e.0).max(0) as u64;ok(AMediaCodec_queueInputBuffer(c.0,i as usize,0,n as usize,pts,0))?;AMediaExtractor_advance(e.0);}
                }
            }
            let mut info=Info{offset:0,size:0,pts:0,flags:0};
            let i=AMediaCodec_dequeueOutputBuffer(c.0,&mut info,5000);
            if i == -2{let f=Format(AMediaCodec_getOutputFormat(c.0));anyhow::ensure!(!f.0.is_null(),"Sin formato");layout=Some(Layout::read(f.0)?);}
            else if i>=0{
                let result=(||->anyhow::Result<Option<Frame>>{
                    if info.size<=0||info.flags&2!=0{return Ok(None)}
                    let pts=info.pts as f64/1e6;
                    if pts<now-0.08{return Ok(None)}
                    let l=layout.as_ref().ok_or_else(||anyhow::anyhow!("Sin formato de salida"))?;
                    let mut cap=0;let ptr=AMediaCodec_getOutputBuffer(c.0,i as usize,&mut cap);
                    anyhow::ensure!(!ptr.is_null()&&info.offset>=0&&(info.offset as usize).checked_add(info.size as usize).is_some_and(|end|end<=cap),"Buffer de salida inválido");
                    let b=std::slice::from_raw_parts(ptr.add(info.offset as usize),info.size as usize);
                    Ok(Some(Frame{pts,image:l.image(b)?}))
                })();
                ok(AMediaCodec_releaseOutputBuffer(c.0,i as usize,false))?;
                if let Some(frame)=result?{if first{crate::mha_diag::event("video_decoder","MediaCodec NDK");first=false;}shared.frames.lock().unwrap().push_back(frame);seen=std::time::Instant::now();}
                if info.flags&4!=0{while !shared.stop.load(Ordering::Relaxed){if (status.position_smooth().as_secs_f64()-last).abs()>1.5{return Err(anyhow::anyhow!("Reinicio tras fin de video"));}std::thread::sleep(Duration::from_millis(50));}return Ok(())}
            }
            if seen.elapsed()>Duration::from_secs(12){anyhow::bail!("MediaCodec no entregó fotogramas")}
        }
        Ok(())
    }
}
''')
p=root/"src/ui/mha_native.rs";s=p.read_text();s=change(s,'Motor actual: OpenH264 (software). Los archivos existentes conservan su resolución original.','Videos offline: MediaCodec si el dispositivo admite salida compatible; OpenH264 como respaldo. Los archivos existentes conservan su resolución.');p.write_text(s)

# Music Mha 0.5.9: named, portable collection ZIPs, with original audio and sidecars.
p=root/"Cargo.toml";s=p.read_text();s=change(s,'\nversion = "0.5.8"\n','\nversion = "0.5.9"\n');p.write_text(s)
p=root/"src/ui/pages.rs";s=p.read_text()
a=s.index('fn mha_local_collection(');b=s.index('\n#[cfg(target_os="android")]',a)
t=s[a:b]
anchor='    find_field(ui,&mut app.find,&mut app.selection,&app.page,&p.tracks);'
t=change(t,anchor,'''    if ui.add_enabled(n>0,egui::Button::new("Exportar ZIP con letras y portadas")).clicked(){
        if crate::downloads::mha_zip_begin(id.to_owned(),p.title.clone()){
            let _=crate::mha_art::collection_thumbs(id,&p.thumbs,&p.tracks);
            if crate::downloads::all_listed(&p.tracks){
                crate::downloads::mha_zip_resolved(id,p.tracks.clone());
            }else{
                // Wait for the existing download pipeline; the ZIP dialog also offers normal mode.
                crate::downloads::mha_zip_cancel();
                app.actions.push(Action::DownloadMany(Some(Target::Playlist(id.to_owned())),p.title.clone(),Some(p.tracks.clone())));
            }
        }
    }
    if crate::downloads::mha_zip_busy(){ui.label(crate::downloads::mha_zip_status());}
'''+anchor)
s=s[:a]+t+s[b:];p.write_text(s)
p=root/"src/mha_art.rs";s=p.read_text()
s+=r'''
#[cfg(target_os="android")]
pub fn mha_zip_cover(id:&str,tracks:&[Track])->Option<PathBuf>{
    // Prefer a saved original cover, then existing artwork identity and finally a mosaic.
    let downloaded=format!("mha:download:{id}");
    for key in [id,downloaded.as_str()]{
        let p=file(&format!("collection:{key}"));
        if p.is_file(){return Some(p)}
    }
    let _=collection_thumbs(id,&[],tracks);
    let key=collection_key(id);
    let p=file(&key);
    if !p.is_file(){ensure_mosaic(id);}
    if p.is_file(){Some(p)}else{None}
}
'''
p.write_text(s)
p=root/"src/downloads.rs";s=p.read_text()
s+=r'''
#[cfg(target_os="android")]
fn mha_zip_component(name:&str,fallback:&str)->String{
    let mut out=String::new();
    for ch in name.chars(){
        let ch=if ch.is_control()||matches!(ch,'/'|'\\'|':'|'*'|'?'|'"'|'<'|'>'|'|'){'_'}else{ch};
        if out.len()+ch.len_utf8()>110{break}
        out.push(ch);
    }
    let mut out=out.trim().trim_end_matches('.').trim().to_owned();
    if out.is_empty()||out=="."||out==".."{out=fallback.to_owned();}
    let first=out.split('.').next().unwrap_or_default().to_ascii_uppercase();
    if matches!(first.as_str(),"CON"|"PRN"|"AUX"|"NUL"|"COM1"|"COM2"|"COM3"|"COM4"|"COM5"|"COM6"|"COM7"|"COM8"|"COM9"|"LPT1"|"LPT2"|"LPT3"|"LPT4"|"LPT5"|"LPT6"|"LPT7"|"LPT8"|"LPT9"){out.insert(0,'_');}
    out
}
#[cfg(target_os="android")]
fn mha_zip_add(entries:&mut Vec<serde_json::Value>,names:&mut std::collections::HashSet<String>,path:&Path,name:String){
    if path.is_file()&&names.insert(name.to_lowercase()){entries.push(mha_zip_entry(path,name));}
}
#[cfg(target_os="android")]
fn mha_zip_collection(id:&str,title:&str,tracks:&[Track])->anyhow::Result<Vec<serde_json::Value>>{
    use std::collections::{HashMap,HashSet};
    let stage=crate::data_dir().join("mha-zip-staging");
    if stage.exists(){std::fs::remove_dir_all(&stage)?;}
    std::fs::create_dir_all(&stage)?;
    let mut entries=Vec::new();let mut names=HashSet::new();let mut stems=HashSet::new();
    let mut ordered=Vec::new();let mut paths:HashMap<String,String>=HashMap::new();
    let mut index:HashMap<String,Entry>=HashMap::new();
    let mut playlist=String::from("#EXTM3U\n");
    let mut missing_lyrics=0usize;let mut missing_art=0usize;
    for (i,t) in tracks.iter().enumerate(){
        anyhow::ensure!(!crate::data_dir().join("mha-zip-cancel").exists(),"Cancelado");
        if let Some(prior)=paths.get(&t.id){
            playlist.push_str(prior);playlist.push('\n');
            ordered.push(serde_json::json!({"track":t,"audio":prior,"repeated":true}));
            continue
        }
        let audio=file_for(t).filter(|p|p.is_file()).ok_or_else(||anyhow::anyhow!("Audio no disponible: {}",t.title))?;
        let artist=mha_zip_component(&t.artist_line(),"Artista desconocido");
        let album=mha_zip_component(t.album.as_ref().map(|a|a.name.as_str()).unwrap_or(""),"Sin álbum");
        let song=mha_zip_component(&t.title,"Canción sin título");
        let base=format!("{artist}/{album}/{song}");
        let mut stem=base.clone();let mut n=2;
        while !stems.insert(stem.to_lowercase()){stem=format!("{base} ({n})");n+=1;}
        let ext=audio.extension().and_then(|x|x.to_str()).filter(|x|!x.is_empty()&&x.len()<=8&&x.chars().all(|c|c.is_ascii_alphanumeric())).unwrap_or("audio").to_ascii_lowercase();
        let rel=format!("{stem}.{ext}");
        mha_zip_add(&mut entries,&mut names,&audio,rel.clone());
        paths.insert(t.id.clone(),rel.clone());playlist.push_str(&rel);playlist.push('\n');
        // Keep the current audio format and a relative native library index for future scans.
        let mut entry=STATE.read().unwrap().index.get(&t.id).cloned().unwrap_or_else(||Entry{path:audio.clone(),duration_ms:t.duration.map(|n|n as u64*1000).unwrap_or(0),loudness_db:None,stands_for:None,videos:Vec::new(),song:None,track:Some(t.clone()),list:None});
        entry.path=std::path::PathBuf::from(&rel);entry.track=Some(t.clone());
        index.insert(t.id.clone(),entry);
        let lyrics=mha_lan_lyrics(&t.id).filter(|p|p.is_file());
        let lyric_rel=lyrics.as_ref().map(|p|{
            let name=format!("{stem}.letra.json");
            mha_zip_add(&mut entries,&mut names,p,name.clone());
            if let Some(f)=p.file_name(){mha_zip_add(&mut entries,&mut names,p,format!(".music-mha/lyrics/{}",f.to_string_lossy()));}
            // The native JSON preserves timestamps and all available lyric sources.
            name
        });
        if lyric_rel.is_none(){missing_lyrics+=1;}
        let art=crate::mha_art::track_file(&t.id);
        if !art.is_file(){if let Some(raw)=cover(&t.id){crate::mha_art::save(&t.id,&t.thumbs,&raw);}}
        let art=crate::mha_art::track_file(&t.id);
        let art_rel=if art.is_file(){
            let name=format!("{stem}.portada.png");
            mha_zip_add(&mut entries,&mut names,&art,name.clone());
            if let Some(f)=art.file_name(){mha_zip_add(&mut entries,&mut names,&art,format!(".music-mha/covers/{}",f.to_string_lossy()));}
            Some(name)
        }else{missing_art+=1;None};
        let video=crate::video::mha_lan_video(t).filter(|(_,p,_)|p.is_file()).map(|(v,p,m)|{
            let name=format!("{stem}.video.mp4");
            mha_zip_add(&mut entries,&mut names,&p,name.clone());
            serde_json::json!({"path":name,"track":v,"metadata":m,"note":"Video original guardado; el audio se exporta por separado."})
        });
        let item=serde_json::json!({"track":t,"audio":rel,"lyrics":lyric_rel,"cover":art_rel,"video":video});
        let meta=stage.join(format!("track-{i}.json"));
        std::fs::write(&meta,serde_json::to_vec_pretty(&item)?)?;
        mha_zip_add(&mut entries,&mut names,&meta,format!("{stem}.info.json"));
        ordered.push(item);
        if i%20==0{mha_zip_write_status(&format!("ZIP: preparando datos {}/{}",i+1,tracks.len()));}
    }
    let cover=crate::mha_art::mha_zip_cover(id,tracks);
    if let Some(ref art)=cover{
        mha_zip_add(&mut entries,&mut names,art,"portada.png".to_owned());
        if let Some(f)=art.file_name(){mha_zip_add(&mut entries,&mut names,art,format!(".music-mha/covers/{}",f.to_string_lossy()));}
    }
    let kind=if id.starts_with("mha:artist:"){"artista"}else if id.starts_with("mha:album:"){"album"}else{"coleccion"};
    let manifest=serde_json::json!({"schema":1,"application":"Music Mha","collection":{"id":id,"title":title,"type":kind,"cover":cover.as_ref().map(|_|"portada.png")},"tracks":ordered,"missing_lyrics":missing_lyrics,"missing_track_art":missing_art});
    let manifest_file=stage.join("collection.json");std::fs::write(&manifest_file,serde_json::to_vec_pretty(&manifest)?)?;
    mha_zip_add(&mut entries,&mut names,&manifest_file,"coleccion.json".to_owned());
    let playlist_file=stage.join("playlist.m3u8");std::fs::write(&playlist_file,playlist)?;
    mha_zip_add(&mut entries,&mut names,&playlist_file,"lista.m3u8".to_owned());
    // A scoped native index, not the user's entire library, history or unrelated favorites.
    let mut library=crate::mha_library::Library::default();
    if kind=="coleccion"{
        let saved=crate::mha_library::list_by_id(id).or_else(||crate::mha_library::list_by_id(&format!("mha:download:{id}")));
        let p=saved.unwrap_or_else(||crate::mha_library::Playlist{id:format!("mha:export:{:x}",<sha2::Sha256 as sha2::Digest>::digest(id.as_bytes())),title:title.to_owned(),tracks:tracks.to_vec(),thumbs:Vec::new(),source:None});
        library.lists.push(p);
    }
    let backup=stage.join("native-library.json");
    std::fs::write(&backup,serde_json::to_vec(&serde_json::json!({"schema":1,"index":index,"library":library,"history":[],"listening":null}))?)?;
    mha_zip_add(&mut entries,&mut names,&backup,".music-mha-library.json".to_owned());
    let summary=stage.join("README.txt");
    std::fs::write(&summary,format!("Music Mha\nColección: {title}\nCanciones: {}\nSin letra disponible: {missing_lyrics}\nSin portada individual disponible: {missing_art}\nLos archivos de audio conservan su formato. lista.m3u8 conserva el orden. Las letras JSON conservan las fuentes y tiempos originales. Los videos guardados se incluyen por separado cuando existen.\n",tracks.len()))?;
    mha_zip_add(&mut entries,&mut names,&summary,"LEEME.txt".to_owned());
    Ok(entries)
}
'''
p.write_text(s)

# Music Mha 0.5.10: durable local playback checkpoint for dashboard resume.
p=root/"Cargo.toml";s=p.read_text();s=change(s,'\nversion = "0.5.9"\n','\nversion = "0.5.10"\n');p.write_text(s)
p=root/"src/ui/mod.rs";s=p.read_text()
s=change(s,'''        if let Some(s) = get(SESSION_KEY).filter(|_| std::env::var_os("YTM_SMOKE").is_none()) {
            app.restore_session(&s);
        }''','''        let saved_session = get(SESSION_KEY);
        #[cfg(target_os="android")]
        let saved_session = std::fs::read_to_string(crate::data_dir().join("mha-playback-checkpoint.json"))
            .ok().filter(|s|serde_json::from_str::<Session>(s).is_ok()).or(saved_session);
        if let Some(s) = saved_session.filter(|_| std::env::var_os("YTM_SMOKE").is_none()) {
            app.restore_session(&s);
        }''')
p.write_text(s)
p=root/"src/ui/mha_native.rs";s=p.read_text()
s=change(s,'pub(super) fn tick(app:&mut App,ctx:&egui::Context){','''pub(super) fn tick(app:&mut App,ctx:&egui::Context){
    // Store the existing upstream session format, not a second playback queue.
    // Checkpoint on the next tick after a state/track change, otherwise every 5 s.
    let cp_id=egui::Id::new("mha-playback-checkpoint");
    let cp_now=Instant::now();
    let cp_state=(app.generation,app.playing(),app.buffering,app.ended);
    let cp_prev=ctx.data(|d|d.get_temp::<(Instant,(u64,bool,bool,bool))>(cp_id));
    if cp_prev.is_none_or(|(at,state)|state!=cp_state||cp_now.duration_since(at)>=Duration::from_secs(5)){
        ctx.data_mut(|d|d.insert_temp(cp_id,(cp_now,cp_state)));
        let base=crate::data_dir();
        if let Some(session)=app.session_json(){
            let tmp=base.join("mha-playback-checkpoint.tmp");
            if std::fs::write(&tmp,session).is_ok(){let _=std::fs::rename(tmp,base.join("mha-playback-checkpoint.json"));}
        }else{
            let _=std::fs::remove_file(base.join("mha-playback-checkpoint.json"));
        }
    }''')
p.write_text(s)
# A paired, identically signed launcher may browse the platform media service.
# Notification access remains the compatible path for independently signed APKs.
p=root/"mha-native"/"MhaMediaService.java"
if not p.is_file():
    candidates=list((root/"mha-native").rglob("MhaMediaService.java"))
    if len(candidates)!=1: raise RuntimeError("Media service source not found")
    p=candidates[0]
s=p.read_text()
s=change(s,'        if(uid==android.os.Process.myUid()||uid==1000)return true;','''        if(uid==android.os.Process.myUid()||uid==1000)return true;
        if(pkg.equals("com.hacktex.mhacar")||pkg.equals("com.hacktex.mhacar.debug"))
            return getPackageManager().checkSignatures(uid,android.os.Process.myUid())==android.content.pm.PackageManager.SIGNATURE_MATCH;''')
p.write_text(s)

# Music Mha 0.5.11: paired dashboard startup using the existing playback checkpoint.
# A cold NativeActivity must initialize the Rust engine before its existing media
# foreground service can take over. Return the task to the home launcher after
# fresh state is available; never loop or resume an unrelated session.
p=root/"Cargo.toml";s=p.read_text();s=change(s,'\nversion = "0.5.10"\n','\nversion = "0.5.11"\n');p.write_text(s)
p=root/"mha-native/MhaActivity.java";s=p.read_text()
s=change(s,'    private void handleLaunch(Intent i){','''    private boolean mhaCarResumePending=false,mhaCarPlaySent=false;
    private long mhaCarDeadline=0,mhaCarRequested=0;
    private boolean mhaCarHome(){
        try{
            Intent home=new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME);
            android.content.pm.ResolveInfo info=getPackageManager().resolveActivity(home,android.content.pm.PackageManager.MATCH_DEFAULT_ONLY);
            String pkg=info==null||info.activityInfo==null?"":info.activityInfo.packageName;
            return "com.hacktex.mhacar".equals(pkg)||"com.hacktex.mhacar.debug".equals(pkg);
        }catch(Exception e){return false;}
    }
    private void mhaCarTick(){
        if(!mhaCarResumePending||!visible)return;
        long now=System.currentTimeMillis();
        try{
            JSONObject state=MhaMediaService.read(file("mha-media.json"));
            boolean fresh=state!=null&&state.optLong("updated")>=mhaCarRequested-1000&&now-state.optLong("updated")<4000;
            if(fresh&&state.optBoolean("active")&&!state.optString("id").isEmpty()){
                ensureService();
                if(!state.optBoolean("playing")&&!state.optBoolean("buffering")&&!mhaCarPlaySent){
                    MhaMediaService.sendCommand(this,"play");mhaCarPlaySent=true;
                }
                if(state.optBoolean("playing")&&MhaMediaService.foreground){
                    mhaCarResumePending=false;moveTaskToBack(true);return;
                }
            }
        }catch(Exception ignored){}
        if(now>=mhaCarDeadline){mhaCarResumePending=false;moveTaskToBack(true);}
    }
    private void handleLaunch(Intent i){
        if(i!=null&&"com.hacktex.ytmrs.port.CAR_RESUME".equals(i.getAction())){
            i.setAction(Intent.ACTION_MAIN);
            if(mhaCarHome()){
                mhaCarResumePending=true;mhaCarPlaySent=false;
                mhaCarRequested=System.currentTimeMillis();mhaCarDeadline=mhaCarRequested+15000;
            }
        }''')
s=change(s,'        mhaZipPoll();','        mhaCarTick();\n        if(!visible)return;\n        mhaZipPoll();')
p.write_text(s)
# Declare visibility for the paired home launcher in the generated manifest.
p=root/"mha-native/repackage.py";s=p.read_text()
s=change(s,'tree.write(work/"AndroidManifest.xml",encoding="utf-8",xml_declaration=True)','''queries=m.find("queries")
if queries is None:
    queries=ET.Element("queries");m.insert(list(m).index(app),queries)
for pkg in ("com.hacktex.mhacar","com.hacktex.mhacar.debug"):
    ET.SubElement(queries,"package",{a("name"):pkg})
tree.write(work/"AndroidManifest.xml",encoding="utf-8",xml_declaration=True)''')
p.write_text(s)

# Music Mha 0.5.12: Android-specific backport candidate.
_mha_cargo = root / "Cargo.toml"
_mha_cargo.write_text(change(_mha_cargo.read_text(), '\nversion = "0.5.11"\n', '\nversion = "0.5.12"\n'))

# 0.5.12 compile fix: Music Mha uses its own bounded bytes://mha- artwork
# store, not upstream's song-cover:// URI. Preserve the source bytes while
# Mha's LRU owns them, so an evicted texture can be recreated at another size.
p=root/"src/images.rs";s=p.read_text()
s=change(s,"#[derive(Clone, Debug, Eq, Hash, Ord, PartialEq, PartialOrd)]\nstruct TextureKey {","const FILE_COVER: &str = \"bytes://mha-\";\n\n#[derive(Clone, Debug, Eq, Hash, Ord, PartialEq, PartialOrd)]\nstruct TextureKey {")
s=change(s,'if !is_http(uri) && !uri.starts_with("bytes://theme-cover/") && !uri.starts_with("bytes://app-icon/") {','if !is_http(uri) && !uri.starts_with(FILE_COVER) && !uri.starts_with("bytes://theme-cover/") && !uri.starts_with("bytes://app-icon/") {')
s=change(s,"                for l in loaders.bytes.lock().iter() {\n                    l.forget(uri);\n                }","                if !uri.starts_with(FILE_COVER) {\n                    for l in loaders.bytes.lock().iter() {\n                        l.forget(uri);\n                    }\n                }")
s=s.replace("song-cover://one","bytes://mha-one").replace("song-cover://two","bytes://mha-two")
p.write_text(s)

# Music Mha 0.5.13
def edit13(path,fn):
    p=root/path
    p.write_text(fn(p.read_text()))
edit13("Cargo.toml",lambda s:change(s,'\nversion = "0.5.12"\n','\nversion = "0.5.13"\n'))
def pages13(s):
    s=change(s,'    if ui.button("Nueva lista").clicked(){app.actions.push(Action::NewPlaylist(Vec::new()));}', '    if super::mha_native::mha_car()&&ui.button("Nueva lista").clicked(){app.actions.push(Action::NewPlaylist(Vec::new()));}')
    s=change(s,'    mha_tiles(ui,4,cards.len(),|ui,i,r|{','''    if !batch_header(ui,cards.iter().map(|x|x.0.as_str()))&&ui.button("Nueva lista").clicked(){app.actions.push(Action::NewPlaylist(Vec::new()));}
    mha_tiles(ui,4,cards.len(),|ui,i,r|{''')
    s=change(s,'    mha_tiles(ui,if artists{5}else{4},visible.len(),|ui,i,r|{','''    if !artists{batch_header(ui,visible.iter().map(|p|p.id.as_str()));}
    mha_tiles(ui,if artists{5}else{4},visible.len(),|ui,i,r|{''')
    a=s.index('fn mha_tile(');b=s.index('    if response.clicked()',a)
    s=s[:b]+'''    if !round && ui.ctx().data(|d|d.get_temp::<bool>(egui::Id::new("batch-enabled"))).unwrap_or(false){
        let key=egui::Id::new("batch-ids");
        let now=ui.input(|i|i.time);
        let timer=response.id.with("timer");
        let held=if response.is_pointer_button_down_on()&&!ui.input(|i|i.pointer.is_decidedly_dragging()){
            ui.ctx().data_mut(|d|{let at=d.get_temp::<f64>(timer).unwrap_or(now);d.insert_temp(timer,at);now-at>=0.5})
        }else{ui.ctx().data_mut(|d|d.remove::<f64>(timer));false};
        if response.is_pointer_button_down_on(){ui.ctx().request_repaint_after(std::time::Duration::from_millis(45));}
        let latch=response.id.with("held");
        let fired=ui.ctx().data(|d|d.get_temp::<bool>(latch)).unwrap_or(false);
        if held&&!fired{ui.ctx().data_mut(|d|d.insert_temp(latch,true));}
        if !response.is_pointer_button_down_on(){ui.ctx().data_mut(|d|d.remove::<bool>(latch));}
        let tapped=response.clicked();
        let (active,on)=ui.ctx().data_mut(|d|{
            let ids=d.get_temp_mut_or_default::<Vec<String>>(key);
            if (held&&!fired)||(tapped&&!fired&&!ids.is_empty()){
                if let Some(n)=ids.iter().position(|v|v==id){ids.remove(n);}else{ids.push(id.to_owned());}
            }
            (!ids.is_empty(),ids.iter().any(|x|x==id))
        });
        if active{
            let red=Color32::from_rgb(239,45,73);
            let p=ui.painter();let c=pos2(art.right()-10.,art.top()+10.);
            if on{p.rect_stroke(art,7.0,egui::Stroke::new(2.,red),egui::StrokeKind::Inside);}
            p.circle_filled(c,9.,if on{red}else{Color32::from_black_alpha(155)});
            p.circle_stroke(c,8.7,egui::Stroke::new(1.3,Color32::WHITE));
            if on{let w=egui::Stroke::new(1.7,Color32::WHITE);p.line_segment([c+vec2(-4.,0.),c+vec2(-1.,3.)],w);p.line_segment([c+vec2(-1.,3.),c+vec2(5.,-3.)],w);}
        }else if response.clicked()&&!fired&&!ui.ctx().data(|d|d.get_temp::<bool>(egui::Id::new("batch-was-active"))).unwrap_or(false){acts.push(Action::Open(Target::Playlist(id.to_owned())));}
        return
    }
'''+s[b:]
    return s+'''
#[cfg(target_os="android")]
fn batch_header<'a>(ui:&mut Ui,all:impl Iterator<Item=&'a str>)->bool{
    let key=egui::Id::new("batch-ids");
    let n=ui.ctx().data_mut(|d|d.get_temp_mut_or_default::<Vec<String>>(key).len());
    if n==0{return false}
    ui.horizontal(|ui|{
        if ui.button("✕").clicked(){ui.ctx().data_mut(|d|d.remove::<Vec<String>>(key));}
        ui.strong(format!("{n} seleccionados"));
        ui.with_layout(egui::Layout::right_to_left(egui::Align::Center),|ui|{
            if ui.button(RichText::new("Seleccionar todo").color(Color32::from_rgb(255,80,103))).clicked(){
                ui.ctx().data_mut(|d|d.insert_temp(key,all.map(str::to_owned).collect::<Vec<_>>()));
            }
        });
    });
    true
}
#[cfg(target_os="android")]
pub(super) fn batch_panel(app:&mut App,ui:&mut Ui){
    let tab=match &app.page{Page::Library(LibTab::Albums)=>1u8,Page::Library(LibTab::Playlists)=>2u8,_=>0};
    let tab=if app.np_open||super::mha_native::mha_car(){0}else{tab};
    let key=egui::Id::new("batch-ids");
    let active=ui.ctx().data_mut(|d|{
        let k=key.with("tab");if d.get_temp::<u8>(k)!=Some(tab){d.remove::<Vec<String>>(key);d.insert_temp(k,tab);}
        d.insert_temp(egui::Id::new("batch-enabled"),tab!=0);
        let yes=!d.get_temp_mut_or_default::<Vec<String>>(key).is_empty();
        d.insert_temp(egui::Id::new("batch-was-active"),yes);yes
    });
    if !active{return}
    egui::Panel::bottom("batch-actions").exact_size(54.).show(ui,|ui|{
        ui.horizontal(|ui|{
            let w=(ui.available_width()-ui.spacing().item_spacing.x)/2.;
            let zip=ui.add_sized([w,42.],egui::Button::new("↓  Guardar ZIP")).clicked();
            let lan=ui.add_sized([w,42.],egui::Button::new("Compartir por WiFi")).clicked();
            if zip||lan{
                let ids=ui.ctx().data(|d|d.get_temp::<Vec<String>>(key)).unwrap_or_default();
                let mut groups=Vec::new();let mut missing=0;
                for id in &ids{if let Some(mut p)=super::mha_local::playlist(app,id){
                    let n=p.tracks.len();p.tracks.retain(|t|crate::downloads::mha_index_has(&t.id));missing+=n-p.tracks.len();
                    if !p.tracks.is_empty(){groups.push(p);}
                }}
                if groups.is_empty(){app.toast("No hay canciones descargadas en la selección");return}
                if zip{if !crate::downloads::batch_zip(groups){app.toast("Hay otro ZIP en curso");return}}
                else{super::mha_lan::batch_send(groups);}
                if missing>0{app.toast(format!("{missing} pistas sin descargar se omitieron"));}
                ui.ctx().data_mut(|d|d.remove::<Vec<String>>(key));
            }
        });
    });
}
'''
edit13('src/ui/pages.rs',pages13)
edit13('src/ui/mod.rs',lambda s:change(s,'            egui::CentralPanel::default()', '''            #[cfg(target_os="android")]
            pages::batch_panel(self,ui);
            egui::CentralPanel::default()'''))

def zip13(s):
    s=change(s,'fn mha_zip_collection(id:&str,title:&str,tracks:&[Track])->anyhow::Result<Vec<serde_json::Value>>{','''fn mha_zip_collection(id:&str,title:&str,tracks:&[Track])->anyhow::Result<Vec<serde_json::Value>>{
    zip_at(id,title,tracks,crate::data_dir().join("mha-zip-staging"))
}
#[cfg(target_os="android")]
fn zip_at(id:&str,title:&str,tracks:&[Track],stage:PathBuf)->anyhow::Result<Vec<serde_json::Value>>{''')
    s=change(s,'    let stage=crate::data_dir().join("mha-zip-staging");','')
    return s+'''
#[cfg(target_os="android")]
pub fn batch_zip(groups:Vec<crate::mha_library::Playlist>)->bool{
    if !mha_zip_acquire(){return false}
    mha_zip_write_status("Preparando colecciones…");
    std::thread::spawn(move||{
        let result=(||->anyhow::Result<()>{
            let stage=crate::data_dir().join("mha-zip-staging");
            if stage.exists(){std::fs::remove_dir_all(&stage)?;}
            let mut output=Vec::new();
            for (i,p) in groups.iter().enumerate(){
                let prefix=format!("{:02} - {}",i+1,mha_zip_component(&p.title,"Colección"));
                for mut entry in zip_at(&p.id,&p.title,&p.tracks,stage.join(i.to_string()))?{
                    let name=format!("{prefix}/{}",entry["name"].as_str().unwrap_or_default());
                    entry["name"]=serde_json::Value::String(name);output.push(entry);
                }
            }
            mha_zip_manifest(format!("Music Mha - {} colecciones",groups.len()),output,None);Ok(())
        })();
        if let Err(e)=result{mha_zip_finish_error(&format!("ZIP: {e}"));}
    });true
}
'''
edit13('src/downloads.rs',zip13)
def lan13(s):
    s=change(s,'    *PLAN.lock().unwrap()=Some((title,tracks,list));','''    BATCH.lock().unwrap().clear();
    *PLAN.lock().unwrap()=Some((title,tracks,list));''')
    s=change(s,'    let (audio,videos,lyrics)=*OPTIONS.lock().unwrap();','''    let groups=BATCH.lock().unwrap().clone();
    let (mut audio,videos,lyrics)=*OPTIONS.lock().unwrap();
    if !groups.is_empty(){audio=true;}''')
    s=change(s,'if hello["protocol"]!="MHA2"', 'if hello["protocol"]!="MHA2"&&hello["protocol"]!="MHA3"')
    s=change(s,'return receive_files(&mut s,count,&title,hello["playlist"].as_bool().unwrap_or(false))','''let groups:Vec<(String,Vec<String>)>=if hello["protocol"]=="MHA3"{serde_json::from_value(hello["groups"].clone())?}else{Vec::new()};
                        anyhow::ensure!(groups.len()<=5000&&groups.iter().all(|(n,_)|n.len()<=1024),"Selección inválida");
                        return receive_files(&mut s,count,&title,hello["playlist"].as_bool().unwrap_or(false),groups)''')
    s=change(s,'count:u64,title:&str,list:bool)', 'count:u64,title:&str,list:bool,groups:Vec<(String,Vec<String>)>)')
    s=change(s,'    if list&&!tracks.is_empty(){crate::mha_library::create(title,tracks)?;}','''    if !groups.is_empty(){
        let map=tracks.into_iter().map(|t|(t.id.clone(),t)).collect::<std::collections::HashMap<_,_>>();
        let mut total=0usize;
        for (name,ids) in groups{
            total+=ids.len();anyhow::ensure!(total<=250000,"Demasiadas pistas");
            let ordered=ids.iter().filter_map(|id|map.get(id).cloned()).collect::<Vec<_>>();
            if !ordered.is_empty(){crate::mha_library::create(&name,ordered)?;}
        }
    }else if list&&!tracks.is_empty(){crate::mha_library::create(title,tracks)?;}''')
    s=change(s,'{"protocol":"MHA2","count":items.len(),"title":title,"playlist":list}', '{"protocol":if groups.is_empty(){"MHA2"}else{"MHA3"},"groups":groups,"count":items.len(),"title":title,"playlist":list}')
    s=change(s,'ui.checkbox(&mut o.0,"Música");','if BATCH.lock().unwrap().is_empty(){ui.checkbox(&mut o.0,"Música");}else{ui.label("Música incluida");}')
    return s+'''
static BATCH:Mutex<Vec<(String,Vec<String>)>>=Mutex::new(Vec::new());
pub(super) fn batch_send(groups:Vec<crate::mha_library::Playlist>){
    if BUSY.load(Ordering::Acquire){status("Transferencia ocupada");return}
    let meta=groups.iter().map(|p|(p.title.clone(),p.tracks.iter().map(|t|t.id.clone()).collect())).collect::<Vec<_>>();
    let title=format!("{} colecciones · Music Mha 0.5.13+",groups.len());
    LINK.lock().unwrap().take();
    send(title,groups.into_iter().flat_map(|p|p.tracks).collect(),false);
    *BATCH.lock().unwrap()=meta;
}
'''
edit13('src/ui/mha_lan.rs',lan13)

def native13(s):
    s=change(s,'cp_now.duration_since(at)>=Duration::from_secs(5)','cp_now.duration_since(at)>=Duration::from_secs(3)')
    s=change(s,'    mha_update_layout(ctx);','''    mha_update_layout(ctx);
    let boot=egui::Id::new("mha-auto-boot13");
    if ctx.content_rect().width()>80. && !ctx.data(|d|d.get_temp::<bool>(boot)).unwrap_or(false){
        ctx.data_mut(|d|d.insert_temp(boot,true));
        if mha_car()&&app.current().is_some(){
            if crate::downloads::opt13("player"){app.np_open=true;app.np_tab=NpTab::Art;}
            if !crate::downloads::opt13("position"){app.resume_at=Some(Duration::ZERO);}
            if crate::downloads::opt13("play")&&!app.playing()&&!app.buffering{app.toggle();}
        }
    }
    if crate::data_dir().join("mha-recheck-index").is_file()&&std::fs::remove_file(crate::data_dir().join("mha-recheck-index")).is_ok(){crate::downloads::recover13();}
''')
    s=change(s,'    ui.horizontal_wrapped(|ui|{ui.label("Interfaz");','''    for (key,label) in [("player","Auto · Abrir el reproductor"),("play","Auto · Reproducir al iniciar"),("position","Auto · Continuar desde la última posición")]{
        option13(ui,key,label);
    }
    ui.horizontal_wrapped(|ui|{ui.label("Interfaz");''')
    return s+'''
pub(super) fn option13(ui:&mut egui::Ui,key:&str,label:&str){
    let mut value=crate::downloads::opt13(key);
    if ui.checkbox(&mut value,label).changed(){
        let _=std::fs::write(crate::data_dir().join(format!("mha-opt-{key}")),if value{"1"}else{"0"});
    }
}
'''
edit13("src/ui/mha_native.rs",native13)
def storage13(s):
    s=change(s,'    (text.starts_with("/storage/")||text.starts_with("/mnt/media_rw/"))','''    if own13(&p){return p.is_dir()}
    (text.starts_with("/storage/")||text.starts_with("/mnt/media_rw/"))''')
    s=change(s,'    let name=p.to_string_lossy();\n    ((name.starts_with','''    if own13(&p){return Some(p)}
    let name=p.to_string_lossy();
    ((name.starts_with''')
    return s+'''
pub fn opt13(key:&str)->bool{
    std::fs::read_to_string(crate::data_dir().join(format!("mha-opt-{key}"))).as_deref().ok()!=Some("0")
}
fn own13(p:&Path)->bool{
    p.starts_with("/storage")&&(p.ends_with("Android/data/com.hacktex.ytmrs.port/files/Music Mha")||p.ends_with("Android/data/com.hacktex.ytmrs.port.preview13/files/Music Mha"))&&!p.components().any(|c|matches!(c,std::path::Component::ParentDir))
}
pub fn recover13(){
    std::thread::spawn(||{
        let check={let st=STATE.read().unwrap();st.index.iter().filter(|(id,_)|st.gone.contains(*id)).map(|(id,e)|(id.clone(),e.path.clone())).collect::<Vec<_>>()};
        let back=check.into_iter().filter(|(_,p)|p.is_file()).collect::<Vec<_>>();
        if !back.is_empty(){let mut st=STATE.write().unwrap();for (id,_) in back{st.gone.remove(&id);}st.relink();LOOKS.fetch_add(1,std::sync::atomic::Ordering::Relaxed);}
    });
}
'''
edit13('src/downloads.rs',storage13)
def act13(s):
    s=change(s,'        super.onCreate(state);','''        file("mha-storage-report").delete();
        super.onCreate(state);''')
    s=change(s,'        publishNetwork();','''        publishNetwork();
        storage13();''')
    s=change(s,'    private String lastNetwork="";','''    private long nextStorage=0;
    private volatile boolean probing=false;
    private volatile String verified="";
    private void storage13(){
        if(file("mha-manage13").delete()&&Build.VERSION.SDK_INT>=30){
            try{startActivity(new Intent(Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION,Uri.parse("package:"+getPackageName())));}
            catch(Exception e){try{startActivity(new Intent(Settings.ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION));}catch(Exception ignored){pick();}}
        }
        if(file("mha-probe13").delete()){verified="";nextStorage=0;}
        if(probing||SystemClock.elapsedRealtime()<nextStorage)return;
        probing=true;nextStorage=SystemClock.elapsedRealtime()+5000;
        new Thread(()->{
            try{
                org.json.JSONArray drives=new org.json.JSONArray();
                StorageManager sm=getSystemService(StorageManager.class);
                for(File f:getExternalFilesDirs(null)){
                    if(f==null||!Environment.MEDIA_MOUNTED.equals(Environment.getExternalStorageState(f)))continue;
                    StorageVolume volume=sm.getStorageVolume(f);
                    String label=volume==null?f.toString():volume.getDescription(this);
                    File music=new File(f,"Music Mha");
                    drives.put(new JSONObject().put("name",label).put("path",music.getAbsolutePath()));
                }
                MhaMediaService.atomic(file("mha-drives13"),drives.toString());
                File marker=file("mha-shared-folder.txt");
                File dir=marker.isFile()?new File(new String(Files.readAllBytes(marker.toPath()),java.nio.charset.StandardCharsets.UTF_8)):file("music");
                if(!marker.isFile())dir.mkdirs();
                boolean ok=dir.getPath().equals(verified)&&dir.canWrite()&&dir.isDirectory();
                if(!ok){
                    ok=writable(dir);
                    if(ok){verified=dir.getPath();file("mha-recheck-index").createNewFile();}
                    else verified="";
                    MhaMediaService.diag(this,"storage_probe writable="+ok+" readable="+dir.canRead()+" persisted="+getContentResolver().getPersistedUriPermissions().size());
                }
                String report=(ok?"Escritura disponible":"Sin escritura · revisa la unidad o el permiso")+(dir.canRead()?" · Lectura disponible":" · Sin lectura");
                MhaMediaService.atomic(file("mha-storage-report"),report);
            }catch(Exception e){MhaMediaService.diag(this,"storage_error "+e.getClass().getSimpleName());}
            finally{probing=false;}
        },"mha-volume-check").start();
    }
    private String lastNetwork="";''')
    s=change(s,'handler.removeCallbacks(poll);handler.post(poll);','nextStorage=0;verified="";handler.removeCallbacks(poll);handler.post(poll);')
    s=change(s,'            case android.view.KeyEvent.KEYCODE_MEDIA_NEXT:', '''            case android.view.KeyEvent.KEYCODE_HEADSETHOOK:cmd="toggle";break;
            case android.view.KeyEvent.KEYCODE_MEDIA_FAST_FORWARD:cmd="next";break;
            case android.view.KeyEvent.KEYCODE_MEDIA_REWIND:cmd="prev";break;
            case android.view.KeyEvent.KEYCODE_MEDIA_NEXT:''')
    return change(s,'    @Override public boolean dispatchKeyEvent(android.view.KeyEvent e){','''    @Override public boolean dispatchKeyEvent(android.view.KeyEvent e){
        if(MhaMediaService.routeKey(this,e))return true;''')
edit13("mha-native/MhaActivity.java",act13)
def service13(s):
    s=change(s,'    static void sendCommand(Context context,String c){','''    private static long lastAt;
    private static String lastCmd="";
    static boolean routeKey(Context c,android.view.KeyEvent e){
        if(e==null)return false;
        String cmd;
        switch(e.getKeyCode()){
            case 85:case 79:cmd="toggle";break;
            case 126:cmd="play";break;
            case 86:case 127:cmd="pause";break;
            case 87:case 90:cmd="next";break;
            case 88:case 89:cmd="prev";break;
            default:return false;
        }
        if(e.getAction()==0&&e.getRepeatCount()==0)sendCommand(c,cmd);
        return true;
    }
    static synchronized void sendCommand(Context context,String c){
        long now=android.os.SystemClock.elapsedRealtime();
        if(c.matches("play|pause|toggle|next|prev")){
            if(now-lastAt<180&&(lastCmd.equals(c)||(lastCmd.matches("play|pause|toggle")&&c.matches("play|pause|toggle")&&(lastCmd.equals("toggle")||c.equals("toggle")))))return;
            lastCmd=c;lastAt=now;diag(context,"media_key "+c);
        }''')
    s=change(s,'            @Override public void onPlay(){','''            @Override public boolean onMediaButtonEvent(Intent intent){
                android.view.KeyEvent e=intent.getParcelableExtra(Intent.EXTRA_KEY_EVENT);
                return routeKey(MhaMediaService.this,e)||super.onMediaButtonEvent(intent);
            }
            @Override public void onFastForward(){command("next");}
            @Override public void onRewind(){command("prev");}
            @Override public void onPlay(){''')
    return s.replace('PlaybackState.ACTION_PLAY_PAUSE|','PlaybackState.ACTION_PLAY_PAUSE|PlaybackState.ACTION_FAST_FORWARD|PlaybackState.ACTION_REWIND|')
edit13("mha-native/MhaMediaService.java",service13)

def prefs13(s):
    return change(s,'    ui.label("Carpeta de descargas");','''    let base=crate::data_dir();
    ui.label("Carpeta de descargas");
    ui.label(std::fs::read_to_string(base.join("mha-storage-report")).unwrap_or_else(|_|"Comprobando almacenamiento…".to_owned()));
    if ui.button("Verificar lectura y escritura").clicked(){let _=std::fs::write(base.join("mha-probe13"),b"1");}
    if ui.button("Gestionar permisos").clicked(){let _=std::fs::write(base.join("mha-manage13"),b"1");}
    if let Ok(bytes)=std::fs::read(base.join("mha-drives13")){
        if let Ok(drives)=serde_json::from_slice::<Vec<serde_json::Value>>(&bytes){
            for drive in drives{
                let Some(path)=drive["path"].as_str()else{continue};
                let name=drive["name"].as_str().unwrap_or("Unidad");
                if ui.button(format!("Usar carpeta propia · {name}")).clicked(){
                    let p=std::path::PathBuf::from(path);
                    match std::fs::create_dir_all(&p).map_err(anyhow::Error::from).and_then(|_|crate::downloads::select_shared_folder(p)){
                        Ok(())=>{let _=std::fs::write(base.join("mha-probe13"),b"1");app.toast("Unidad actualizada para nuevas descargas");}
                        Err(e)=>app.toast(format!("Unidad inaccesible: {e}"))
                    }
                }
            }
            ui.label("Android elimina las carpetas propias al desinstalar. Respalda tu música antes.");
        }
    }
    for (k,title) in [("cellular","Descargar audio con datos móviles"),("wifi","Descargar audio por Wi-Fi"),("recover","Reanudar descargas de audio al iniciar")]{
        super::mha_native::option13(ui,k,title);
    }
    if let Ok(net)=std::fs::read_to_string(base.join("mha-network-state.txt")){
        ui.label(format!("Red activa: {}",net.split('|').nth(1).unwrap_or("—")));
    }
    if let Ok(msg)=std::fs::read_to_string(base.join("mha-last13")){ui.label(msg);}
    ui.label("Destino actual");''')
edit13("src/ui/pages.rs",prefs13)
def net13(s):
    sig='    async fn download(&self, t: &Track, for_video: Option<String>, behind_player: bool, folder: Option<crate::downloads::ListFolder>) -> anyhow::Result<(PathBuf, bool)> {'
    s=change(s,sig,sig+'''
        for attempt in 0..3{
            let net=net13();
            anyhow::ensure!(allowed13(&net),"Red desactivada para descargas");
            let before=crate::proxy::mha_route_generation();
            let r=self.download_once13(t,for_video.clone(),behind_player,folder.clone()).await;
            let Err(ref e)=r else{let _=std::fs::remove_file(crate::data_dir().join("mha-last13"));return r};
            let kind=mha_failure(e);
            let changed=before!=crate::proxy::mha_route_generation();
            let msg=format!("Descarga · {net} · {kind} · intento {}",attempt+1);
            crate::mha_diag::event("download_attempt",&msg);
            let _=std::fs::write(crate::data_dir().join("mha-last13"),&msg);
            if attempt==2||(!changed&&!matches!(kind,"network"|"timeout"|"incomplete_audio")){return r}
            tokio::time::sleep(std::time::Duration::from_secs(2+attempt*3)).await;
        }
        unreachable!()
    }
'''+sig.replace('fn download(','fn download_once13('))
    s=change(s,'while MHA_DOWNLOAD_PAUSED.load(std::sync::atomic::Ordering::Relaxed) {','while MHA_DOWNLOAD_PAUSED.load(std::sync::atomic::Ordering::Relaxed)||!ready13() {')
    s=change(s,'        let mut q=self.batch.lock().unwrap();\n        if !q.wanted.is_empty(){return}','''        if !crate::downloads::opt13("recover"){restored.mha_paused=true;}
        let mut q=self.batch.lock().unwrap();
        if !q.wanted.is_empty(){return}''')
    s=change(s,'std::time::Duration::from_secs(mha_timeout()),&mut task','std::time::Duration::from_secs(if net13()=="cellular"{mha_timeout().max(180)}else{mha_timeout()}),&mut task')
    return s+'''
fn net13()->String{
    std::fs::read_to_string(crate::data_dir().join("mha-network-state.txt")).unwrap_or_default().split('|').nth(1).unwrap_or("unknown").to_owned()
}
fn allowed13(n:&str)->bool{
    match n{"cellular"|"wifi"=>crate::downloads::opt13(n),"offline"=>false,_=>true}
}
fn ready13()->bool{
    if !allowed13(&net13()){return false}
    let base=crate::data_dir();
    if base.join("mha-shared-folder.txt").exists(){
        return std::fs::read_to_string(base.join("mha-storage-report")).is_ok_and(|v|v.starts_with("Escritura disponible"))
    }
    true
}
'''
edit13('src/backend.rs',net13)
edit13('src/ui/mod.rs',lambda s:change(s,'    fn nav_back(&mut self, ctx: &egui::Context) {','''    fn nav_back(&mut self, ctx: &egui::Context) {
        #[cfg(target_os="android")]
        if ctx.data_mut(|d|{let ids=d.get_temp_mut_or_default::<Vec<String>>(egui::Id::new("batch-ids"));let active=!ids.is_empty();ids.clear();active}){return}'''))

# Provide an additional isolated build so a changed ephemeral debug key never
# requires removing an existing installation just to verify the new version.
edit13("mha-native/repackage.py",lambda s:s+'''
m.set("package","com.hacktex.ytmrs.port.preview13")
app.set(a("label"),"Music Mha 0.5.13 Prueba")
activity.set(a("label"),"Music Mha 0.5.13 Prueba")
app.find("provider").set(a("authorities"),"com.hacktex.ytmrs.port.preview13.shareaudio")
tree.write(work/"AndroidManifest.xml",encoding="utf-8",xml_declaration=True)
trial=work/"preview.apk"
subprocess.run([str(tools/"aapt"),"package","-f","-F",str(trial),"-M",str(work/"AndroidManifest.xml"),"-I",str(jar),"-S",str(root/"android-res")],check=True)
with zipfile.ZipFile(apk) as original,zipfile.ZipFile(trial,"a") as out:
    for e in original.infolist():
        if (e.filename.startswith(("lib/","assets/")) or e.filename=="classes.dex") and not e.is_dir():
            out.writestr(e,original.read(e))
extra=Path(os.environ.get("GITHUB_WORKSPACE",str(root.parent)))/"dist"
extra.mkdir(exist_ok=True)
preview=extra/"Music-Mha-0.5.13-Prueba-paralela.apk"
subprocess.run([str(tools/"zipalign"),"-P","16","-f","4",str(trial),str(aligned)],check=True)
subprocess.run([str(tools/"apksigner"),"sign","--ks",str(key),"--ks-key-alias","androiddebugkey","--ks-pass","pass:android","--key-pass","pass:android","--out",str(preview),str(aligned)],check=True)
subprocess.run([str(tools/"apksigner"),"verify","--verbose",str(preview)],check=True)
assert "com.hacktex.ytmrs.port.preview13" in subprocess.check_output([str(tools/"aapt"),"dump","badging",str(preview)],text=True)
''')
def extra13(s):
    s=change(s,'            for t in tracks{','''            let multi=!groups.is_empty();
            for t in tracks{''')
    s=change(s,'                if videos{if let Some((v,p,m))','''                if multi{
                    let p=crate::mha_art::track_file(&t.id);
                    if p.is_file(){items.push(Item{track:t.clone(),path:p,kind:"art".into(),ext:"png".into(),video:None,meta:serde_json::Value::Null});}
                }
                if videos{if let Some((v,p,m))''')
    s=change(s,'match kind{"audio"=>ext_ok(ext)', 'match kind{"art"=>ext=="png"&&len<=16*1024*1024,"audio"=>ext_ok(ext)')
    s=change(s,'let exists=match kind{"audio"=>','let exists=match kind{"art"=>crate::mha_art::track_file(&t.id).is_file(),"audio"=>')
    s=change(s,'            "audio"=>crate::downloads::mha_lan_import','''            "art"=>{crate::mha_art::save(&t.id,&[],&std::fs::read(&ready)?);Ok(())},
            "audio"=>crate::downloads::mha_lan_import''')
    s=change(s,'            PLAN.lock().unwrap().take();status(format!("Enviado:', '            BATCH.lock().unwrap().clear();PLAN.lock().unwrap().take();status(format!("Enviado:')
    s=change(s,'            if !ordered.is_empty(){crate::mha_library::create(&name,ordered)?;}','''            if !ordered.is_empty(){
                let duplicate=crate::mha_library::same13(&name,&ordered);
                if !duplicate{crate::mha_library::create(&name,ordered)?;}
            }''')
    return s
edit13("src/ui/mha_lan.rs",extra13)
edit13("src/mha_library.rs",lambda s:s+'''
pub fn same13(title:&str,tracks:&[Track])->bool{
    state().lock().unwrap().lists.iter().any(|p|p.title==title&&p.tracks.iter().map(|t|&t.id).eq(tracks.iter().map(|t|&t.id)))
}
''')

def polish13(s):
    s=change(s,'if ui.button("✕").clicked()', 'if widgets::icon_button(ui,icon::X,18.,"Cancelar selección",false).clicked()')
    s=change(s,'            let zip=ui.add_sized([w,42.],egui::Button::new("↓  Guardar ZIP")).clicked();\n            let lan=ui.add_sized([w,42.],egui::Button::new("Compartir por WiFi")).clicked();','''            let action=|ui:&mut Ui,label:&str,wifi:bool|{
                let (r,hit)=ui.allocate_exact_size(vec2(w,42.),Sense::click());
                let p=ui.painter();let ink=theme::text();
                p.rect_filled(r,12.,Color32::from_white_alpha(if hit.hovered(){45}else{25}));
                p.rect_stroke(r,12.,egui::Stroke::new(1.,Color32::from_white_alpha(30)),egui::StrokeKind::Inside);
                let font=theme::bold(if w<158.{12.}else{14.});
                let text=p.layout(label.to_owned(),font,ink,(w-24.).max(1.));
                let x=r.center().x-(text.size().x+23.)/2.;
                let c=pos2(x+8.,r.center().y);
                if wifi{
                    p.circle_filled(c+vec2(0.,5.),1.6,ink);
                    for radius in [5.0f32,9.,13.]{
                        let points=(0..=12).map(|i|{let angle=(i as f32-6.)*0.13;c+vec2(radius*angle.sin(),6.-radius*angle.cos())}).collect::<Vec<_>>();
                        p.add(egui::Shape::line(points,egui::Stroke::new(1.6,ink)));
                    }
                }else{widgets::icon_at(ui,c,icon::DOWNLOAD,19.,ink);}
                p.galley(pos2(x+23.,r.center().y-text.size().y/2.),text,ink);
                hit.clicked()
            };
            let zip=action(ui,"Guardar ZIP",false);
            let lan=action(ui,"Compartir por WiFi",true);''')
    return s
edit13('src/ui/pages.rs',polish13)
def background13(s):
    s=change(s,'    private String lastNetwork="";\n    private void publishNetwork(){','''    private static String lastNetwork="";
    static synchronized void publishNetwork(Context owner){''')
    s=change(s,'android.net.ConnectivityManager cm=getSystemService(', 'android.net.ConnectivityManager cm=owner.getSystemService(')
    s=change(s,'if(!key.equals(lastNetwork)){MhaMediaService.atomic(file("mha-network-state.txt"),key);','if(!key.equals(lastNetwork)||!new File(owner.getFilesDir(),"mha-network-state.txt").exists()){MhaMediaService.atomic(new File(owner.getFilesDir(),"mha-network-state.txt"),key);')
    s=change(s,'        publishNetwork();','        publishNetwork(MhaActivity.this);')
    s=change(s,'        super.onCreate(state);','        publishNetwork(this);\n        super.onCreate(state);')
    s=change(s,'setIntent(i);handleLaunch(i);','''setIntent(i);
        if(Intent.ACTION_MAIN.equals(i.getAction())&&i.hasCategory(Intent.CATEGORY_LAUNCHER))MhaMediaService.sendCommand(this,"auto_open13");
        handleLaunch(i);''')
    return s
edit13("mha-native/MhaActivity.java",background13)
edit13("mha-native/MhaDownloadService.java",lambda s:change(s,'        JSONObject s=state();long now=', '        MhaActivity.publishNetwork(MhaDownloadService.this);\n        JSONObject s=state();long now='))
edit13("src/ui/mha_native.rs",lambda s:change(s,'                "open_downloads"=>','''                "auto_open13" if mha_car()&&app.current().is_some()=>{
                    if crate::downloads::opt13("player"){app.np_open=true;app.np_tab=NpTab::Art;}
                    if crate::downloads::opt13("play")&&!app.playing()&&!app.buffering{app.toggle();}
                },
                "open_downloads"=>'''))

# Bounded batch metadata, downloaded covers and stable playlist ordering.
def collections13(s):
    s=s.replace('Vec<(String,Vec<String>)>','Vec<(String,String,Vec<String>)>')
    s=change(s,'groups.iter().all(|(n,_)|n.len()<=1024)','groups.iter().all(|(id,n,_)|id.len()<=1024&&n.len()<=1024)')
    s=change(s,'groups.iter().map(|p|(p.title.clone(),','groups.iter().map(|p|(p.id.clone(),p.title.clone(),')
    s=change(s,'        for (name,ids) in groups{','        for (origin,name,ids) in groups{')
    s=change(s,'            if !ordered.is_empty(){','''            if origin.starts_with("mha:album:"){continue}
            if !ordered.is_empty(){''')
    s=change(s,'            let multi=!groups.is_empty();','''            let multi=!groups.is_empty();
            if multi{
                let by_id=tracks.iter().map(|t|(t.id.as_str(),t)).collect::<std::collections::HashMap<_,_>>();
                for (origin,_,ids) in &groups{
                    let Some(t)=ids.first().and_then(|id|by_id.get(id.as_str()).copied())else{continue};
                    if let Some(path)=crate::mha_art::mha_zip_cover(origin,std::slice::from_ref(t)){
                        items.push(Item{track:t.clone(),path,kind:"collection".into(),ext:"png".into(),video:None,meta:serde_json::json!(origin)});
                    }
                }
            }''')
    s=change(s,'    for i in 0..count{','''    let mut covers=std::collections::HashMap::new();
    for i in 0..count{''')
    s=change(s,'match kind{"art"=>ext=="png"', 'match kind{"collection"|"art"=>ext=="png"')
    s=change(s,'            "art"=>{crate::mha_art::save','''            "collection"=>{
                let origin=head["meta"].as_str().unwrap_or("");
                anyhow::ensure!(groups.iter().any(|(k,_,_)|k==origin),"Portada sin colección");
                let tmp=staging.join(format!("cover-{hash}.png"));
                std::fs::rename(&ready,&tmp)?;covers.insert(origin.to_owned(),tmp);Ok(())
            },
            "art"=>{crate::mha_art::save''')
    s=change(s,'            if origin.starts_with("mha:album:"){continue}', '''            let cover=covers.get(&origin).and_then(|p|std::fs::read(p).ok());
            if origin.starts_with("mha:album:"){
                if let Some(bytes)=cover{crate::mha_art::save_collection(&origin,&bytes);}
                continue
            }''')
    s=change(s,'if !duplicate{crate::mha_library::create(&name,ordered)?;}','''if !duplicate{let id=crate::mha_library::create(&name,ordered)?;
                    if let Some(bytes)=cover{crate::mha_art::save_collection(&id,&bytes);}
                }''')
    s=change(s,'    }else if list&&!tracks.is_empty(){','''        for p in covers.values(){let _=std::fs::remove_file(p);}
    }else if list&&!tracks.is_empty(){''')
    return s
edit13("src/ui/mha_lan.rs",collections13)
