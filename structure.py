"""
Script para crear la estructura completa del proyecto Chatbot Medellín
"""
import os

# Estructura de carpetas del proyecto
folders = [
    'data/raw',
    'data/processed',
    'models/bert',
    'models/checkpoints',
    'notebooks',
    'src',
    'api',
    'tests',
    'logs',
    'config'
]

# Archivos __init__.py necesarios
init_files = [
    'src/__init__.py',
    'api/__init__.py',
    'tests/__init__.py'
]

print("=" * 60)
print("🏗️  CREANDO ESTRUCTURA DEL PROYECTO")
print("=" * 60)

# Crear carpetas
print("\n📁 Creando carpetas...")
for folder in folders:
    os.makedirs(folder, exist_ok=True)
    print(f"   ✅ {folder}/")

# Crear archivos __init__.py
print("\n📄 Creando archivos __init__.py...")
for init_file in init_files:
    with open(init_file, 'w') as f:
        f.write('# Este archivo hace que Python reconozca esta carpeta como un módulo\n')
    print(f"   ✅ {init_file}")

# Crear archivo de configuración
print("\n⚙️  Creando archivo de configuración...")
config_content = '''"""
Configuración del proyecto Chatbot Medellín
"""
import os
import torch

# Rutas del proyecto
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
DATA_RAW_DIR = os.path.join(DATA_DIR, 'raw')
DATA_PROCESSED_DIR = os.path.join(DATA_DIR, 'processed')
MODEL_DIR = os.path.join(BASE_DIR, 'models')
MODEL_BERT_DIR = os.path.join(MODEL_DIR, 'bert')
MODEL_CHECKPOINTS_DIR = os.path.join(MODEL_DIR, 'checkpoints')
LOG_DIR = os.path.join(BASE_DIR, 'logs')

# Configuración del modelo BERT
MODEL_NAME = 'dccuchile/bert-base-spanish-wwm-uncased'  # BETO (BERT en español)
MAX_LENGTH = 128  # Longitud máxima de secuencias
BATCH_SIZE = 16
EPOCHS = 3
LEARNING_RATE = 2e-5

# Configuración de entrenamiento
TRAIN_TEST_SPLIT = 0.2
VALIDATION_SPLIT = 0.1
RANDOM_SEED = 42

# Dispositivo (GPU o CPU)
DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'

# Categorías del chatbot
CATEGORIES = [
    'movilidad',
    'seguridad',
    'educacion',
    'tramites',
    'servicios'
]

print(f"✅ Configuración cargada")
print(f"   Dispositivo: {DEVICE}")
print(f"   Modelo: {MODEL_NAME}")
'''

with open('config.py', 'w', encoding='utf-8') as f:
    f.write(config_content)
print("   ✅ config/config.py")

# Crear README.md
print("\n📝 Creando README.md...")
readme_content = '''# 🤖 Chatbot Inteligente para Medellín

Chatbot basado en Deep Learning y BERT para atención ciudadana en Medellín.

## 📋 Descripción

Sistema de PLN que responde preguntas frecuentes sobre:
- 🚇 Movilidad
- 🛡️ Seguridad  
- 📚 Educación
- 📄 Trámites institucionales
- 🔧 Servicios públicos

## 🛠️ Tecnologías

- **BERT** (BETO - BERT en español)
- **PyTorch** / **TensorFlow**
- **Transformers** (Hugging Face)
- **FastAPI** / **Flask**
- **Scikit-learn**

## 📁 Estructura del Proyecto

```
PythonProject/
├── data/               # Datasets
├── models/             # Modelos entrenados
├── src/                # Código fuente
├── api/                # API REST
├── tests/              # Tests
├── config/             # Configuración
└── logs/               # Logs de entrenamiento
```

## 🚀 Instalación

```bash
pip install -r requirements.txt
```

## 👨‍💻 Autor

Proyecto académico - Deep Learning
'''

with open('README.md', 'w', encoding='utf-8') as f:
    f.write(readme_content)
print("   ✅ README.md")

# Crear .gitignore
print("\n🚫 Creando .gitignore...")
gitignore_content = '''# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/

# Jupyter Notebook
.ipynb_checkpoints

# Modelos y datos grandes
models/bert/*
!models/bert/.gitkeep
*.h5
*.pkl
*.joblib

# Logs
logs/*.log
*.log

# IDE
.vscode/
.idea/
*.swp
*.swo

# Sistema operativo
.DS_Store
Thumbs.db

# Datos sensibles
*.env
.env
'''

with open('.gitignore', 'w', encoding='utf-8') as f:
    f.write(gitignore_content)
print("   ✅ .gitignore")

# Crear archivos .gitkeep para mantener carpetas vacías en git
print("\n📌 Creando archivos .gitkeep...")
gitkeep_dirs = ['models/bert', 'logs', 'data/raw', 'data/processed']
for directory in gitkeep_dirs:
    gitkeep_path = os.path.join(directory, '.gitkeep')
    with open(gitkeep_path, 'w') as f:
        f.write('')
    print(f"   ✅ {gitkeep_path}")

print("\n" + "=" * 60)
print("✅ ESTRUCTURA DEL PROYECTO CREADA EXITOSAMENTE")
print("=" * 60)

print("\n📂 Estructura creada:")
print("""
PythonProject/
├── data/
│   ├── raw/                    ← Aquí va faq_medellin.json
│   └── processed/
├── models/
│   ├── bert/
│   └── checkpoints/
├── src/                        ← Código Python del proyecto
├── api/                        ← API REST
├── config/
│   └── config.py              ← Configuración del proyecto
├── tests/
├── logs/
├── README.md
├── .gitignore
└── requirements.txt           ← Por crear con: pip freeze > requirements.txt
""")

print("\n🎯 PRÓXIMOS PASOS:")
print("   1. Ejecutar: pip freeze > requirements.txt")
print("   2. Copiar faq_medellin.json a data/raw/")
print("   3. Crear scripts de preprocesamiento en src/")
print("   4. ¡Empezar a codear! 🚀")