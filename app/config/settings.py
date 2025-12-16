# Configuración general
INTERVALO_MONITOREO = 3  # segundos entre capturas (optimizado para respuesta inmediata)
UMBRAL_CONFIANZA = 0.65   # umbral reducido para mayor sensibilidad

# Configuración de capturas
GUARDAR_CAPTURAS = True  # Guardar capturas cuando se detecta odio
CARPETA_CAPTURAS = 'capturas_odio'  # Carpeta donde se guardan las capturas

# Selección de motor OCR
# 'easyocr' = Más rápido, buena precisión (RECOMENDADO para tiempo real)
# 'trocr' = Más preciso pero MUY lento
MOTOR_OCR = 'easyocr'

# Configuración TrOCR
# Opciones: 'microsoft/trocr-small-printed', 'microsoft/trocr-base-printed', 'microsoft/trocr-large-printed'
MODELO_TROCR = 'microsoft/trocr-small-printed'  # Más rápido para detección en tiempo real

# Configuración del modelo de detección de odio
MODELO_DETECCION = 'pysentimiento/robertuito-hate-speech'  # español
# MODELO_DETECCION = 'facebook/roberta-hate-speech-dynabench-r4-target'  # inglés

# Archivo con palabras/frases de odio personalizadas
ARCHIVO_PALABRAS_ODIO = 'config/palabras_odio.txt'
HABILITAR_DETECCION_PERSONALIZADA = True

# Logging
HABILITAR_LOGS = True
RUTA_LOGS = 'logs/app.log'