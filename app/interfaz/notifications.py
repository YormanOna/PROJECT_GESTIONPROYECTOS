import tkinter as tk
from tkinter import messagebox
import threading
import winsound
import random

# Mensajes motivacionales
MENSAJES_MOTIVACIONALES = [
    "Recuerda: Las palabras tienen poder. Elige las que construyen, no las que destruyen.",
    "La gentileza es gratis. Espárcela por todas partes.",
    "Sé el cambio que quieres ver en el mundo. Empieza con tus palabras.",
    "El respeto mutuo es la base de una comunidad saludable.",
    "Tus palabras pueden levantar o derribar. Elige sabiamente.",
    "La empatía nos hace más fuertes. Practica la comprensión.",
    "Un ambiente positivo empieza con cada uno de nosotros.",
]

def reproducir_alerta():
    """Reproduce un sonido de alerta destacado"""
    try:
        # Secuencia de beeps más llamativa
        # Alerta de emergencia (3 tonos ascendentes rápidos + pausa + repetición)
        for _ in range(2):  # Repetir 2 veces
            winsound.Beep(600, 150)   # Tono bajo
            winsound.Beep(800, 150)   # Tono medio
            winsound.Beep(1200, 200)  # Tono alto (más largo)
            if _ == 0:  # Pausa solo después de la primera secuencia
                import time
                time.sleep(0.1)
    except:
        # Fallback: sonido del sistema repetido
        for _ in range(3):
            winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)

def mostrar_alerta(mensaje, titulo="⚠️ Advertencia de Contenido"):
    """Muestra una ventana modal con el mensaje y reproduce sonido"""
    def _mostrar():
        # Reproducir sonido primero
        reproducir_alerta()
        
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True)  # Mantener al frente
        
        # Agregar mensaje motivacional
        mensaje_motivacional = random.choice(MENSAJES_MOTIVACIONALES)
        mensaje_completo = f"{mensaje}\n\n💡 {mensaje_motivacional}"
        
        messagebox.showwarning(titulo, mensaje_completo)
        root.destroy()
    
    # Ejecutar en thread separado para no bloquear
    thread = threading.Thread(target=_mostrar, daemon=True)
    thread.start()

def mostrar_alerta_personalizada(titulo, mensaje, tipo="warning"):
    """
    Versión más personalizable
    tipo: 'info', 'warning', 'error'
    """
    def _mostrar():
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        
        if tipo == "info":
            messagebox.showinfo(titulo, mensaje)
        elif tipo == "warning":
            messagebox.showwarning(titulo, mensaje)
        elif tipo == "error":
            messagebox.showerror(titulo, mensaje)
        
        root.destroy()
    
    thread = threading.Thread(target=_mostrar, daemon=True)
    thread.start()