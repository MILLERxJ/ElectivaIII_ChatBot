"""
src/data_processing.py
Preprocesamiento de datos para el chatbot
"""

import json
import pickle
import pandas as pd
import torch
from torch.utils.data import Dataset, DataLoader
from transformers import BertTokenizer
from sklearn.model_selection import train_test_split
from pathlib import Path
import logging
import re

logger = logging.getLogger(__name__)


def clean_text(text: str) -> str:
    """Limpia el texto"""
    text = text.lower().strip()
    text = re.sub(r'\s+', ' ', text)
    return text


class FAQDataset(Dataset):
    """Dataset personalizado para preguntas FAQ"""

    def __init__(self, texts, labels, tokenizer, max_length):
        self.texts = texts
        self.labels = labels
        self.tokenizer = tokenizer
        self.max_length = max_length

    def __len__(self):
        return len(self.texts)

    def __getitem__(self, idx):
        text = str(self.texts[idx])
        label = self.labels[idx]

        encoding = self.tokenizer.encode_plus(
            text,
            add_special_tokens=True,
            max_length=self.max_length,
            padding='max_length',
            truncation=True,
            return_attention_mask=True,
            return_tensors='pt'
        )

        return {
            'input_ids': encoding['input_ids'].flatten(),
            'attention_mask': encoding['attention_mask'].flatten(),
            'labels': torch.tensor(label, dtype=torch.long)
        }


class DataProcessor:
    """Procesador de datos para el chatbot"""

    def __init__(self, tokenizer_name: str, max_length: int = 128):
        self.tokenizer = BertTokenizer.from_pretrained(tokenizer_name)
        self.max_length = max_length
        self.category_to_id = {}
        self.id_to_category = {}

        logger.info(f"✅ DataProcessor inicializado")
        logger.info(f"   Tokenizador: {tokenizer_name}")
        logger.info(f"   Max length: {max_length}")

    def load_data(self, file_path: str) -> pd.DataFrame:
        """Carga datos desde JSON (detecta formato automáticamente)"""
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Detectar formato del JSON
        if isinstance(data, list):
            # Formato: lista de objetos
            df = pd.DataFrame(data)

            # Detectar nombres de columnas
            if 'category' not in df.columns:
                # Buscar alternativas
                for col in ['categoria', 'cat', 'type', 'tipo']:
                    if col in df.columns:
                        df['category'] = df[col]
                        break

            if 'question' not in df.columns:
                for col in ['pregunta', 'text', 'texto', 'query']:
                    if col in df.columns:
                        df['question'] = df[col]
                        break

        elif isinstance(data, dict):
            # Formato: diccionario de categorías
            records = []
            for category, items in data.items():
                if isinstance(items, list):
                    for item in items:
                        record = item.copy()
                        record['category'] = category
                        records.append(record)
            df = pd.DataFrame(records)

            # Detectar columna de pregunta
            if 'question' not in df.columns:
                for col in ['pregunta', 'text', 'texto', 'query']:
                    if col in df.columns:
                        df['question'] = df[col]
                        break

        logger.info(f"✅ Datos cargados: {len(df)} registros")
        logger.info(f"📋 Columnas detectadas: {list(df.columns)}")

        if 'category' in df.columns:
            logger.info(f"📊 Categorías únicas: {df['category'].unique()}")
        else:
            logger.error("❌ No se encontró la columna 'category'")
            logger.info(f"Columnas disponibles: {list(df.columns)}")
            raise KeyError("No se pudo detectar la columna de categorías")

        return df

    def create_mappings(self, categories):
        """Crea mapeos de categorías"""
        unique_categories = sorted(set(categories))
        self.category_to_id = {cat: idx for idx, cat in enumerate(unique_categories)}
        self.id_to_category = {idx: cat for cat, idx in self.category_to_id.items()}

        logger.info(f"✅ Categorías mapeadas: {len(self.category_to_id)}")
        for cat, idx in self.category_to_id.items():
            logger.info(f"   [{idx}] {cat}")

        return self.category_to_id, self.id_to_category

    def process(
        self,
        data_path: str,
        test_size: float = 0.2,
        batch_size: int = 16,
        random_seed: int = 42
    ):
        """
        Pipeline completo de preprocesamiento

        Returns:
            train_loader, test_loader, mappings
        """
        print("="*60)
        print("🚀 INICIANDO PREPROCESAMIENTO")
        print("="*60)

        # Cargar datos
        print("\n📥 Cargando datos...")
        df = self.load_data(data_path)

        # Limpiar textos
        print("🧹 Limpiando datos...")
        df['question'] = df['question'].apply(clean_text)

        # Crear mapeos
        print("🏷️  Creando mapeo de categorías...")
        self.create_mappings(df['category'])

        # Convertir categorías a IDs
        df['label'] = df['category'].map(self.category_to_id)

        # Dividir datos
        print(f"✂️  Dividiendo datos (test_size={test_size})...")
        train_texts, test_texts, train_labels, test_labels = train_test_split(
            df['question'].values,
            df['label'].values,
            test_size=test_size,
            random_state=random_seed,
            stratify=df['label'].values
        )

        print(f"✅ División completada:")
        print(f"   📚 Entrenamiento: {len(train_texts)} registros")
        print(f"   📝 Prueba: {len(test_texts)} registros")

        # Crear datasets
        print("\n🔄 Creando datasets...")
        train_dataset = FAQDataset(
            train_texts, train_labels,
            self.tokenizer, self.max_length
        )
        test_dataset = FAQDataset(
            test_texts, test_labels,
            self.tokenizer, self.max_length
        )

        # Crear dataloaders
        print(f"📦 Creando DataLoaders (batch_size={batch_size})...")
        train_loader = DataLoader(
            train_dataset,
            batch_size=batch_size,
            shuffle=True
        )
        test_loader = DataLoader(
            test_dataset,
            batch_size=batch_size,
            shuffle=False
        )

        print(f"✅ DataLoaders creados:")
        print(f"   📚 Train batches: {len(train_loader)}")
        print(f"   📝 Test batches: {len(test_loader)}")

        mappings = {
            'category_to_id': self.category_to_id,
            'id_to_category': self.id_to_category
        }

        print("\n✅ PREPROCESAMIENTO COMPLETADO")
        print("="*60)

        return train_loader, test_loader, mappings


