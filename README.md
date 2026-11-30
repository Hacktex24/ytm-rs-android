# ytm-rs-android
Port experimental de [grapedjuice/ytm-rs](https://github.com/grapedjuice/ytm-rs), GPL-3.0-only. v0.2 añade icono original del port, búsqueda anónima experimental basada en el cliente upstream, modelo Track y favoritos locales. El usuario confirmó que v0.1 abre en Android; v0.2 aún no está probada. La búsqueda usa una interfaz no oficial que puede cambiar. Abrir una canción envía al servicio YouTube Music; no hay reproducción interna, sesión de Google, descargas, sincronización ni controles en segundo plano.

## Compilar
Actions > Android ARM64 prototype. Los pushes a main disparan el flujo. Descarga YTM-Rust-Android-prototype-ARM64 y extrae la APK debug. La firma debug puede cambiar entre compilaciones; puede requerir desinstalar la versión anterior (borra datos locales).
