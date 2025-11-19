"""
src/trainer.py
Sistema de entrenamiento para el modelo BERT
"""

import torch
import torch.nn as nn
from torch.optim import AdamW
from torch.utils.data import DataLoader
import pickle
from pathlib import Path
from tqdm import tqdm
import logging
from typing import Dict, Tuple
import time

logger = logging.getLogger(__name__)


class Trainer:
    """
    Entrenador para el modelo BERT de clasificación
    """

    def __init__(
        self,
        model: nn.Module,
        train_loader: DataLoader,
        test_loader: DataLoader,
        device: torch.device,
        learning_rate: float = 2e-5,
        epochs: int = 3
    ):
        """
        Args:
            model: Modelo a entrenar
            train_loader: DataLoader de entrenamiento
            test_loader: DataLoader de prueba
            device: Dispositivo (CPU/GPU)
            learning_rate: Tasa de aprendizaje
            epochs: Número de épocas
        """
        self.model = model
        self.train_loader = train_loader
        self.test_loader = test_loader
        self.device = device
        self.epochs = epochs

        # Optimizador y función de pérdida
        self.optimizer = AdamW(model.parameters(), lr=learning_rate)
        self.criterion = nn.CrossEntropyLoss()

        # Métricas
        self.train_losses = []
        self.train_accuracies = []
        self.test_losses = []
        self.test_accuracies = []

        # Mejor modelo
        self.best_test_accuracy = 0.0
        self.best_model_state = None

        logger.info(f"✅ Trainer inicializado")
        logger.info(f"   Optimizador: AdamW (lr={learning_rate})")
        logger.info(f"   Épocas: {epochs}")
        logger.info(f"   Dispositivo: {device}")

    def train_epoch(self) -> Tuple[float, float]:
        """
        Entrena una época

        Returns:
            (loss promedio, accuracy)
        """
        self.model.train()
        total_loss = 0
        correct = 0
        total = 0

        # Barra de progreso
        pbar = tqdm(self.train_loader, desc="Entrenando", leave=False)

        for batch in pbar:
            # Mover datos al dispositivo
            input_ids = batch['input_ids'].to(self.device)
            attention_mask = batch['attention_mask'].to(self.device)
            labels = batch['labels'].to(self.device)

            # Forward pass
            self.optimizer.zero_grad()
            outputs = self.model(input_ids, attention_mask)
            loss = self.criterion(outputs, labels)

            # Backward pass
            loss.backward()
            self.optimizer.step()

            # Métricas
            total_loss += loss.item()
            predictions = torch.argmax(outputs, dim=1)
            correct += (predictions == labels).sum().item()
            total += labels.size(0)

            # Actualizar barra
            current_acc = 100 * correct / total
            pbar.set_postfix({
                'loss': f'{loss.item():.4f}',
                'acc': f'{current_acc:.2f}%'
            })

        avg_loss = total_loss / len(self.train_loader)
        accuracy = 100 * correct / total

        return avg_loss, accuracy

    def evaluate(self) -> Tuple[float, float]:
        """
        Evalúa el modelo en el conjunto de prueba

        Returns:
            (loss promedio, accuracy)
        """
        self.model.eval()
        total_loss = 0
        correct = 0
        total = 0

        with torch.no_grad():
            for batch in self.test_loader:
                input_ids = batch['input_ids'].to(self.device)
                attention_mask = batch['attention_mask'].to(self.device)
                labels = batch['labels'].to(self.device)

                # Forward pass
                outputs = self.model(input_ids, attention_mask)
                loss = self.criterion(outputs, labels)

                # Métricas
                total_loss += loss.item()
                predictions = torch.argmax(outputs, dim=1)
                correct += (predictions == labels).sum().item()
                total += labels.size(0)

        avg_loss = total_loss / len(self.test_loader)
        accuracy = 100 * correct / total

        return avg_loss, accuracy

    def train(self) -> Dict:
        """
        Ejecuta el entrenamiento completo

        Returns:
            Diccionario con métricas finales
        """
        logger.info("="*60)
        logger.info("🚀 INICIANDO ENTRENAMIENTO")
        logger.info("="*60)

        start_time = time.time()

        for epoch in range(self.epochs):
            epoch_start = time.time()

            print(f"\n{'='*60}")
            print(f"📚 Época {epoch + 1}/{self.epochs}")
            print(f"{'='*60}")

            # Entrenar
            train_loss, train_acc = self.train_epoch()
            self.train_losses.append(train_loss)
            self.train_accuracies.append(train_acc)

            # Evaluar
            test_loss, test_acc = self.evaluate()
            self.test_losses.append(test_loss)
            self.test_accuracies.append(test_acc)

            epoch_time = time.time() - epoch_start

            # Mostrar resultados
            print(f"\n📊 Resultados Época {epoch + 1}:")
            print(f"   Train Loss: {train_loss:.4f} | Train Acc: {train_acc:.2f}%")
            print(f"   Test Loss:  {test_loss:.4f} | Test Acc:  {test_acc:.2f}%")
            print(f"   Tiempo: {epoch_time:.2f}s")

            # Guardar mejor modelo
            if test_acc > self.best_test_accuracy:
                self.best_test_accuracy = test_acc
                self.best_model_state = self.model.state_dict().copy()
                print(f"   ⭐ ¡Nuevo mejor modelo! (Test Acc: {test_acc:.2f}%)")

        total_time = time.time() - start_time

        # Cargar mejor modelo
        if self.best_model_state is not None:
            self.model.load_state_dict(self.best_model_state)

        print(f"\n{'='*60}")
        print(f"✅ ENTRENAMIENTO COMPLETADO")
        print(f"{'='*60}")
        print(f"⏱️  Tiempo total: {total_time:.2f}s ({total_time/60:.2f} min)")
        print(f"⭐ Mejor Test Accuracy: {self.best_test_accuracy:.2f}%")
        print(f"{'='*60}")

        return {
            'train_losses': self.train_losses,
            'train_accuracies': self.train_accuracies,
            'test_losses': self.test_losses,
            'test_accuracies': self.test_accuracies,
            'best_test_accuracy': self.best_test_accuracy,
            'total_time': total_time
        }

    def save_model(self, path: str):
        """Guarda el modelo entrenado"""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        torch.save({
            'model_state_dict': self.model.state_dict(),
            'best_test_accuracy': self.best_test_accuracy,
            'train_losses': self.train_losses,
            'train_accuracies': self.train_accuracies,
            'test_losses': self.test_losses,
            'test_accuracies': self.test_accuracies
        }, path)

        logger.info(f"💾 Modelo guardado en: {path}")


