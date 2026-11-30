# ytm-rs-android

Port experimental de [grapedjuice/ytm-rs](https://github.com/grapedjuice/ytm-rs), GPL-3.0-only. Esta versión 0.1 es una prueba de interfaz nativa ARM64 con el modelo Track original (blob eccebdd67a817d48cfe9646e11685a37a71de431). Solo datos de prueba; no hay reproducción, conexión, descargas ni inicio de sesión todavía.

## Compilar
Abre Actions > Android ARM64 prototype > Run workflow. Los pushes a main también disparan el flujo. Si termina correctamente, descarga el artefacto YTM-Rust-Android-prototype-ARM64, extrae la APK debug e instálala en Android. La firma debug puede cambiar entre ejecuciones. No se ha probado en dispositivo. Código fuente y licencia incluidos.

## Próximos pasos
Migración del backend Rust, audio, sesión segura, interfaz adaptable, MediaSession y persistencia. No se ha medido el consumo de memoria.
