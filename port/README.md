# Full upstream Android port (work in progress)

This branch supersedes the standalone v0.2 demonstration as the development direction, but leaves main intact. The exact upstream baseline is [36fce0220f93b44c2faa0b5a9e34e61fe7b191fa](https://github.com/grapedjuice/ytm-rs/tree/36fce0220f93b44c2faa0b5a9e34e61fe7b191fa), GPL-3.0-only. CI fetches the entire original source including UI, assets, localization, backend, downloads and audio. The Android preparation script adapts the native entry point, eframe platform feature, private storage, initial viewport and manifest. It does not replace the original UI or send songs to an external app.

The first CI run is a compile feasibility check. It is expected to expose remaining desktop-only dependencies. No APK is advertised or published by this workflow. If successful it proves type checking, not playback.

Remaining acceptance criteria:
- Original home shelves with artwork, albums, artists, search, library and downloads pages.
- Internal playback using the original audio/streaming architecture for authorized content; play/pause/seek, queue, next/previous, error handling.
- Android account authentication and secure credential storage.
- Touch layouts, portrait/landscape, keyboard, back navigation.
- Android media session, audio focus, background lifecycle, local storage and permitted downloads.
- Build/install tests, runtime verification, stable signing, corresponding GPL source.

Desktop-only modules (tray, media integration, hotkeys, login windows, external process tools, notification/updates) require target-specific adapters, not silent mock behavior. Review and adapt these based on the compile log. Upstream license and notices must remain intact.

## Compile check #2
QuickJS progressed after bindgen. The next failure was muda (desktop menu backend). The Android adapter explicitly disables close-to-tray; original desktop implementation remains unchanged. Native notification/media session controls are still pending.

## Compile check #3
The build passed the previous QuickJS and desktop-menu blockers and reached eframe 0.37. AccessKit requires Android GameActivity, whereas our APK target uses NativeActivity. Disable that feature in the generated Android manifest's Cargo configuration only; original desktop sources and graphical UI remain. Android screen-reader accessibility is not available in this initial port and needs a future platform integration.

## Compile check #4
The AccessKit conflict is resolved. rfd 0.17.2 has no Android file/folder dialog backend. Restrict it to desktop, use private app storage for the existing downloads module, and explicitly mark local upload, playlist image selection and custom download folder picking as unavailable on Android until a Storage Access Framework bridge is implemented. Original pages and underlying download/playback code remain; runtime behavior is unverified.