# Script principal de entrenamiento
if __name__ == "__main__":
    import sys
    sys.path.append('.')

    import config as cfg
    from src.model import create_model
    from src.data_processing import FAQDataset  # Importar para pickle

    # Configurar logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(message)s'
    )

    print("="*60)
    print("🏋️‍♂️ ENTRENAMIENTO DEL MODELO BERT")
    print("="*60)

    # Cargar datos procesados
    print("\n📂 Cargando datos procesados...")
    processed_dir = Path(cfg.DATA_PROCESSED_DIR)

    with open(processed_dir / 'train_data.pkl', 'rb') as f:
        train_loader = pickle.load(f)

    with open(processed_dir / 'test_data.pkl', 'rb') as f:
        test_loader = pickle.load(f)

    with open(processed_dir / 'category_mappings.pkl', 'rb') as f:
        mappings = pickle.load(f)

    print(f"✅ Datos cargados")
    print(f"   Train batches: {len(train_loader)}")
    print(f"   Test batches: {len(test_loader)}")
    print(f"   Categorías: {len(mappings['id_to_category'])}")

    # Crear modelo
    print("\n🤖 Creando modelo...")
    num_classes = len(mappings['id_to_category'])
    model = create_model(num_classes)

    # Crear trainer
    device = torch.device(cfg.DEVICE)
    trainer = Trainer(
        model=model,
        train_loader=train_loader,
        test_loader=test_loader,
        device=device,
        learning_rate=cfg.LEARNING_RATE,
        epochs=cfg.EPOCHS
    )

    # Entrenar
    results = trainer.train()

    # Guardar modelo
    model_path = Path(cfg.MODEL_DIR) / 'best_model.pt'
    trainer.save_model(model_path)

    print(f"\n✅ Modelo guardado en: {model_path}")
    print("🎉 ¡Entrenamiento completado exitosamente!")