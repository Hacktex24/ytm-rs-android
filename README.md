# Mha CarOS — Android launcher, Fiesta sedan 2019
Initial experimental build, not production ready. Independent application ID (com.hacktex.mhacar; debug suffix). This branch is an independent build recipe based on GPL-3.0 StradaOS 2.47.1, pinned to commit 76566b5201f0fabd051bc3a8553b82195672ea1e; upstream copyright and license are retained, and CI publishes corresponding modified source alongside the APK.
 
- Native compact home with upstream map and weather, Music Mha session only, six-button bar; swipe left starting at right edge for vehicle.
- GPS speed is unavailable without fresh speed fix. Tire 35 PSI labels are reference only, not a reading. OBD disabled for initial build.
- Vehicle preview included, 16-view local ZIP import supported (fiesta_00.webp … fiesta_15.webp). Drag image to rotate. No 3D engine.
- Local keypad and contacts, Android telephony for calls (in-call screen is system-controlled). Native system and external apps remain normal.
- Offline map file and viewed-tile cache from upstream, persisted bounded disk storage. Offline route reuse only, not guaranteed offline route generation. Map servers receive tile coordinates, route services receive positions, Open-Meteo receives rounded coordinates. No arbitrary web browser inside launcher.
- Central HTTPS allowlist, direct redirects blocked, no update checks, cover lookup, Link receiver, or AI in normal UI. This is not a comprehensive independent binary/network audit. Some inactive upstream code remains.
- Debug APK uses debug signing; upgrade signature stability and CarBox testing still required.
- No changes to Music Mha branches.
