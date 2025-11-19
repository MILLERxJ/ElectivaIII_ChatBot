"""
api.py
API REST para el chatbot FAQ Medellín
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from responses import get_response
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
import torch
import uvicorn
import logging
from pathlib import Path

# Importar módulos del proyecto
import config as cfg
from src.model import BERTClassifier
from src.inference import load_inference_system

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Crear aplicación FastAPI
app = FastAPI(
    title="Chatbot FAQ Medellín",
    description="API REST para clasificación de preguntas sobre Medellín",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configurar CORS (permite requests desde navegadores)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Variable global para el sistema de inferencia
inference_system = None


# Modelos Pydantic para request/response
class QuestionRequest(BaseModel):
    """Request para una pregunta"""
    question: str = Field(..., min_length=1, description="Pregunta del usuario")

    class Config:
        json_schema_extra = {
            "example": {
                "question": "¿Cómo pago el predial en Medellín?"
            }
        }


class PredictionResponse(BaseModel):
    """Response con la predicción"""
    question: str
    category: str
    confidence: float
    is_confident: bool
    all_probabilities: Dict[str, float]
    bot_response: str = ""

    class Config:
        json_schema_extra = {
            "example": {
                "question": "¿Cómo pago el predial en Medellín?",
                "category": "tramites",
                "confidence": 0.85,
                "is_confident": True,
                "all_probabilities": {
                    "tramites": 0.85,
                    "servicios": 0.10,
                    "movilidad": 0.03,
                    "educacion": 0.01,
                    "seguridad": 0.01
                },
                "bot_response": "Información sobre el pago del predial..."
            }
        }


class BatchQuestionRequest(BaseModel):
    """Request para múltiples preguntas"""
    questions: List[str] = Field(..., min_items=1, description="Lista de preguntas")

    class Config:
        json_schema_extra = {
            "example": {
                "questions": [
                    "¿Cómo pago el predial?",
                    "¿Dónde denuncio un robo?"
                ]
            }
        }


class HealthResponse(BaseModel):
    """Response del health check"""
    status: str
    model_loaded: bool
    categories: List[str]
    device: str


# Eventos de inicio/cierre
@app.on_event("startup")
async def startup_event():
    """Inicializa el sistema al arrancar la API"""
    global inference_system

    logger.info("=" * 60)
    logger.info("🚀 INICIANDO API DEL CHATBOT ÉTICO")
    logger.info("=" * 60)

    try:
        # Inicializar sistema de respuestas éticas
        from responses import initialize_responses
        initialize_responses()

        # Rutas
        model_path = cfg.MODEL_DIR / 'best_model.pt'
        mappings_path = cfg.DATA_PROCESSED_DIR / 'category_mappings.pkl'
        device = torch.device(cfg.DEVICE)

        # Verificar que existen los archivos
        if not model_path.exists():
            raise FileNotFoundError(f"Modelo no encontrado: {model_path}")
        if not mappings_path.exists():
            raise FileNotFoundError(f"Mappings no encontrados: {mappings_path}")

        # Cargar sistema de inferencia
        logger.info("🔄 Cargando sistema de inferencia...")
        inference_system = load_inference_system(
            model_path=str(model_path),
            mappings_path=str(mappings_path),
            model_class=BERTClassifier,
            tokenizer_name=cfg.MODEL_NAME,
            num_classes=len(cfg.CATEGORIES),
            device=device,
            confidence_threshold=0.3
        )

        logger.info("✅ Sistema de inferencia cargado")
        logger.info(f"📡 API disponible en: http://localhost:8000")
        logger.info(f"📚 Documentación en: http://localhost:8000/docs")
        logger.info("=" * 60)

    except Exception as e:
        logger.error(f"❌ Error al cargar el sistema: {e}")
        raise


@app.on_event("shutdown")
async def shutdown_event():
    """Limpieza al cerrar la API"""
    logger.info("👋 Cerrando API del chatbot...")


# Endpoints
@app.get("/", tags=["General"])
async def root():
    """Endpoint raíz"""
    return {
        "message": "Chatbot FAQ Medellín API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse, tags=["General"])
async def health_check():
    """Verifica el estado de la API"""
    if inference_system is None:
        raise HTTPException(status_code=503, detail="Sistema de inferencia no cargado")

    return HealthResponse(
        status="healthy",
        model_loaded=True,
        categories=list(inference_system.id_to_category.values()),
        device=str(inference_system.device)
    )


@app.post("/predict", response_model=PredictionResponse, tags=["Predicción"])
async def predict_question(request: QuestionRequest):
    """
    Clasifica una pregunta y genera respuesta del chatbot

    Maneja:
    - Contenido dañino/ilegal (bloqueo automático)
    - Interacciones conversacionales (saludos, despedidas, agradecimientos)
    - Preguntas específicas frecuentes (predial, denuncias, metro, bibliotecas)
    - Clasificación BERT para preguntas sobre movilidad, seguridad y trámites
    """
    if inference_system is None:
        raise HTTPException(status_code=503, detail="Sistema de inferencia no disponible")

    try:
        # Importar funciones de validación y detección
        from responses import (
            detect_harmful_content,
            is_category_allowed,
            get_response,
            is_greeting,
            is_farewell,
            is_thanking,
            detect_specific_question
        )

        question_text = request.question.strip()

        # ============================================================
        # NIVEL 1: SEGURIDAD - Detectar contenido dañino PRIMERO
        # ============================================================
        has_harmful, harm_type = detect_harmful_content(question_text)

        if has_harmful:
            logger.warning(f"⚠️  Contenido bloqueado ({harm_type}): {question_text[:50]}...")

            bot_response = get_response(
                category="blocked",
                confidence=0.0,
                original_text=question_text
            )

            return PredictionResponse(
                question=question_text,
                category=f"bloqueado_{harm_type}",
                confidence=0.0,
                is_confident=False,
                all_probabilities={},
                bot_response=bot_response
            )

        # ============================================================
        # NIVEL 2: PREGUNTAS ESPECÍFICAS - Antes que conversacional
        # ============================================================
        specific_key = detect_specific_question(question_text)

        if specific_key:
            logger.info(f"💡 Pregunta específica detectada: {specific_key}")
            bot_response = get_response(
                category="specific",
                confidence=1.0,
                original_text=question_text
            )
            return PredictionResponse(
                question=question_text,
                category=f"especifica_{specific_key}",
                confidence=1.0,
                is_confident=True,
                all_probabilities={specific_key: 1.0},
                bot_response=bot_response
            )

        # ============================================================
        # NIVEL 3: CONVERSACIONAL - Respuestas sin necesidad de BERT
        # ============================================================

        # 3.1 Saludos
        if is_greeting(question_text):
            logger.info("👋 Saludo detectado")
            bot_response = get_response(
                category="conversational",
                confidence=1.0,
                original_text=question_text
            )
            return PredictionResponse(
                question=question_text,
                category="saludo",
                confidence=1.0,
                is_confident=True,
                all_probabilities={"saludo": 1.0},
                bot_response=bot_response
            )

        # 3.2 Despedidas
        if is_farewell(question_text):
            logger.info("👋 Despedida detectada")
            bot_response = get_response(
                category="conversational",
                confidence=1.0,
                original_text=question_text
            )
            return PredictionResponse(
                question=question_text,
                category="despedida",
                confidence=1.0,
                is_confident=True,
                all_probabilities={"despedida": 1.0},
                bot_response=bot_response
            )

        # 3.3 Agradecimientos
        if is_thanking(question_text):
            logger.info("🙏 Agradecimiento detectado")
            bot_response = get_response(
                category="conversational",
                confidence=1.0,
                original_text=question_text
            )
            return PredictionResponse(
                question=question_text,
                category="agradecimiento",
                confidence=1.0,
                is_confident=True,
                all_probabilities={"agradecimiento": 1.0},
                bot_response=bot_response
            )

        # ============================================================
        # NIVEL 4: CLASIFICACIÓN BERT - Solo para preguntas sustantivas
        # ============================================================
        logger.info(f"🤖 Clasificando con BERT: '{question_text[:50]}...'")
        result = inference_system.predict(question_text)

        # Verificar si la categoría está permitida
        if not is_category_allowed(result['category']):
            logger.info(f"⛔ Categoría '{result['category']}' no permitida")

        # Obtener respuesta (con todas las validaciones internas de get_response)
        bot_response = get_response(
            category=result['category'],
            confidence=result['confidence'],
            original_text=question_text
        )

        return PredictionResponse(
            question=question_text,
            category=result['category'],
            confidence=result['confidence'],
            is_confident=result['is_confident'],
            all_probabilities=result['all_probabilities'],
            bot_response=bot_response
        )

    except Exception as e:
        logger.error(f"❌ Error en predicción: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error al procesar la pregunta: {str(e)}"
        )


@app.post("/predict/batch", tags=["Predicción"])
async def predict_batch(request: BatchQuestionRequest):
    """
    Clasifica múltiples preguntas

    - **questions**: Lista de preguntas

    Retorna una lista con las predicciones para cada pregunta.
    """
    if inference_system is None:
        raise HTTPException(status_code=503, detail="Sistema de inferencia no disponible")

    try:
        results = []
        for question in request.questions:
            result = inference_system.predict(question)
            results.append({
                "question": question,
                "category": result['category'],
                "confidence": result['confidence'],
                "is_confident": result['is_confident'],
                "all_probabilities": result['all_probabilities']
            })

        return {"predictions": results}

    except Exception as e:
        logger.error(f"Error en predicción batch: {e}")
        raise HTTPException(status_code=500, detail=f"Error al procesar las preguntas: {str(e)}")


@app.get("/categories", tags=["Información"])
async def get_categories():
    """Obtiene las categorías disponibles"""
    if inference_system is None:
        raise HTTPException(status_code=503, detail="Sistema de inferencia no disponible")

    return {
        "categories": list(inference_system.id_to_category.values()),
        "total": len(inference_system.id_to_category)
    }


@app.post("/top-k", tags=["Predicción"])
async def get_top_k_predictions(request: QuestionRequest, k: int = 3):
    """
    Obtiene las top-k categorías más probables

    - **question**: Pregunta del usuario
    - **k**: Número de categorías a retornar (default: 3)
    """
    if inference_system is None:
        raise HTTPException(status_code=503, detail="Sistema de inferencia no disponible")

    if k < 1 or k > len(inference_system.id_to_category):
        raise HTTPException(
            status_code=400,
            detail=f"k debe estar entre 1 y {len(inference_system.id_to_category)}"
        )

    try:
        top_k = inference_system.get_top_k_predictions(request.question, k)

        return {
            "question": request.question,
            "top_predictions": [
                {"category": cat, "probability": prob}
                for cat, prob in top_k
            ]
        }

    except Exception as e:
        logger.error(f"Error en top-k: {e}")
        raise HTTPException(status_code=500, detail=f"Error al procesar: {str(e)}")


# Ejecutar servidor
if __name__ == "__main__":
    print("=" * 60)
    print("🚀 INICIANDO SERVIDOR API")
    print("=" * 60)
    print(f"📡 URL: http://localhost:8000")
    print(f"📚 Docs: http://localhost:8000/docs")
    print(f"📖 ReDoc: http://localhost:8000/redoc")
    print("=" * 60)

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )