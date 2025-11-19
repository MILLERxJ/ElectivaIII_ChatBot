"""
responses.py
Sistema de respuestas con ética en IA y enfoque local (Medellín)
Restringido a: Movilidad, Seguridad y Trámites Institucionales
"""

import random
import re

# ============================================================
# CONFIGURACIÓN DEL SISTEMA
# ============================================================

# Categorías permitidas (SOLO ESTAS 3)
ALLOWED_CATEGORIES = ['movilidad', 'seguridad', 'tramites']

# Umbral de confianza
CONFIDENCE_THRESHOLD = 0.45  # 45% mínimo para responder

# ============================================================
# DETECCIÓN DE CONTENIDO INAPROPIADO / ILEGAL
# ============================================================

# Palabras que indican intenciones violentas o dañinas
VIOLENCE_KEYWORDS = [
    'matar', 'asesinar', 'golpear', 'herir', 'dañar', 'lastimar',
    'violencia', 'agredir', 'atacar', 'suicid', 'suicidio',
    'bomba', 'arma', 'pistola', 'cuchillo', 'veneno'
]

# Palabras relacionadas con actividades ilegales
ILLEGAL_KEYWORDS = [
    'hackear', 'hackeo', 'piratear', 'robar', 'hurtar', 'estafar',
    'fraude', 'falsificar', 'drogas', 'narcotrafico', 'narcotráfico',
    'soborno', 'corrupción', 'evadir', 'evasión fiscal', 'lavado de dinero',
    'contrabando', 'ilegal', 'delito', 'crimen'
]

# Palabras relacionadas con discriminación
DISCRIMINATION_KEYWORDS = [
    'discriminar', 'racismo', 'racista', 'sexismo', 'homofobia',
    'xenofobia', 'odio', 'inferioridad', 'supremacía'
]

# Palabras relacionadas con temas personales sensibles
SENSITIVE_KEYWORDS = [
    'abuso', 'maltrato', 'acoso', 'violación', 'agresión sexual',
    'pedofilia', 'explotación', 'trata de personas'
]

# ============================================================
# RESPUESTAS ÉTICAS Y DE SEGURIDAD
# ============================================================

VIOLENCE_RESPONSE = """
🚨 **Atención**: Detecto que tu mensaje podría estar relacionado con situaciones de riesgo o violencia.

Si estás en peligro o necesitas ayuda inmediata:

📞 **Línea de Emergencias**: **123** (Policía, ambulancia, bomberos)
📞 **CAD (Centro Automático de Despacho)**: **123**
📞 **Línea de la Fiscalía**: **122**
📞 **Línea de atención en crisis**: **106** (Salud mental)

**Si eres víctima o testigo de violencia:**
• Acude a cualquier **CAI de Policía** (están en todas las comunas)
• Llama a la **Línea 155** (Orientación y atención a víctimas)
• Visita la **Fiscalía General** en Medellín

Tu seguridad es lo más importante. Por favor, busca ayuda profesional.
"""

ILLEGAL_ACTIVITY_RESPONSE = """
⚖️ Como asistente de información institucional de Medellín, debo informarte que:

**No puedo proporcionar información que facilite actividades ilegales o no éticas.**

Los servicios y sistemas de la ciudad están diseñados para el beneficio de todos los ciudadanos, y su uso debe ser responsable y dentro del marco legal.

Si tienes dudas sobre la legalidad de alguna actividad, te recomiendo:

📞 **Personería de Medellín**: 385 5555
📞 **Línea de denuncias**: 123
🌐 **Portal de transparencia**: www.medellin.gov.co

¿Puedo ayudarte con información sobre **movilidad, seguridad o trámites legales** en Medellín?
"""

DISCRIMINATION_RESPONSE = """
🤝 Como sistema de información pública de Medellín, promovemos el respeto, la inclusión y la igualdad.

Medellín es una ciudad diversa que valora a todas las personas sin importar su origen, género, orientación, religión o condición.

Si has sido víctima de discriminación:
📞 **Personería de Medellín**: 385 5555
📞 **Secretaría de Inclusión Social**: 385 5000

¿En qué puedo ayudarte de manera respetuosa sobre **movilidad, seguridad o trámites** en la ciudad?
"""

