"""
Configuración del proyecto Chatbot Medellín
"""
import os
import torch
from pathlib import Path

# Rutas del proyecto (arreglado)
BASE_DIR = Path(__file__).parent.absolute()  # Raíz del proyecto
DATA_DIR = BASE_DIR / 'data'
DATA_RAW_DIR = DATA_DIR / 'raw'
DATA_PROCESSED_DIR = DATA_DIR / 'processed'
MODEL_DIR = BASE_DIR / 'models'
MODEL_BERT_DIR = MODEL_DIR / 'bert'
MODEL_CHECKPOINTS_DIR = MODEL_DIR / 'checkpoints'
LOG_DIR = BASE_DIR / 'logs'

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

# Crear directorios si no existen
for directory in [DATA_RAW_DIR, DATA_PROCESSED_DIR, MODEL_DIR,
                  MODEL_BERT_DIR, MODEL_CHECKPOINTS_DIR, LOG_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Debug: mostrar rutas
if __name__ == "__main__":
    print("="*60)
    print("📂 RUTAS DEL PROYECTO")
    print("="*60)
    print(f"BASE_DIR: {BASE_DIR}")
    print(f"DATA_DIR: {DATA_DIR}")
    print(f"DATA_RAW_DIR: {DATA_RAW_DIR}")
    print(f"DATA_PROCESSED_DIR: {DATA_PROCESSED_DIR}")
    print(f"MODEL_DIR: {MODEL_DIR}")
    print("="*60)
    print(f"\n✅ Configuración cargada")
    print(f"   Dispositivo: {DEVICE}")
    print(f"   Modelo: {MODEL_NAME}")
else:
    print(f"✅ Configuración cargada")
    print(f"   Dispositivo: {DEVICE}")
    print(f"   Modelo: {MODEL_NAME}")