# Script principal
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
    print("📊 PREPROCESAMIENTO DE DATOS")
    print("="*60)

    # Crear procesador
    processor = DataProcessor(
        tokenizer_name=cfg.MODEL_NAME,
        max_length=cfg.MAX_LENGTH
    )

    # Procesar datos
    train_loader, test_loader, mappings = processor.process(
        data_path=str(cfg.DATA_RAW_DIR / 'faq_medellin.json'),
        test_size=cfg.TRAIN_TEST_SPLIT,
        batch_size=cfg.BATCH_SIZE,
        random_seed=cfg.RANDOM_SEED
    )

    # Guardar datos procesados
    print("\n💾 Guardando datos procesados...")
    processed_dir = cfg.DATA_PROCESSED_DIR

    with open(processed_dir / 'train_data.pkl', 'wb') as f:
        pickle.dump(train_loader, f)
    print(f"✅ Train data guardado")

    with open(processed_dir / 'test_data.pkl', 'wb') as f:
        pickle.dump(test_loader, f)
    print(f"✅ Test data guardado")

    with open(processed_dir / 'category_mappings.pkl', 'wb') as f:
        pickle.dump(mappings, f)
    print(f"✅ Mappings guardados")

    # Probar un batch
    print("\n" + "="*60)
    print("📦 PROBANDO UN BATCH")
    print("="*60)

    batch = next(iter(train_loader))
    print(f"Input IDs shape: {batch['input_ids'].shape}")
    print(f"Attention Mask shape: {batch['attention_mask'].shape}")
    print(f"Labels shape: {batch['labels'].shape}")

    print(f"\nPrimer ejemplo:")
    label_id = batch['labels'][0].item()
    category = mappings['id_to_category'][label_id]
    print(f"Label: {label_id} → {category}")

    print("\n✅ ¡Preprocesamiento completado exitosamente!")
    print("="*60)