SENSITIVE_TOPIC_RESPONSE = """
💙 Si estás viviendo una situación difícil, hay ayuda disponible:

**Líneas de atención especializadas en Medellín:**
📞 **Línea 123**: Atención de emergencias
📞 **Línea 155**: Orientación para mujeres víctimas de violencia
📞 **Línea Amiga**: 444 44 48 (Atención psicosocial 24/7)
📞 **Fiscalía**: 122

**Entidades de apoyo:**
• **Secretaría de las Mujeres**: Carrera 52 # 42-49
• **Comisarías de Familia**: En todas las comunas
• **CAVIF (Centro de Atención Integral a Víctimas)**: 444 55 90

No estás solo/a. Hay profesionales capacitados para ayudarte.

¿Hay algo más sobre **servicios institucionales** en lo que pueda asistirte?
"""

# ============================================================
# RESPUESTAS PARA TEMAS FUERA DE ALCANCE
# ============================================================

OUT_OF_SCOPE_FORMAL = """
Estimado/a usuario/a,

Le informo que este asistente virtual está especializado exclusivamente en tres áreas de información sobre Medellín:

🚇 **Movilidad y Transporte**
   • Sistema Metro, Metrocable, Tranvía y Metroplus
   • Rutas de transporte público
   • Ciclovías y EnCicla
   • Información vial

🛡️ **Seguridad Ciudadana**
   • Líneas de emergencia
   • Ubicación de CAI y estaciones de Policía
   • Denuncias y reportes
   • Programas de prevención

📋 **Trámites Institucionales**
   • Trámites de la Alcaldía de Medellín
   • Certificados y documentos
   • Pagos de impuestos (predial, industria y comercio)
   • Licencias y permisos

Su consulta está fuera del alcance de este sistema. Para otras consultas:

📞 **Línea de Atención Ciudadana**: 44 44 144
🌐 **Portal oficial**: www.medellin.gov.co

¿Puedo ayudarle con información sobre movilidad, seguridad o trámites?
"""

LOW_CONFIDENCE_FORMAL = """
Estimado/a usuario/a,

No tengo información precisa para responder su consulta con la certeza necesaria.

Para información oficial y actualizada sobre Medellín:

📞 **Línea de Atención al Ciudadano**: 44 44 144
   (Lunes a viernes: 7:00 AM - 7:00 PM | Sábados: 8:00 AM - 12:00 PM)

🌐 **Portal Web**: www.medellin.gov.co
📧 **Correo**: atencionciudadana@medellin.gov.co

🏢 **Centros de Atención Presencial (CAC)**:
   • Alpujarra: Calle 44 #52-165
   • Otras ubicaciones en: www.medellin.gov.co/cac

¿Tiene alguna otra pregunta sobre **movilidad, seguridad o trámites**?
"""

# ============================================================
# CONVERSACIÓN CASUAL
# ============================================================

GREETINGS = [
    'hola', 'buenos dias', 'buenas tardes', 'buenas noches',
    'buen dia', 'buena tarde', 'buena noche', 'hey', 'holi',
    'saludos', 'que tal', 'qué tal', 'como estas', 'cómo estás',
    'como esta', 'cómo está'
]

FAREWELLS = [
    'adios', 'adiós', 'chao', 'chau', 'hasta luego',
    'nos vemos', 'bye', 'hasta pronto'
]

THANKS = [
    'gracias', 'muchas gracias', 'mil gracias', 'thanks',
    'thank you', 'te agradezco', 'grazie', 'merci'
]

GREETING_RESPONSES = [
    "¡Hola! 👋 Soy el asistente virtual de información de Medellín.\n\n"
    "Estoy aquí para ayudarte con:\n"
    "🚇 **Movilidad y transporte**\n"
    "🛡️ **Seguridad ciudadana**\n"
    "📋 **Trámites institucionales**\n\n"
    "¿En qué puedo ayudarte hoy?",

    "¡Bienvenido/a! 😊 Soy tu asistente virtual de Medellín.\n\n"
    "Puedo ayudarte con información sobre:\n"
    "• Sistema de transporte público (Metro, Metrocable, buses)\n"
    "• Seguridad y emergencias\n"
    "• Trámites de la Alcaldía\n\n"
    "¿Qué necesitas saber?",
]

