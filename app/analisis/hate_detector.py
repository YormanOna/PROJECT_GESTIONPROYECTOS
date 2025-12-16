from transformers import pipeline
import warnings
import os
import logging

warnings.filterwarnings('ignore')
logger = logging.getLogger(__name__)

class DetectorOdio:
    def __init__(self, modelo='pysentimiento/robertuito-hate-speech'):
        logger.info(f"[CARGA] Cargando modelo: {modelo}...")
        try:
            self.classifier = pipeline(
                "text-classification",
                model=modelo,
                device=-1  # -1 para CPU, 0 para GPU
            )
            logger.info("[OK] Modelo de deteccion cargado")
        except Exception as e:
            logger.error(f"❌ Error cargando modelo: {e}")
            raise
        
        # Cargar palabras personalizadas
        self.palabras_odio = self._cargar_palabras_personalizadas()
    
    def _cargar_palabras_personalizadas(self):
        """Carga palabras de odio desde archivo de configuración"""
        try:
            from config.settings import ARCHIVO_PALABRAS_ODIO, HABILITAR_DETECCION_PERSONALIZADA
            
            if not HABILITAR_DETECCION_PERSONALIZADA:
                return set()
            
            palabras = set()
            if os.path.exists(ARCHIVO_PALABRAS_ODIO):
                with open(ARCHIVO_PALABRAS_ODIO, 'r', encoding='utf-8') as f:
                    for linea in f:
                        linea = linea.strip()
                        # Ignorar comentarios y líneas vacías
                        if linea and not linea.startswith('#'):
                            palabras.add(linea.lower())
                logger.info(f"[INFO] Cargadas {len(palabras)} palabras/frases personalizadas")
            return palabras
        except Exception as e:
            logger.warning(f"[WARN] Error cargando palabras personalizadas: {e}")
            return set()
    
    def _detectar_palabras_personalizadas(self, texto):
        """Verifica si el texto contiene palabras de odio personalizadas"""
        if not self.palabras_odio:
            return False, 0.0
        
        texto_lower = texto.lower()
        for palabra in self.palabras_odio:
            if palabra in texto_lower:
                logger.info(f"[MATCH] Palabra personalizada detectada: '{palabra}'")
                return True, 1.0  # Confianza máxima para coincidencias exactas
        
        return False, 0.0
    
    def analizar(self, texto, umbral=0.7):
        """
        Analiza texto y retorna (es_odio, confianza)
        Combina detección personalizada con modelo de IA
        """
        if not texto or len(texto.strip()) < 10:
            return False, 0.0
        
        # Primero revisar palabras personalizadas
        es_odio_personalizado, confianza_personalizada = self._detectar_palabras_personalizadas(texto)
        if es_odio_personalizado:
            return True, confianza_personalizada
        
        # Si no hay coincidencias personalizadas, usar el modelo de IA
        try:
            # Limpiar texto: solo caracteres alfanuméricos y espacios básicos
            import re
            texto_limpio = re.sub(r'[^\w\s\.\,\!\?\-]', ' ', texto, flags=re.UNICODE)
            texto_limpio = ' '.join(texto_limpio.split())  # Normalizar espacios
            
            # Validar que el texto limpio no esté vacío
            if len(texto_limpio.strip()) < 10:
                return False, 0.0
            
            # Truncar texto (modelo RoBERTa tiene límite de 512 tokens)
            texto_truncado = texto_limpio[:400]  # Reducido para seguridad
            
            resultado = self.classifier(texto_truncado)[0]
            es_odio = resultado['label'] in ['hateful', 'HATE', 'offensive']
            confianza = resultado['score']
            
            return es_odio and confianza > umbral, confianza
            
        except Exception as e:
            logger.error(f"[ERROR] Error en analisis: {e}", exc_info=True)
            return False, 0.0

# Instancia global
_detector = None

def detectar_contenido_odio(texto, umbral=0.7):
    """Función wrapper para usar en la aplicación"""
    global _detector
    if _detector is None:
        from config.settings import MODELO_DETECCION
        _detector = DetectorOdio(modelo=MODELO_DETECCION)
    return _detector.analizar(texto, umbral)