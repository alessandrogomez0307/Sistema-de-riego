# FloraAI 

**FloraAI** es un proyecto de riego automatizado y diagnóstico botánico que integra una interfaz web adaptable, visión por computadora mediante la **API de OpenAI** y un microcontrolador **ESP32** conectado a un sensor capacitivo de humedad de suelo y una minibomba de agua.

---

## Flujo Principal y Diagnóstico Botánico

1. **Captura de imagen:** El proceso inicia con una fotografía de la planta tomada desde la computadora o directamente con la cámara del teléfono mediante un **código QR** generado en la red local.
2. **Procesamiento seguro:** Un servidor ligero en **Python** procesa la imagen utilizando una clave privada configurada mediante variables de entorno.
3. **Análisis con IA:** Se consulta un modelo de visión para:
   - Identificar la especie de la planta.
   - Determinar el porcentaje mínimo de humedad que requiere su sustrato.
   - Sugerir la duración óptima del pulso de riego.
   - Ofrecer recomendaciones breves de cuidado.

---

## Arquitectura de Hardware y Control

A nivel de hardware, el **ESP32** opera un servidor HTTP propio en la red Wi-Fi local con las siguientes capacidades:

- **Telemetría en tiempo real:** Reporta lecturas analógicas y porcentuales de humedad del sustrato.
- **Riego manual:** Ejecuta activaciones de la minibomba bajo demanda desde la interfaz.
- **Modo autónomo no bloqueante:** Hidrata la maceta automáticamente cuando la humedad desciende del umbral configurado, respetando tiempos de absorción entre pulsos para evitar desbordamientos.

---

## Interfaz Web

Todo el sistema se controla desde una **interfaz web responsiva** diseñada para monitoreo y operación fluida:

- **Monitoreo en vivo:** Barra lateral con métricas actualizadas de humedad y estado del sistema.
- **Retroalimentación visual:** Animaciones dinámicas que reflejan el nivel de hidratación de la planta.
- **Historial de datos:** Bitácora histórica de lecturas y eventos de riego exportable a formato **CSV**.
