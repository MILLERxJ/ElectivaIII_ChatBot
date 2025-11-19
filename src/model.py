"""
src/model.py
Modelo BERT para clasificación de texto
"""

import torch
import torch.nn as nn
from transformers import BertModel
from typing import Dict
import logging

logger = logging.getLogger(__name__)


class BERTClassifier(nn.Module):
    """
    Clasificador basado en BERT para categorización de preguntas

    Arquitectura:
    1. BERT base (768 dimensiones)
    2. Dropout (regularización)
    3. Capa lineal (clasificación)
    """

    def __init__(
        self,
        bert_model_name: str,
        num_classes: int,
        dropout: float = 0.3,
        freeze_bert: bool = False
    ):
        """
        Args:
            bert_model_name: Nombre del modelo BERT preentrenado
            num_classes: Número de categorías a clasificar
            dropout: Probabilidad de dropout (regularización)
            freeze_bert: Si True, congela los pesos de BERT
        """
        super(BERTClassifier, self).__init__()

        self.num_classes = num_classes
        self.bert_model_name = bert_model_name

        # Cargar modelo BERT preentrenado
        logger.info(f"Cargando modelo BERT: {bert_model_name}")
        self.bert = BertModel.from_pretrained(bert_model_name)

        # Congelar BERT si se requiere (útil para fine-tuning rápido)
        if freeze_bert:
            logger.info("⚠️  Congelando capas de BERT")
            for param in self.bert.parameters():
                param.requires_grad = False

        # Capas de clasificación
        self.dropout = nn.Dropout(dropout)
        self.classifier = nn.Linear(self.bert.config.hidden_size, num_classes)

        logger.info(f"✅ Modelo creado: {num_classes} categorías")
        logger.info(f"   Hidden size: {self.bert.config.hidden_size}")
        logger.info(f"   Dropout: {dropout}")

    def forward(
        self,
        input_ids: torch.Tensor,
        attention_mask: torch.Tensor
    ) -> torch.Tensor:
        """
        Forward pass del modelo

        Args:
            input_ids: IDs de tokens [batch_size, seq_len]
            attention_mask: Máscara de atención [batch_size, seq_len]

        Returns:
            logits: Puntuaciones de clasificación [batch_size, num_classes]
        """
        # Pasar por BERT
        outputs = self.bert(
            input_ids=input_ids,
            attention_mask=attention_mask
        )

        # Usar el token [CLS] (primera posición)
        pooled_output = outputs.pooler_output  # [batch_size, hidden_size]

        # Aplicar dropout
        pooled_output = self.dropout(pooled_output)

        # Clasificar
        logits = self.classifier(pooled_output)  # [batch_size, num_classes]

        return logits

    def predict(
        self,
        input_ids: torch.Tensor,
        attention_mask: torch.Tensor
    ) -> Dict[str, torch.Tensor]:
        """
        Predicción con probabilidades

        Returns:
            Dict con 'logits', 'probabilities' y 'predictions'
        """
        self.eval()
        with torch.no_grad():
            logits = self.forward(input_ids, attention_mask)
            probabilities = torch.softmax(logits, dim=1)
            predictions = torch.argmax(probabilities, dim=1)

        return {
            'logits': logits,
            'probabilities': probabilities,
            'predictions': predictions
        }

    def get_num_params(self) -> Dict[str, int]:
        """Retorna número de parámetros del modelo"""
        total = sum(p.numel() for p in self.parameters())
        trainable = sum(p.numel() for p in self.parameters() if p.requires_grad)
        frozen = total - trainable

        return {
            'total': total,
            'trainable': trainable,
            'frozen': frozen
        }


def create_model(num_classes: int) -> BERTClassifier:
    """
    Factory function para crear el modelo usando config.py

    Args:
        num_classes: Número de categorías

    Returns:
        Modelo BERT inicializado
    """
    import config as cfg

    model = BERTClassifier(
        bert_model_name=cfg.MODEL_NAME,
        num_classes=num_classes,
        dropout=0.3,
        freeze_bert=False
    )

    # Mover a dispositivo
    device = torch.device(cfg.DEVICE)
    model = model.to(device)

    # Mostrar info del modelo
    params = model.get_num_params()
    logger.info("="*60)
    logger.info("📊 INFORMACIÓN DEL MODELO")
    logger.info("="*60)
    logger.info(f"Total de parámetros: {params['total']:,}")
    logger.info(f"Parámetros entrenables: {params['trainable']:,}")
    logger.info(f"Parámetros congelados: {params['frozen']:,}")
    logger.info(f"Dispositivo: {device}")
    logger.info("="*60)

    return model


# Script de prueba
if __name__ == "__main__":
    import sys
    sys.path.append('.')

    import config as cfg

    # Configurar logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(message)s'
    )

    print("="*60)
    print("🤖 PROBANDO MODELO BERT")
    print("="*60)

    # Mostrar configuración
    print(f"✅ Configuración cargada")
    print(f"   Dispositivo: {cfg.DEVICE}")
    print(f"   Modelo: {cfg.MODEL_NAME}")

    # Crear modelo
    num_classes = len(cfg.CATEGORIES)  # 5 categorías
    print(f"   Categorías: {num_classes}")

    model = create_model(num_classes)

    # Crear datos de ejemplo
    batch_size = 4
    seq_length = cfg.MAX_LENGTH
    device = torch.device(cfg.DEVICE)

    input_ids = torch.randint(0, 1000, (batch_size, seq_length)).to(device)
    attention_mask = torch.ones(batch_size, seq_length).to(device)

    print(f"\n📥 Input shape: {input_ids.shape}")

    # Forward pass
    model.eval()
    with torch.no_grad():
        logits = model(input_ids, attention_mask)

    print(f"📤 Output shape: {logits.shape}")
    print(f"✅ Expected shape: ({batch_size}, {num_classes})")

    # Predicción
    results = model.predict(input_ids, attention_mask)
    print(f"\n🎯 Predicciones: {results['predictions']}")
    print(f"📊 Probabilidades shape: {results['probabilities'].shape}")

    # Mostrar probabilidades del primer ejemplo
    print(f"\n📈 Probabilidades del primer ejemplo:")
    for i, (cat, prob) in enumerate(zip(cfg.CATEGORIES, results['probabilities'][0])):
        print(f"   {cat:12s}: {prob.item():.4f}")

    print("\n✅ ¡Modelo probado exitosamente!")
    print("="*60)