"""
src/utils.py
Funciones de utilidad para el proyecto
"""

import yaml
import logging
from pathlib import Path
from typing import Dict, Any

logger = logging.getLogger(__name__)


def load_config(config_path: str = "config/config.yaml") -> Dict[str, Any]:
    """
    Carga la configuración desde el archivo YAML

    Args:
        config_path: Ruta al archivo de configuración

    Returns:
        Diccionario con la configuración
    """
    config_file = Path(config_path)

    if not config_file.exists():
        raise FileNotFoundError(f"Archivo de configuración no encontrado: {config_path}")

    with open(config_file, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)

    logger.info(f"✅ Configuración cargada desde: {config_path}")
    return config


def setup_logging(log_level: str = "INFO") -> None:
    """
    Configura el sistema de logging

    Args:
        log_level: Nivel de logging (DEBUG, INFO, WARNING, ERROR)
    """
    numeric_level = getattr(logging, log_level.upper(), logging.INFO)

    logging.basicConfig(
        level=numeric_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )


def get_device(device_name: str = "auto"):
    """
    Obtiene el dispositivo apropiado (CPU/CUDA)

    Args:
        device_name: "cpu", "cuda", o "auto"

    Returns:
        torch.device
    """
    import torch

    if device_name == "auto":
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    else:
        device = torch.device(device_name)

    logger.info(f"💻 Dispositivo seleccionado: {device}")
    return device


def save_model(model, path: str) -> None:
    """
    Guarda el modelo

    Args:
        model: Modelo de PyTorch
        path: Ruta donde guardar
    """
    import torch
    from pathlib import Path

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    torch.save(model.state_dict(), path)
    logger.info(f"💾 Modelo guardado en: {path}")


def load_model(model, path: str):
    """
    Carga los pesos del modelo

    Args:
        model: Instancia del modelo
        path: Ruta del archivo de pesos

    Returns:
        Modelo con pesos cargados
    """
    import torch
    from pathlib import Path

    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(f"Archivo de modelo no encontrado: {path}")

    model.load_state_dict(torch.load(path, map_location='cpu'))
    logger.info(f"📂 Modelo cargado desde: {path}")

    return model


def format_time(seconds: float) -> str:
    """
    Formatea segundos a formato legible

    Args:
        seconds: Tiempo en segundos

    Returns:
        String formateado (ej: "2h 15m 30s")
    """
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)

    if hours > 0:
        return f"{hours}h {minutes}m {secs}s"
    elif minutes > 0:
        return f"{minutes}m {secs}s"
    else:
        return f"{secs}s"


def count_parameters(model) -> Dict[str, int]:
    """
    Cuenta los parámetros del modelo

    Args:
        model: Modelo de PyTorch

    Returns:
        Diccionario con totales
    """
    total = sum(p.numel() for p in model.parameters())
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)

    return {
        'total': total,
        'trainable': trainable,
        'frozen': total - trainable
    }


# Test
if __name__ == "__main__":
    print("="*60)
    print("🧪 PROBANDO FUNCIONES DE UTILIDAD")
    print("="*60)

    # Test 1: Cargar configuración
    try:
        config = load_config()
        print(f"✅ Configuración cargada")
        print(f"   Modelo: {config['model']['bert_model']}")
    except Exception as e:
        print(f"❌ Error: {e}")

    # Test 2: Formato de tiempo
    print(f"\n⏱️  Formato de tiempo:")
    print(f"   3661 segundos = {format_time(3661)}")
    print(f"   125 segundos = {format_time(125)}")
    print(f"   45 segundos = {format_time(45)}")

    print("\n✅ Tests completados")
    print("="*60)