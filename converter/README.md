# Music MHA Converter 1.0.0 — Android ARM64

Standalone offline converter application (package `com.mha.converter`, Android 8.0+), independent of Music MHA. This branch does not modify Music MHA source or its main branch.

## Workflow
- Android share target: SEND, SEND_MULTIPLE, VIEW, audio, video with audio track, ZIP and octet-stream. Import files/ZIP via the Android document picker or scan a selected folder.
- Input data is staged in private app storage so temporary content URI permissions need not survive conversion. The original files are never modified. Clear removes only staged copies.
- Choose a writable output tree (SAF). Its grant and user settings are persisted. Output can also be chosen each conversion. Individual results are kept in a uniquely named session subfolder to avoid overwrites; ZIP is created in the chosen folder.
- MP3, M4A/AAC, FLAC, PCM WAV, Opus, Ogg Vorbis, ALAC, raw AAC and WMA. Smart stream copy if compatible (fall back to encode). The lossless targets do not restore quality lost in the source.
- Global and audio stream tags mapped by FFmpeg. MP3/FLAC/M4A cover embedding; Ogg/Opus METADATA_BLOCK_PICTURE when possible. JSON fallback for tags, separate cover for other containers; matching LRC/TXT/JSON in imported ZIP preserved. M3U8 in processing order. Unknown/proprietary tags and player-specific presentation cannot be guaranteed.
- Foreground service, notification progress, cancel, pause between tracks. A stopped/killed process preserves staged sources; restart manually, not automatic exact-track resume. Conversion and ZIP use local storage; large archives need free space for staged input and output.
- No network permission, ads, subscription, root or all-files access.

## Build 
`mha-converter.yml` produces a signed debug APK and SHA256SUMS. ARM64 native FFmpeg 7.1.1 and LAME/Opus/Vorbis are built from pinned source release URLs; their corresponding source distributions, configuration and licensing are separately uploaded. No media is included. The initial APK is debug-signed; later versions need a stable signing key before reliable upgrades.

## Acceptance checklist (physical Android device, pending)
1. Share MP3/M4A and ZIP playlist from Music MHA 0.7.0; confirm item appears in Android sharesheet and files import.
2. Import multiple files and scan a folder. Verify output tree persists after relaunch.
3. Convert a tagged file with album art to each format; inspect output tags, cover and duration.
4. Import ZIP with nested folders, duplicate names, LRC and non-audio members; inspect M3U8, archive integrity, and sidecars.
5. Pause/continue, background notification, cancel, run again; verify originals remain untouched.
6. Test microSD, USB, low storage and revoked permission; confirm explicit failure and retained imports.
7. Check install and run on a recent ARM64 Android phone, including Android 15+.
