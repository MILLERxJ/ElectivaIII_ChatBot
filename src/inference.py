"""
src/inference.py
Sistema de inferencia para clasificación de preguntas
"""

import torch
import pickle
from pathlib import Path
from transformers import BertTokenizer
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)


class ChatbotInference:
    """
    Sistema de inferencia para el chatbot
    """

    def __init__(
            self,
            model,
            tokenizer,
            category_mappings: Dict,
            device: torch.device,
            confidence_threshold: float = 0.5
    ):
        """
        Args:
            model: Modelo BERT entrenado
            tokenizer: Tokenizador BERT
            category_mappings: Mapeo de categorías (id_to_category)
            device: Dispositivo (CPU/GPU)
            confidence_threshold: Umbral de confianza mínimo
        """
        self.model = model
        self.tokenizer = tokenizer
        self.id_to_category = category_mappings['id_to_category']
        self.device = device
        self.confidence_threshold = confidence_threshold

        self.model.eval()

        logger.info("✅ Sistema de inferencia inicializado")
        logger.info(f"   Categorías: {len(self.id_to_category)}")
        logger.info(f"   Umbral de confianza: {confidence_threshold}")

    def preprocess_text(self, text: str, max_length: int = 128) -> Dict:
        """
        Preprocesa el texto para el modelo

        Args:
            text: Pregunta del usuario
            max_length: Longitud máxima

        Returns:
            Diccionario con input_ids y attention_mask
        """
        encoding = self.tokenizer.encode_plus(
            text,
            add_special_tokens=True,
            max_length=max_length,
            padding='max_length',
            truncation=True,
            return_attention_mask=True,
            return_tensors='pt'
        )

        return {
            'input_ids': encoding['input_ids'].to(self.device),
            'attention_mask': encoding['attention_mask'].to(self.device)
        }

    def predict(self, text: str) -> Dict:
        """
        Predice la categoría de una pregunta

        Args:
            text: Pregunta del usuario

        Returns:
            Diccionario con predicción, probabilidades y confianza
        """
        # Preprocesar
        inputs = self.preprocess_text(text)

        # Predecir
        with torch.no_grad():
            outputs = self.model(
                inputs['input_ids'],
                inputs['attention_mask']
            )
            probabilities = torch.softmax(outputs, dim=1)
            confidence, predicted_class = torch.max(probabilities, dim=1)

        # Convertir a valores Python
        predicted_id = predicted_class.item()
        confidence_score = confidence.item()
        predicted_category = self.id_to_category[predicted_id]

        # Todas las probabilidades
        all_probs = {
            self.id_to_category[i]: prob.item()
            for i, prob in enumerate(probabilities[0])
        }

        # Determinar si la predicción es confiable
        is_confident = confidence_score >= self.confidence_threshold

        return {
            'category': predicted_category,
            'confidence': confidence_score,
            'is_confident': is_confident,
            'all_probabilities': all_probs,
            'predicted_id': predicted_id
        }

    def predict_batch(self, texts: List[str]) -> List[Dict]:
        """
        Predice para múltiples preguntas

        Args:
            texts: Lista de preguntas

        Returns:
            Lista de predicciones
        """
        return [self.predict(text) for text in texts]

    def get_top_k_predictions(self, text: str, k: int = 3) -> List[Tuple[str, float]]:
        """
        Obtiene las top-k predicciones

        Args:
            text: Pregunta del usuario
            k: Número de predicciones a retornar

        Returns:
            Lista de tuplas (categoría, probabilidad)
        """
        result = self.predict(text)
        sorted_probs = sorted(
            result['all_probabilities'].items(),
            key=lambda x: x[1],
            reverse=True
        )
        return sorted_probs[:k]