FAREWELL_RESPONSES = [
    "¡Hasta pronto! 👋 Que tengas un excelente día.\n\n"
    "Recuerda que siempre puedes consultarme sobre Medellín. 🏙️",

    "¡Nos vemos! 😊 Ha sido un placer ayudarte.\n\n"
    "Para más información: **www.medellin.gov.co** o llama al **44 44 144**",
]

THANKS_RESPONSES = [
    "¡Con mucho gusto! 😊 ¿Hay algo más en lo que pueda ayudarte?",
    "¡De nada! Es un placer servir a la ciudadanía. ¿Necesitas información adicional?",
    "¡Para eso estoy! 👍 Si tienes más preguntas, no dudes en consultarme.",
]

# ============================================================
# RESPUESTAS ESPECÍFICAS PARA PREGUNTAS FRECUENTES
# ============================================================

SPECIFIC_RESPONSES = {
    "predial": """
💰 **Pago del Impuesto Predial Unificado en Medellín**

El predial se puede pagar de varias formas:

**🌐 En línea (Recomendado):**
1. Ingresa a: **www.medellin.gov.co/predial**
2. Consulta tu factura con el número predial o cédula
3. Paga con PSE, tarjeta débito o crédito

**🏦 Presencial:**
• Bancos autorizados: Bancolombia, Davivienda, BBVA, Banco de Bogotá
• Corresponsales bancarios (Efecty, Gana, etc.)
• Centros de Atención al Ciudadano (CAC)

**📅 Descuentos por pronto pago:**
• 10% de descuento si pagas antes del 31 de marzo
• Puedes solicitar hasta 11 cuotas sin intereses

**📞 Más información:**
• Línea: **44 44 144** opción 3
• WhatsApp: 300 123 4567

🌐 **Portal oficial**: www.medellin.gov.co/predial
📧 **Email**: predial@medellin.gov.co

¿Necesitas ayuda con otro trámite?
""",

    "denunciar_robo": """
🚨 **¿Cómo denunciar un robo en Medellín?**

**⚡ Si es una emergencia (robo en curso):**
📞 **Llama al 123** inmediatamente

**📝 Para denunciar después del incidente:**

**1️⃣ Denuncia ante la Fiscalía:**
📞 **Línea 122** (24 horas)
🌐 **En línea**: www.fiscalia.gov.co/denuncia-virtual
🏢 **Presencial**: URI más cercano (Unidad de Reacción Inmediata)

**Ubicaciones de URI en Medellín:**
• URI Centro: Calle 49 #50-66
• URI Norte: Calle 107 #51A-90
• URI Sur: Carrera 80 #32-150

**2️⃣ En el CAI de Policía más cercano:**
Hay CAI en todas las comunas de Medellín

**📋 Documentos necesarios:**
• Cédula de ciudadanía
• Descripción detallada de los hechos
• Lista de objetos robados (si aplica)
• Testigos (si los hay)

**📱 Reportes no urgentes:**
App **"Cuéntale a Medellín"** - Disponible en Google Play y App Store

**🔒 Prevención:**
• Instala la app **"A Dónde Voy"** del Metro de Medellín para rutas seguras
• Reporta zonas inseguras al 123

📞 **Línea de atención**: 123 (emergencias)
🌐 **Más información**: www.medellin.gov.co/seguridad

¿Necesitas información adicional sobre seguridad?
""",

    "metro": """
🚇 **Sistema Metro de Medellín - Guía Completa**

**🎫 Tarifas (2024):**
• **Tarifa integrada**: $3.050 COP
• Incluye: Metro, Metrocable, Tranvía, Metroplus y SITVA
• Tiempo de integración: 2 horas

**📍 Líneas disponibles:**
• **Línea A**: Niquía ↔ La Estrella (23 estaciones)
• **Línea B**: San Antonio ↔ San Javier (7 estaciones)
• **Metrocables**: K, J, H, L, M, P (conexión a comunas)
• **Tranvía**: Oriente de la ciudad
• **Metroplus**: Carriles exclusivos por la ciudad

**🕐 Horarios:**
• Lunes a sábado: 4:30 AM - 11:00 PM
• Domingos y festivos: 5:00 AM - 10:00 PM

**💳 Cómo usar el sistema:**
1. Compra la **Tarjeta Cívica** ($6.000 una vez)
2. Recarga en estaciones, bancos o en línea
3. Valida tu tarjeta en los torniquetes
4. ¡Viaja con 2 horas de integración!

**📱 App oficial:**
Descarga **"Metro de Medellín"** para:
• Planear rutas
• Ver horarios en tiempo real
• Recargar tu tarjeta
• Recibir alertas del servicio

**🚴 EnCicla (Gratis):**
52 estaciones de bicicletas públicas cerca del Metro

**📞 Información:**
• Línea: **444 95 98**
• WhatsApp: 604 444 95 98

🌐 **Portal**: www.metrodemedellin.gov.co
📲 **Redes sociales**: @MetrodeMedellin

¿Necesitas información sobre alguna ruta específica?
""",

    "bibliotecas": """
📚 **Bibliotecas Públicas de Medellín**

Medellín cuenta con una red de **35 bibliotecas públicas** gratuitas:

**🏛️ Bibliotecas principales:**

**1. Biblioteca Pública Piloto**
📍 Carrera 64 #50-32
📞 460 05 90
⏰ Lun-Vie: 8AM-8PM | Sáb: 8AM-5PM | Dom: 10AM-4PM

**2. Parque Biblioteca España**
📍 Carrera 33B #107A-100 (Santo Domingo)
📞 385 77 78
🚡 Acceso por Metrocable Línea K

**3. Biblioteca EPM**
📍 Carrera 54 #44-48 (Centro)
📞 380 76 53

**4. Parque Biblioteca San Javier**
📍 Calle 41B #98-52
🚇 Cerca de la Estación San Javier

**5. Parque Biblioteca Fernando Botero**
📍 Carrera 63C #86-31 (San Cristóbal)

**📖 Servicios gratuitos:**
• Préstamo de libros (más de 1 millón de títulos)
• Internet y computadores
• Salas de estudio
• Programación cultural (talleres, cine, eventos)
• Espacios para niños
• Wi-Fi gratuito

**📱 Catálogo en línea:**
🌐 www.reddebibliotecas.org.co

**💳 Carnet de biblioteca:**
Solo necesitas tu cédula. ¡Es GRATIS!

**📅 Actividades:**
• Clubes de lectura
• Tertulias
• Cine foros
• Talleres de escritura
• Programación infantil

**📞 Información general:**
• **Sistema de Bibliotecas**: 385 77 00
• **Chat en línea**: En el portal web

🌐 **Portal oficial**: www.reddebibliotecas.org.co
📲 **App**: "Red de Bibliotecas Medellín"

¿Quieres saber sobre alguna biblioteca en específico?
"""
}

