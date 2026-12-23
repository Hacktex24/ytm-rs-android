# Music MHA 0.7.0 / Music MHA Lite 0.7.7 — candidate
Dec 23, 2026. Experimental builds only; do not replace the stable branch or production Vercel deployment.
Native Android base port-upstream 1d12f83e1d7f0fcb8eab9e7bd2d3091adbb4bee3; upstream 36fce0220f93b44c2faa0b5a9e34e61fe7b191fa. Lite source from deployed 0.7.6. Upstream changes adapted by behavior rather than replacing the custom Android port. Existing package ID and data formats retained. This test explicitly uses the runner's debug signing key by owner authorization. A future production build must use a single permanent keystore held in GitHub encrypted secrets, never committed to the repository. Installing this test over a differently signed APK may fail; back up data before uninstalling anything.

## 50-point scope / source-level mapping
"Base" means an existing implementation retained, not a newly claimed change; "adapted" means additional code in this candidate. No claims of actual device performance, 200k benchmark, CarPlay runtime, or complete vocal removal. Lite is PWA, not a second Android APK. Native Car integration and offline LAN protocol remain Android-only. 
1. Video recovery — adapted: MhaVideo61 bounded decoder restart, clock/frame watchdog, distinct generation tokens; Lite recovery.
2. Audio recovery — base: playback::recover, stream retry. Lite interrupted playback recovery.
3. Startup — base: asynchronous download/file check and catalog cache; adapted: Lite search index yields in batches, native readiness.
4. Prefetch — base: next track / head buffer; adapted: Lite browser range loading, not entire remote blob.
5. Seek — base: stream priority and async audio decoder; adapted: video seek throttle and drift control.
6. Song/video mode — base: native show_video / video_tick; Lite retains preference on queue advancement.
7. Local-first — base: native local audio/video; Lite checks local blobs before streaming.
8. Media3 — adapted to 1.6.1, preserving compileSdk 35 and package.
9. Hardware video decode — base: Media3 renderer with decoder fallback, native surface.
10. Decoder recovery — adapted: bounded retries before fallback, new session can retry independently.
11. Adaptive video buffer — base: local vs network and car buffer with initial 10% bounded; keep.
12. Video validation — adapted: size + MP4 ftyp/index validation, cache per metadata stamp; range checks.
13. Repair only damaged videos — base: native saved-video lookup gates recovery; adapted: validated local stream, resume only matching header and size.
14. Offline video — base: local native MP4 path; adapted: Lite local asset verification and recovery.
15. Karaoke — adapted: no AI, center-band stereo attenuation, both clients, visible only in lyrics for songs; mono/decentered vocals not separable.
16. Normalization — adapted: native existing loudness control in Playback only, default off for fresh install, retained existing preference; Lite slow attenuation-only level control within Playback.
17. First-open downloads — adapted: native readiness report/route generation and Lite token initialization/retry.
18. Async initialization — base: worker startup, portable migration, catalog page cache; adapted Lite batched asynchronous search indexing.
19. Persistent download queue — base native JSON journal; Lite persistent local download resume queue.
20. Transient retry — base native range retry; adapted native startup and video, Lite auth/transport recoveries.
21. Updates do not block playback — base async tasks; adapted prioritization of active audio over batch.
22. Resume downloads — adapted native audio block checksums and fresh-header identity, video matching header partial resume; Lite saved files/collection resume (partial individual browser file restarts).
23. Storage/routing validation — base path validation and probes; adapted route readiness and validation.
24. Diagnostics — base logs; adapted video retry and resume block diagnostics.
25. Deduplication — base native ids / saved set, Lite cleanCatalog; no duplicate files introduced.
26. Design for 200k songs — adapted: remove 150k total-files gate, 1.4M assets, 384MiB master cap, indexed search; actual memory/time benchmark pending.
27. SQLite + FTS5 — base native catalog; adapted row positions and vocabulary. Lite uses browser index and existing SQLite import; avoids adding a separate large SQLite copy.
28. Paging — base native virtual tiles / lazy queue, Lite DOM slices; adapted indexed query.
29. Typo tolerance — adapted native approximate FTS vocabulary and Lite edit-distance search.
30. No full disk scan on normal startup — base native existing-index startup and background file checks; Lite daily incremental master metadata.
31. GPU — base native Media3 surface/hardware and cover-only ambient UI.
32. CPU background — base pacing and stopping hidden video; adapted bounded search batching and transfer status pacing.
33. Memory — base stream windows / lazy queue; adapted capped prefetch, recommendation candidate set, validation cache.
34. Artwork cache — base native portable cache and Lite LRU.
35. Offline artwork — base native portable covers, Lite cached assets.
36. On-demand lyrics/cache — base native lyric state and Lite local lyric assets.
37. Incremental history — adapted native append journal and compact, Lite per-song counts.
38. Restore queue — base native Session and Lite checkpoint.
39. Recommendations — base local library shelves and profiles; adapted Lite bounded candidate set for large libraries.
40. Playlist export — adapted native JSON/CSV share, Lite JSON/CSV download, old ZIP/M3U kept.
41. Ambient animation — base native existing pacing / cover-based shader; Lite light mode and cover palette.
42. Video background only from cover — base native Android excludes frame recolour; Lite palette uses song cover.
43. Light interface — base lightweight mode/pacing; retained.
44. Installed version — adapted native General settings, Lite incremented source/package version.
45. Build date/id — adapted CI metadata exposed in settings.
46. Compatible dependency maintenance — Media3 1.6.1; original TLS/security/session primitives retained, no wholesale dependency migration or unverified compatibility claim.
47. Incremental Drive — base existing master owner/revision/delta and resumable upload, adapted asset capacity/lookup comparison.
48. LAN transfer — base encrypted resumable protocol, SHA256, duplicate skip; adapted progress throttling and TCP control latency. No internet required.
49. Car integration — base vehicle layout/media browser and car quality/buffer; adapted recovery and preserved car-only resource limits. Runtime vehicle validation pending; karaoke restricted to phone lyrics.
50. Lite compatibility — full Lite source on the same candidate branch, independent build; Drive broker and existing data/pairing schema preserved. No Vercel production deployment.

## Test status
Android patch applies to recovered source. GitHub Actions is authorized to perform cargo/Gradle compilation; hardware and regression checks are owner-led. Lite local JS syntax and synthetic DSP/search and existing repository tests passed. No published stable release. 
