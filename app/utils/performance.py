"""
Utilidades para optimización de rendimiento y monitoreo
"""

import time
import psutil
import logging
from functools import wraps
from datetime import datetime

logger = logging.getLogger(__name__)

def medir_tiempo(func):
    """Decorador para medir tiempo de ejecución de funciones"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        inicio = time.time()
        resultado = func(*args, **kwargs)
        duracion = time.time() - inicio
        logger.debug(f"⏱️ {func.__name__} ejecutado en {duracion:.2f}s")
        return resultado
    return wrapper

def obtener_uso_memoria():
    """Obtiene el uso de memoria del proceso actual"""
    proceso = psutil.Process()
    memoria_mb = proceso.memory_info().rss / 1024 / 1024
    return memoria_mb

def obtener_uso_cpu():
    """Obtiene el uso de CPU del proceso actual"""
    proceso = psutil.Process()
    return proceso.cpu_percent(interval=0.1)

def log_recursos():
    """Registra el uso actual de recursos"""
    memoria = obtener_uso_memoria()
    cpu = obtener_uso_cpu()
    logger.info(f"📊 Recursos - Memoria: {memoria:.1f}MB, CPU: {cpu:.1f}%")
    return {"memoria_mb": memoria, "cpu_percent": cpu}

class MonitorRendimiento:
    """Clase para monitorear el rendimiento del sistema durante la ejecución"""
    
    def __init__(self):
        self.inicio = None
        self.metricas = []
    
    def iniciar(self):
        """Inicia el monitoreo"""
        self.inicio = time.time()
        logger.info("🎯 Monitoreo de rendimiento iniciado")
    
    def registrar(self, evento, detalles=None):
        """Registra un evento con timestamp"""
        if self.inicio is None:
            self.iniciar()
        
        timestamp = time.time() - self.inicio
        metrica = {
            "timestamp": timestamp,
            "evento": evento,
            "detalles": detalles or {},
            "recursos": log_recursos()
        }
        self.metricas.append(metrica)
    
    def obtener_resumen(self):
        """Obtiene un resumen de las métricas"""
        if not self.metricas:
            return "No hay métricas registradas"
        
        duracion_total = self.metricas[-1]["timestamp"]
        memoria_promedio = sum(m["recursos"]["memoria_mb"] for m in self.metricas) / len(self.metricas)
        cpu_promedio = sum(m["recursos"]["cpu_percent"] for m in self.metricas) / len(self.metricas)
        
        return {
            "duracion_total": duracion_total,
            "eventos_totales": len(self.metricas),
            "memoria_promedio_mb": memoria_promedio,
            "cpu_promedio_percent": cpu_promedio
        }
    
    def limpiar(self):
        """Limpia las métricas almacenadas"""
        self.metricas.clear()
        self.inicio = None