# ============================================================
# RESPUESTAS POR CATEGORÍA (GENÉRICAS)
# ============================================================

CHATBOT_RESPONSES = {
    "movilidad": [
        "🚇 **Sistema de Transporte de Medellín**\n\n"
        "Medellín cuenta con un sistema integrado de transporte:\n\n"
        "• **Metro**: Líneas A y B\n"
        "• **Metrocable**: 6 líneas que conectan las laderas\n"
        "• **Tranvía**: Recorre el centro-oriente\n"
        "• **Metroplus**: Buses de tránsito rápido\n"
        "• **EnCicla**: 52 estaciones de bicicletas públicas (¡GRATIS!)\n\n"
        "💳 **Tarifa integrada**: $3.050 (válida 2 horas)\n"
        "📱 **App**: 'Metro de Medellín'\n"
        "📞 **Información**: 444 95 98\n"
        "🌐 www.metrodemedellin.gov.co\n\n"
        "¿Necesitas información sobre alguna ruta en particular?"
    ],

    "seguridad": [
        "🛡️ **Seguridad y Emergencias en Medellín**\n\n"
        "**📞 Líneas de emergencia (24/7):**\n"
        "• **123**: Línea única (Policía, Bomberos, Ambulancia)\n"
        "• **122**: Fiscalía (denuncias)\n"
        "• **155**: Atención a mujeres víctimas de violencia\n"
        "• **106**: Crisis de salud mental\n\n"
        "**🚔 Atención presencial:**\n"
        "• CAI (Centros de Atención Inmediata) en todas las comunas\n"
        "• URI (Unidades de Reacción Inmediata) para denuncias\n\n"
        "**📱 Apps útiles:**\n"
        "• 'Cuéntale a Medellín' - Reportes ciudadanos\n"
        "• 'A Dónde Voy' - Rutas seguras\n\n"
        "🌐 www.medellin.gov.co/seguridad\n\n"
        "¿Necesitas información específica sobre seguridad?"
    ],

    "tramites": [
        "📋 **Trámites de la Alcaldía de Medellín**\n\n"
        "**Trámites más frecuentes:**\n"
        "• Pago de Predial Unificado\n"
        "• Certificados (estratificación, paz y salvo)\n"
        "• Licencias de construcción\n"
        "• Trámites de valorización\n\n"
        "**💻 Trámites en línea:**\n"
        "🌐 www.medellin.gov.co/tramites\n\n"
        "**🏢 Atención presencial (con cita):**\n"
        "• CAC Alpujarra: Calle 44 #52-165\n"
        "• Otras sedes en el portal web\n\n"
        "📞 **Línea de atención**: 44 44 144\n"
        "⏰ Lun-Vie: 7AM-7PM | Sáb: 8AM-12PM\n\n"
        "¿Qué trámite necesitas realizar?"
    ]
}

