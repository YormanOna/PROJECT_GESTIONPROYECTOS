import time
import threading
from queue import Queue, Empty
from concurrent.futures import ThreadPoolExecutor, TimeoutError
import logging
from datetime import datetime

from captura.screen_capture import capturar_pantalla, guardar_captura
from analisis.hate_detector import detectar_contenido_odio
from interfaz.notifications import mostrar_alerta
from config.settings import INTERVALO_MONITOREO, MOTOR_OCR, GUARDAR_CAPTURAS

# Configurar logging con soporte UTF-8 para Windows
import sys
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('monitor.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
# Configurar stdout para UTF-8
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

logger = logging.getLogger(__name__)

# Importar el OCR según configuración
if MOTOR_OCR == 'easyocr':
    from ocr.text_extractor_fast import extraer_texto_rapido as extraer_texto
    logger.info("[CONFIG] Usando EasyOCR (rápido)")
else:
    from ocr.text_extractor import extraer_texto
    logger.info("[CONFIG] Usando TrOCR (lento pero preciso)")

class MonitorPantalla:
    def __init__(self, intervalo=INTERVALO_MONITOREO):
        self.intervalo = intervalo
        self.ejecutando = False
        self.procesando = False
        self.executor = ThreadPoolExecutor(max_workers=2)
        self.ultimo_texto = ""
        self.cache_deteccion = {}
        
    def _procesar_captura(self):
        """Procesa una captura de forma asíncrona con timeout"""
        try:
            # Capturar pantalla SIN timeout (es rápido)
            screenshot = capturar_pantalla()
            
            if screenshot is None:
                logger.warning("Captura de pantalla falló")
                return
            
            # Extraer texto con timeout LARGO
            future_texto = self.executor.submit(extraer_texto, screenshot)
            texto = future_texto.result(timeout=60.0)  # 1 minuto para OCR
            
            if not texto or len(texto.strip()) < 10:
                return
            
            # Evitar procesar el mismo texto repetidamente
            if texto == self.ultimo_texto:
                return
            
            self.ultimo_texto = texto
            logger.info(f"[TEXTO] Detectado: {texto[:100]}...")
            
            # Verificar caché
            texto_hash = hash(texto)
            if texto_hash in self.cache_deteccion:
                es_odio, confianza = self.cache_deteccion[texto_hash]
                logger.info("[CACHE] Resultado obtenido de cache")
            else:
                # Analizar contenido con timeout
                future_analisis = self.executor.submit(detectar_contenido_odio, texto)
                es_odio, confianza = future_analisis.result(timeout=15.0)
                
                # Guardar en caché (máximo 100 entradas)
                if len(self.cache_deteccion) > 100:
                    self.cache_deteccion.clear()
                self.cache_deteccion[texto_hash] = (es_odio, confianza)
            
            if es_odio:
                logger.warning(f"[ALERTA] Contenido de odio detectado (confianza: {confianza:.2%})")
                
                # Guardar captura si está habilitado
                if GUARDAR_CAPTURAS:
                    ruta_guardada = guardar_captura(screenshot)
                    if ruta_guardada:
                        logger.info(f"[SAVE] Evidencia guardada en: {ruta_guardada}")
                
                mensaje = (
                    f"Se ha detectado posible lenguaje de odio en pantalla.\n\n"
                    f"Confianza: {confianza:.2%}\n\n"
                    f"Por favor, mantén un ambiente respetuoso."
                )
                # Alerta no bloquea el proceso principal (incluye sonido y mensaje motivacional)
                mostrar_alerta(mensaje)
                
        except TimeoutError as e:
            logger.error(f"[TIMEOUT] Error en procesamiento: {e}")
        except Exception as e:
            logger.error(f"[ERROR] Error en procesamiento: {e}", exc_info=True)
        finally:
            self.procesando = False
    
    def iniciar(self):
        """Inicia el monitoreo en modo no bloqueante"""
        self.ejecutando = True
        logger.info("[INICIO] Monitor iniciado...")
        logger.info(f"[CONFIG] Intervalo de monitoreo: {self.intervalo} segundos")
        
        # Pre-cargar modelos en background
        logger.info("[CARGA] Pre-cargando modelos...")
        threading.Thread(target=self._precargar_modelos, daemon=True).start()
        
        while self.ejecutando:
            try:
                # Solo iniciar nuevo procesamiento si no hay uno en curso
                if not self.procesando:
                    self.procesando = True
                    # Procesar en thread separado para no bloquear
                    threading.Thread(
                        target=self._procesar_captura,
                        daemon=True
                    ).start()
                else:
                    logger.debug("[SKIP] Procesamiento anterior aun en curso, saltando...")
                
                # Esperar intervalo
                time.sleep(self.intervalo)
                
            except KeyboardInterrupt:
                logger.info("\n[STOP] Deteniendo monitor...")
                break
            except Exception as e:
                logger.error(f"[ERROR] Error en loop principal: {e}", exc_info=True)
                time.sleep(self.intervalo)
        
        self.detener()
    
    def _precargar_modelos(self):
        """Pre-carga los modelos pesados al inicio"""
        try:
            from ocr.text_extractor import _extractor
            from analisis.hate_detector import _detector
            logger.info("[OK] Modelos pre-cargados exitosamente")
        except Exception as e:
            logger.error(f"[ERROR] Error pre-cargando modelos: {e}")
    
    def detener(self):
        """Detiene el monitoreo y libera recursos"""
        self.ejecutando = False
        logger.info("[CLOSE] Cerrando executor...")
        self.executor.shutdown(wait=False)
        logger.info("[OK] Monitor detenido correctamente")

if __name__ == "__main__":
    monitor = MonitorPantalla()
    
    try:
        monitor.iniciar()
    except KeyboardInterrupt:
        logger.info("\n[STOP] Interrupcion detectada...")
        monitor.detener()