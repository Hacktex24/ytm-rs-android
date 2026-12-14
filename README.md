# Mha CarOS 0.5.0

Launcher experimental para CarBox de 6.5 pulgadas basado en StradaOS GPL-3.0, revisión 76566b5201f0fabd051bc3a8553b82195672ea1e. El flujo mha-caros.yml genera la APK de prueba y sus fuentes con licencia.

## Configuración y pruebas con el auto estacionado

1. Elige CarOS como Inicio, concede ubicación precisa y acceso a notificaciones. En Music Mha 0.5.11 reproduce una canción y pausa. En CarOS, Ajustes → Música, activa la reanudación y prueba con Probar reanudación. Vuelve a Música para ver el resultado. Prueba un arranque y un despertar tras más de un minuto con pantalla apagada. El intento dura hasta 30 segundos y puede abrir Music Mha una vez.
2. En Ajustes → Navegación descarga el mapa de México por Wi-Fi o abre un .map de Mapsforge. Con el mapa cargado se utiliza el mismo archivo en su zona de cobertura con y sin red. Sin archivo solo están disponibles las teselas almacenadas al perder internet. La búsqueda y el cálculo local A* tienen límites de distancia y cobertura. Verifica tu recorrido antes de salir.
3. Configura Casa y Trabajo con coordenadas o GPS, horarios sin traslape y viajes automáticos. Inicio mantiene el reproductor junto al mapa. Mapa amplía la navegación. El cálculo en línea envía origen y destinos al proveedor. Busca lugares con Photon/Nominatim. Sin tráfico se usa OSRM, después el mapa o caché cuando estén disponibles.
4. Para tráfico configura una clave personal de TomTom con Routing y Traffic, activa tráfico y verifica la fuente de la ruta. Consulta las cuotas de tu cuenta. La revisión cada tres minutos se limita a rutas activas sin paradas intermedias, con GPS reciente y CarOS visible. Compara el tiempo restante estimado con nuevas alternativas y cambia si el ahorro estimado supera cinco minutos. Una consulta fallida mantiene la guía actual. Prueba desconectar y reconectar la red.
5. En Ajustes → Sistema cambia Inicio a otro launcher antes de forzar detención o desinstalar. Confirma en Android. Music Mha es independiente.

La firma de depuración puede variar entre compilaciones. Conserva tu configuración antes de reinstalar.