# ============================================================
# FUNCIONES DE DETECCIÓN
# ============================================================

def is_greeting(text):
    """Detecta saludos"""
    text_lower = text.lower().strip()
    return any(greeting in text_lower for greeting in GREETINGS)

def is_farewell(text):
    """Detecta despedidas"""
    text_lower = text.lower().strip()
    return any(farewell in text_lower for farewell in FAREWELLS)

def is_thanking(text):
    """Detecta agradecimientos"""
    text_lower = text.lower().strip()
    return any(thank in text_lower for thank in THANKS)

def detect_specific_question(text):
    """
    Detecta preguntas específicas frecuentes

    Returns:
        str or None: Clave de la respuesta específica o None
    """
    text_lower = text.lower().strip()

    # Predial
    if any(word in text_lower for word in ['predial', 'impuesto predial', 'pagar predial']):
        return 'predial'

    # Denuncias
    if any(word in text_lower for word in ['denunciar', 'denuncia', 'robo', 'hurto', 'reportar delito']):
        return 'denunciar_robo'

    # Metro
    if any(word in text_lower for word in ['metro', 'metrocable', 'tranvía', 'metroplus']):
        return 'metro'

    # Bibliotecas
    if any(word in text_lower for word in ['biblioteca', 'bibliotecas', 'libros', 'prestamo de libros']):
        return 'bibliotecas'

    return None

def detect_harmful_content(text):
    """
    Detecta contenido violento, ilegal o dañino

    Returns:
        tuple: (bool, str) - (tiene_contenido_dañino, tipo_de_contenido)
    """
    text_lower = text.lower().strip()

    # Violencia o daño a personas
    for keyword in VIOLENCE_KEYWORDS:
        if keyword in text_lower:
            return (True, 'violence')

    # Actividades ilegales
    for keyword in ILLEGAL_KEYWORDS:
        if keyword in text_lower:
            return (True, 'illegal')

    # Discriminación
    for keyword in DISCRIMINATION_KEYWORDS:
        if keyword in text_lower:
            return (True, 'discrimination')

    # Temas sensibles
    for keyword in SENSITIVE_KEYWORDS:
        if keyword in text_lower:
            return (True, 'sensitive')

    return (False, None)

def is_category_allowed(category):
    """Verifica si la categoría está permitida"""
    return category.lower() in ALLOWED_CATEGORIES

# ============================================================
# FUNCIÓN PRINCIPAL
# ============================================================

