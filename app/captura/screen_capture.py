from mss import mss
from PIL import Image
import logging
import os
from datetime import datetime

logger = logging.getLogger(__name__)

def capturar_pantalla(monitor=1, reducir=True):
    """
    Captura la pantalla completa
    monitor=1 captura la pantalla principal
    monitor=0 captura todas las pantallas
    reducir=True reduce la resolución para procesamiento más rápido
    """
    try:
        with mss() as sct:
            # Validar que el monitor existe
            if monitor >= len(sct.monitors):
                logger.warning(f"Monitor {monitor} no existe, usando monitor principal")
                monitor = 1
            
            screenshot = sct.grab(sct.monitors[monitor])
            img = Image.frombytes('RGB', screenshot.size, screenshot.bgra, 'raw', 'BGRX')
            
            # OPTIMIZACIÓN: Reducir tamaño para procesamiento más rápido
            if reducir:
                ancho, alto = img.size
                # Reducir a máximo 1280x720 para velocidad
                if ancho > 1280 or alto > 720:
                    factor = min(1280/ancho, 720/alto)
                    nuevo_ancho = int(ancho * factor)
                    nuevo_alto = int(alto * factor)
                    img = img.resize((nuevo_ancho, nuevo_alto), Image.Resampling.BILINEAR)
                    logger.debug(f"[OPT] Captura reducida a {nuevo_ancho}x{nuevo_alto} para velocidad")
            
            return img
    except Exception as e:
        logger.error(f"Error capturando pantalla: {e}")
        return None

def capturar_region(x, y, ancho, alto):
    """Captura una región específica de la pantalla"""
    try:
        with mss() as sct:
            monitor = {"top": y, "left": x, "width": ancho, "height": alto}
            screenshot = sct.grab(monitor)
            img = Image.frombytes('RGB', screenshot.size, screenshot.bgra, 'raw', 'BGRX')
            return img
    except Exception as e:
        logger.error(f"Error capturando región: {e}")
        return None

def guardar_captura(imagen, carpeta='capturas_odio', prefijo='odio'):
    """Guarda una captura con timestamp"""
    try:
        # Crear carpeta si no existe
        if not os.path.exists(carpeta):
            os.makedirs(carpeta)
            logger.info(f"[INFO] Carpeta creada: {carpeta}")
        
        # Generar nombre con timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        nombre_archivo = f"{prefijo}_{timestamp}.png"
        ruta_completa = os.path.join(carpeta, nombre_archivo)
        
        # Guardar imagen
        imagen.save(ruta_completa)
        logger.info(f"[SAVE] Captura guardada: {ruta_completa}")
        return ruta_completa
    except Exception as e:
        logger.error(f"[ERROR] Error guardando captura: {e}")
        return None