def load_inference_system(
        model_path: str,
        mappings_path: str,
        model_class,
        tokenizer_name: str,
        num_classes: int,
        device: torch.device,
        confidence_threshold: float = 0.5
) -> ChatbotInference:
    """
    Carga el sistema de inferencia completo

    Args:
        model_path: Ruta al modelo entrenado
        mappings_path: Ruta a los mapeos de categorías
        model_class: Clase del modelo (BERTClassifier)
        tokenizer_name: Nombre del tokenizador
        num_classes: Número de categorías
        device: Dispositivo
        confidence_threshold: Umbral de confianza

    Returns:
        Sistema de inferencia listo
    """
    print("🔄 Cargando sistema de inferencia...")

    # Cargar mapeos
    print("📂 Cargando mapeos de categorías...")
    with open(mappings_path, 'rb') as f:
        mappings = pickle.load(f)
    print(f"✅ Mapeos cargados: {len(mappings['id_to_category'])} categorías")

    # Cargar tokenizador
    print("🔤 Cargando tokenizador...")
    tokenizer = BertTokenizer.from_pretrained(tokenizer_name)
    print("✅ Tokenizador cargado")

    # Crear modelo
    print("🤖 Creando modelo...")
    model = model_class(
        bert_model_name=tokenizer_name,
        num_classes=num_classes,
        dropout=0.3
    )

    # Cargar pesos
    print("💾 Cargando pesos del modelo...")
    checkpoint = torch.load(model_path, map_location=device)
    model.load_state_dict(checkpoint['model_state_dict'])
    model.to(device)
    model.eval()
    print(f"✅ Modelo cargado (Test Accuracy: {checkpoint['best_test_accuracy']:.2f}%)")

    # Crear sistema de inferencia
    inference_system = ChatbotInference(
        model=model,
        tokenizer=tokenizer,
        category_mappings=mappings,
        device=device,
        confidence_threshold=confidence_threshold
    )

    print("✅ Sistema de inferencia listo")
    return inference_system


# Script de prueba
if __name__ == "__main__":
    import sys

    sys.path.append('.')

    import config as cfg
    from src.model import BERTClassifier

    # Configurar logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(message)s'
    )

    print("=" * 60)
    print("🔮 SISTEMA DE INFERENCIA - CHATBOT MEDELLÍN")
    print("=" * 60)

    # Rutas
    model_path = cfg.MODEL_DIR / 'best_model.pt'
    mappings_path = cfg.DATA_PROCESSED_DIR / 'category_mappings.pkl'
    device = torch.device(cfg.DEVICE)

    # Cargar sistema
    inference = load_inference_system(
        model_path=str(model_path),
        mappings_path=str(mappings_path),
        model_class=BERTClassifier,
        tokenizer_name=cfg.MODEL_NAME,
        num_classes=len(cfg.CATEGORIES),
        device=device,
        confidence_threshold=0.3
    )

    print("\n" + "=" * 60)
    print("🧪 PRUEBAS DEL SISTEMA")
    print("=" * 60)

    # Preguntas de prueba
    test_questions = [
        "¿Cómo pago el predial en Medellín?",
        "¿Dónde puedo denunciar un robo?",
        "¿Cuáles son las mejores universidades de la ciudad?",
        "¿Cómo solicito el permiso de construcción?",
        "¿Dónde tomo el metro para ir al aeropuerto?"
    ]

    for i, question in enumerate(test_questions, 1):
        print(f"\n{'─' * 60}")
        print(f"❓ Pregunta {i}: {question}")
        print(f"{'─' * 60}")

        result = inference.predict(question)

        print(f"🎯 Categoría predicha: {result['category'].upper()}")
        print(f"📊 Confianza: {result['confidence'] * 100:.2f}%")
        print(f"✅ Confiable: {'Sí' if result['is_confident'] else 'No'}")

        print(f"\n📈 Todas las probabilidades:")
        for cat, prob in sorted(result['all_probabilities'].items(),
                                key=lambda x: x[1], reverse=True):
            bar = '█' * int(prob * 20)
            print(f"   {cat:12s} {prob * 100:5.2f}% {bar}")

    # Modo interactivo
    print("\n" + "=" * 60)
    print("💬 MODO INTERACTIVO")
    print("=" * 60)
    print("Escribe una pregunta (o 'salir' para terminar):")

    while True:
        try:
            question = input("\n❓ Pregunta: ").strip()

            if question.lower() in ['salir', 'exit', 'quit', '']:
                print("👋 ¡Hasta luego!")
                break

            result = inference.predict(question)

            print(f"\n🎯 Categoría: {result['category'].upper()}")
            print(f"📊 Confianza: {result['confidence'] * 100:.2f}%")

            if not result['is_confident']:
                print("⚠️  Baja confianza - considera reformular la pregunta")

            # Top 3
            print("\n🏆 Top 3 categorías:")
            top_k = inference.get_top_k_predictions(question, k=3)
            for i, (cat, prob) in enumerate(top_k, 1):
                print(f"   {i}. {cat:12s} - {prob * 100:.2f}%")

        except KeyboardInterrupt:
            print("\n\n👋 ¡Hasta luego!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

    print("\n" + "=" * 60)
    print("✅ Sesión finalizada")
    print("=" * 60)