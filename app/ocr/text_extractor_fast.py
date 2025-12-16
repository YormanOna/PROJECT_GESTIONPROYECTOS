"""
Extractor de texto usando EasyOCR (MUCHO MÁS RÁPIDO que TrOCR)
Alternativa optimizada para detección en tiempo real
"""

import easyocr
from PIL import Image
import numpy as np
import logging

logger = logging.getLogger(__name__)

class ExtractorTextoEasyOCR:
    def __init__(self, idiomas=['es']):
        """
        Inicializa EasyOCR
        idiomas: lista de códigos de idioma ('es' español) - Solo español para velocidad
        """
        logger.info(f"[CARGA] Cargando EasyOCR con idiomas: {idiomas}...")
        try:
            self.reader = easyocr.Reader(idiomas, gpu=False, verbose=False)
            logger.info("[OK] EasyOCR cargado exitosamente")
        except Exception as e:
            logger.error(f"[ERROR] Error cargando EasyOCR: {e}")
            raise
    
    def extraer(self, imagen):
        """Extrae texto de una imagen (optimizado)"""
        try:
            # Convertir PIL Image a numpy array
            if isinstance(imagen, Image.Image):
                # OPTIMIZACIÓN: Reducir resolución para velocidad
                ancho, alto = imagen.size
                # Si la imagen es muy grande, reducirla
                if ancho > 1920 or alto > 1080:
                    factor = min(1920/ancho, 1080/alto)
                    nuevo_ancho = int(ancho * factor)
                    nuevo_alto = int(alto * factor)
                    imagen = imagen.resize((nuevo_ancho, nuevo_alto), Image.Resampling.LANCZOS)
                    logger.debug(f"[OPT] Imagen redimensionada a {nuevo_ancho}x{nuevo_alto}")
                
                imagen_np = np.array(imagen)
            else:
                imagen_np = imagen
            
            # EasyOCR con configuración optimizada para velocidad
            resultado = self.reader.readtext(
                imagen_np, 
                detail=0,           # Solo texto, sin coordenadas
                paragraph=True,     # Agrupar en párrafos (más rápido)
                min_size=15,        # Ignorar texto muy pequeño
                text_threshold=0.6  # Umbral más permisivo (más rápido)
            )
            texto = ' '.join(resultado)
            return texto.strip()
        except Exception as e:
            logger.error(f"[ERROR] Error en EasyOCR: {e}")
            return ""

# Instancia global
_extractor_easy = None

def extraer_texto_rapido(imagen):
    """Función para extracción rápida con EasyOCR"""
    global _extractor_easy
    if _extractor_easy is None:
        _extractor_easy = ExtractorTextoEasyOCR()
    
    return _extractor_easy.extraer(imagen)
