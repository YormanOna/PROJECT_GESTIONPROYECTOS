# Sistema de Detección de Lenguaje de Odio en Pantalla

Aplicación que detecta automáticamente lenguaje de odio en pantalla usando OCR e IA.

## 🚀 Instalación y Ejecución

### 1. Clonar repositorio
```bash
git clone https://github.com/tu-usuario/PROJECT_GESTIONPROYECTOS.git
cd PROJECT_GESTIONPROYECTOS
```

### 2. Crear entorno virtual
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Instalar dependencias
```bash
cd app
pip install -r requirements.txt
```

### 4. Ejecutar programa
```bash
python main.py
```

### 5. Detener programa
```
Ctrl + C
```

## ⚙️ Configuración (Opcional)

### `config/settings.py`
```python
INTERVALO_MONITOREO = 3      # Segundos entre capturas
UMBRAL_CONFIANZA = 0.65      # Umbral de detección
GUARDAR_CAPTURAS = True      # Guardar evidencias
```

### `config/palabras_odio.txt`
Agrega palabras ofensivas personalizadas (una por línea).