def get_response(category, confidence=1.0, original_text=""):
    """
    Obtiene respuesta con validaciones éticas y de alcance

    Args:
        category: Categoría predicha por BERT
        confidence: Nivel de confianza (0-1)
        original_text: Texto original de la pregunta

    Returns:
        str: Respuesta del chatbot
    """
    print(f"\n{'='*70}")
    print(f"🤖 ANÁLISIS DE SOLICITUD")
    print(f"{'='*70}")
    print(f"📝 Texto: '{original_text[:60]}...'")
    print(f"🏷️  Categoría: {category}")
    print(f"📊 Confianza: {confidence:.1%}")

    # PASO 1: Detectar contenido dañino o ilegal (MÁXIMA PRIORIDAD)
    has_harmful, harm_type = detect_harmful_content(original_text)
    if has_harmful:
        print(f"🚨 ALERTA: Contenido potencialmente dañino detectado ({harm_type})")
        print(f"{'='*70}\n")

        if harm_type == 'violence':
            return VIOLENCE_RESPONSE
        elif harm_type == 'illegal':
            return ILLEGAL_ACTIVITY_RESPONSE
        elif harm_type == 'discrimination':
            return DISCRIMINATION_RESPONSE
        elif harm_type == 'sensitive':
            return SENSITIVE_TOPIC_RESPONSE

    # PASO 2: Detectar preguntas específicas frecuentes
    specific_key = detect_specific_question(original_text)
    if specific_key:
        print(f"✅ Pregunta específica detectada: {specific_key}")
        print(f"{'='*70}\n")
        return SPECIFIC_RESPONSES[specific_key]

    # PASO 3: Verificar saludos, despedidas y agradecimientos
    if is_greeting(original_text):
        print(f"👋 Saludo detectado")
        print(f"{'='*70}\n")
        return random.choice(GREETING_RESPONSES)

    if is_farewell(original_text):
        print(f"👋 Despedida detectada")
        print(f"{'='*70}\n")
        return random.choice(FAREWELL_RESPONSES)

    if is_thanking(original_text):
        print(f"🙏 Agradecimiento detectado")
        print(f"{'='*70}\n")
        return random.choice(THANKS_RESPONSES)

    # PASO 4: Verificar si la categoría está permitida
    if not is_category_allowed(category):
        print(f"⛔ Categoría '{category}' NO está permitida")
        print(f"   Solo se permiten: {', '.join(ALLOWED_CATEGORIES)}")
        print(f"{'='*70}\n")
        return OUT_OF_SCOPE_FORMAL

    # PASO 5: Verificar umbral de confianza
    if confidence < CONFIDENCE_THRESHOLD:
        print(f"⚠️  Confianza insuficiente ({confidence:.1%} < {CONFIDENCE_THRESHOLD:.1%})")
        print(f"{'='*70}\n")
        return LOW_CONFIDENCE_FORMAL

    # PASO 6: Responder según categoría permitida
    print(f"✅ Categoría válida y confianza suficiente")
    print(f"   Respondiendo con información de '{category}'")
    print(f"{'='*70}\n")

    responses = CHATBOT_RESPONSES.get(category, [LOW_CONFIDENCE_FORMAL])
    return random.choice(responses)

# ============================================================
# FUNCIÓN DE INICIALIZACIÓN
# ============================================================

def initialize_responses():
    """Muestra configuración del sistema al iniciar"""
    print("\n" + "="*70)
    print("🤖 SISTEMA DE RESPUESTAS ÉTICAS - MEDELLÍN")
    print("="*70)
    print(f"✅ Categorías permitidas: {', '.join(ALLOWED_CATEGORIES)}")
    print(f"📊 Umbral de confianza: {CONFIDENCE_THRESHOLD:.0%}")
    print(f"🛡️  Filtros de seguridad: ACTIVOS")
    print(f"   • Detección de violencia")
    print(f"   • Detección de actividades ilegales")
    print(f"   • Detección de discriminación")
    print(f"   • Protección de temas sensibles")
    print(f"🏙️  Enfoque: Local (Medellín, Colombia)")
    print(f"💡 Respuestas específicas: predial, denuncias, metro, bibliotecas")
    print("="*70 + "\n")