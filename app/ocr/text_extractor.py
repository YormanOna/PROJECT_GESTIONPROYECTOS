from transformers import TrOCRProcessor, VisionEncoderDecoderModel
from PIL import Image
import torch
import warnings
import logging

warnings.filterwarnings('ignore')
logger = logging.getLogger(__name__)

class ExtractorTextoTrOCR:
    def __init__(self, modelo='microsoft/trocr-base-printed'):
        """
        Inicializa TrOCR para extracción de texto
        Modelos disponibles:
        - microsoft/trocr-small-printed (más rápido, menos preciso)
        - microsoft/trocr-base-printed (balanceado) ✓ RECOMENDADO
        - microsoft/trocr-large-printed (más preciso, más lento)
        - microsoft/trocr-small-handwritten (texto manuscrito)
        """
        logger.info(f"[CARGA] Cargando modelo TrOCR: {modelo}...")
        
        try:
            self.processor = TrOCRProcessor.from_pretrained(modelo)
            self.model = VisionEncoderDecoderModel.from_pretrained(modelo)
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            self.model.to(self.device)
            
            # Optimizaciones para CPU
            if self.device == "cpu":
                self.model.eval()  # Modo evaluación (más rápido)
                torch.set_num_threads(4)  # Limitar threads
            
            logger.info(f"[OK] TrOCR cargado en {self.device.upper()}")
        except Exception as e:
            logger.error(f"[ERROR] Error cargando TrOCR: {e}")
            raise
    
    def procesar(self, imagen):
        """
        Extrae texto de una imagen usando TrOCR
        """
        try:
            # Validar imagen
            if imagen is None or not hasattr(imagen, 'size'):
                logger.warning("Imagen inválida")
                return ""
            
            # Convertir imagen a RGB si es necesaria
            if imagen.mode != 'RGB':
                imagen = imagen.convert('RGB')
            
            # Procesar imagen
            with torch.no_grad():  # No calcular gradientes (más rápido)
                pixel_values = self.processor(imagen, return_tensors="pt").pixel_values
                pixel_values = pixel_values.to(self.device)
                
                # Generar texto
                generated_ids = self.model.generate(
                    pixel_values,
                    max_length=64,  # Limitar longitud
                    num_beams=1,    # Búsqueda greedy (más rápido)
                )
                texto = self.processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
            
            return texto.strip()
            
        except Exception as e:
            logger.error(f"[ERROR] Error en TrOCR.procesar: {e}")
            return ""
    
    def procesar_por_bloques(self, imagen, tamaño_bloque=(384, 384), max_bloques=12):
        """
        Divide la imagen en bloques y procesa cada uno
        Útil para imágenes grandes con múltiples líneas de texto
        """
        try:
            if imagen is None:
                return ""
            
            ancho, alto = imagen.size
            textos = []
            bloques_procesados = 0
            
            # Calcular paso (con overlap del 10% para no perder texto)
            paso_x = int(tamaño_bloque[0] * 0.9)
            paso_y = int(tamaño_bloque[1] * 0.9)
            
            # Dividir en bloques
            for y in range(0, alto, paso_y):
                if bloques_procesados >= max_bloques:
                    logger.debug(f"[LIMIT] Limite de bloques alcanzado ({max_bloques})")
                for x in range(0, ancho, paso_x):
                    if bloques_procesados >= max_bloques:
                        break
                    
                    # Extraer bloque
                    x2 = min(x + tamaño_bloque[0], ancho)
                    y2 = min(y + tamaño_bloque[1], alto)
                    bloque = imagen.crop((x, y, x2, y2))
                    
                    # Procesar solo bloques significativos
                    if bloque.size[0] > 100 and bloque.size[1] > 50:
                        texto = self.procesar(bloque)
                        if texto and len(texto.strip()) > 3:
                            textos.append(texto)
                            bloques_procesados += 1
            
            resultado = ' '.join(textos)
            logger.debug(f"[INFO] Procesados {bloques_procesados} bloques, {len(resultado)} caracteres extraidos")
            return resultado
            
        except Exception as e:
            logger.error(f"[ERROR] Error procesando por bloques: {e}")
            return ""

# Instancia global (singleton)
_extractor = None

def extraer_texto(imagen, idioma='spa+eng'):
    """
    Función wrapper para compatibilidad con código existente
    idioma: parámetro mantenido por compatibilidad pero no se usa en TrOCR
    """
    global _extractor
    if _extractor is None:
        from config.settings import MODELO_TROCR
        _extractor = ExtractorTextoTrOCR(modelo=MODELO_TROCR)
    
    # Para pantallas completas, usar procesamiento por bloques optimizado (SOLO 4 BLOQUES)
    return _extractor.procesar_por_bloques(imagen, max_bloques=4)

def extraer_texto_simple(imagen):
    """Extrae texto de imágenes pequeñas o con poco texto"""
    global _extractor
    if _extractor is None:
        from config.settings import MODELO_TROCR
        _extractor = ExtractorTextoTrOCR(modelo=MODELO_TROCR)
    
    return _extractor.procesar(imagen)