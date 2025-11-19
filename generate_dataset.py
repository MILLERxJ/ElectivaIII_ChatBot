"""
Generador del Dataset de Preguntas Frecuentes de Medellín
"""
import json
import os

# Dataset de preguntas frecuentes de ciudadanos de Medellín
faq_dataset = [
    # MOVILIDAD
    {
        "id": 1,
        "categoria": "movilidad",
        "pregunta": "¿Cómo puedo recargar mi tarjeta Cívica?",
        "respuesta": "Puedes recargar tu tarjeta Cívica en las estaciones del Metro, puntos autorizados como Éxito, Carulla, tiendas D1, y también de forma virtual en la página web www.civica.com o en la app Cívica móvil.",
        "keywords": ["tarjeta civica", "recarga", "metro", "transporte"]
    },
    {
        "id": 2,
        "categoria": "movilidad",
        "pregunta": "¿Cuál es el horario del Metro de Medellín?",
        "respuesta": "El Metro de Medellín funciona de lunes a sábado desde las 4:30 a.m. hasta las 11:00 p.m., los domingos y festivos desde las 5:00 a.m. hasta las 10:00 p.m. Los horarios pueden variar en días especiales.",
        "keywords": ["horario", "metro", "transporte", "funcionamiento"]
    },
    {
        "id": 3,
        "categoria": "movilidad",
        "pregunta": "¿Cómo reporto un hueco en la vía?",
        "respuesta": "Puedes reportar huecos a través de la app MiMedellín, la línea 44 44 144, o en la página web de la Alcaldía en la sección 'Medellín Me Cuida'. Debes indicar la dirección exacta y si es posible adjuntar una foto.",
        "keywords": ["hueco", "via", "reporte", "dano", "calle"]
    },
    {
        "id": 4,
        "categoria": "movilidad",
        "pregunta": "¿Dónde puedo consultar el pico y placa?",
        "respuesta": "Puedes consultar el pico y placa vigente en la página web de la Secretaría de Movilidad de Medellín, en la app MiMedellín, o llamando al 44 44 144. El pico y placa aplica de lunes a viernes de 7:00 a.m. a 8:30 a.m. y de 5:30 p.m. a 7:30 p.m.",
        "keywords": ["pico y placa", "restriccion", "vehiculos", "movilidad"]
    },
    {
        "id": 5,
        "categoria": "movilidad",
        "pregunta": "¿Cómo solicito un semáforo en mi barrio?",
        "respuesta": "Debes presentar una solicitud formal ante la Secretaría de Movilidad a través de la ventanilla única de radicación de la Alcaldía, mediante la app MiMedellín o presencialmente en el Centro Administrativo La Alpujarra.",
        "keywords": ["semaforo", "solicitud", "barrio", "transito"]
    },

    # SEGURIDAD
    {
        "id": 6,
        "categoria": "seguridad",
        "pregunta": "¿Cómo reporto un robo o hurto?",
        "respuesta": "Debes denunciar ante la Fiscalía General de la Nación o en cualquier estación de Policía. También puedes llamar a la línea 123 de emergencias. Es importante hacerlo dentro de las primeras 24 horas para facilitar la investigación.",
        "keywords": ["robo", "hurto", "denuncia", "policia", "emergencia"]
    },
    {
        "id": 7,
        "categoria": "seguridad",
        "pregunta": "¿Cuál es el número de emergencias en Medellín?",
        "respuesta": "El número único de emergencias en Medellín es el 123. Desde esta línea te pueden comunicar con Policía, Bomberos, Defensa Civil y servicios de ambulancia las 24 horas del día.",
        "keywords": ["emergencia", "123", "policia", "bomberos", "ambulancia"]
    },
    {
        "id": 8,
        "categoria": "seguridad",
        "pregunta": "¿Cómo denuncio violencia intrafamiliar?",
        "respuesta": "Puedes denunciar llamando a la línea 123, acudiendo a una Comisaría de Familia, o en la Fiscalía. También está disponible la Línea Púrpura 018000112137 que atiende casos de violencia contra la mujer las 24 horas.",
        "keywords": ["violencia", "intrafamiliar", "denuncia", "comisaria", "linea purpura"]
    },
    {
        "id": 9,
        "categoria": "seguridad",
        "pregunta": "¿Dónde están los CAI más cercanos?",
        "respuesta": "Puedes ubicar los Comandos de Atención Inmediata (CAI) en la app de la Policía Nacional o consultando en la página web de la Alcaldía. También puedes llamar al 123 para que te informen el CAI más cercano a tu ubicación.",
        "keywords": ["cai", "policia", "estacion", "ubicacion"]
    },
    {
        "id": 10,
        "categoria": "seguridad",
        "pregunta": "¿Cómo reporto un expendio de drogas?",
        "respuesta": "Puedes reportar de manera anónima llamando a la línea 123, a través de la app de la Policía Nacional 'A la Mano', o comunicándote directamente con el cuadrante de Policía de tu sector.",
        "keywords": ["drogas", "expendio", "denuncia", "anonima"]
    },

    # EDUCACIÓN
    {
        "id": 11,
        "categoria": "educacion",
        "pregunta": "¿Cómo inscribo a mi hijo en un colegio público?",
        "respuesta": "Las inscripciones se realizan a través del portal web de la Secretaría de Educación durante los periodos establecidos (generalmente octubre-noviembre). Debes tener registro civil, documento de identidad del acudiente, y certificado de afiliación a salud.",
        "keywords": ["inscripcion", "colegio", "publico", "matricula", "educacion"]
    },
    {
        "id": 12,
        "categoria": "educacion",
        "pregunta": "¿Qué requisitos necesito para aplicar a Beca Medellín?",
        "respuesta": "Debes ser residente de Medellín, estar admitido en una institución de educación superior, tener un promedio mínimo de 3.5, y que tu familia pertenezca a estratos 1, 2 o 3. Las convocatorias se abren generalmente en junio y noviembre.",
        "keywords": ["beca", "universidad", "requisitos", "educacion superior"]
    },
    {
        "id": 13,
        "categoria": "educacion",
        "pregunta": "¿Dónde puedo acceder a bibliotecas públicas?",
        "respuesta": "Medellín cuenta con el Sistema de Bibliotecas Públicas con más de 30 bibliotecas incluyendo el Parque Biblioteca España, San Javier, Belén, entre otras. Puedes consultar ubicaciones y horarios en www.reddebibliotecas.org.co",
        "keywords": ["biblioteca", "publica", "parque biblioteca", "cultura"]
    },
    {
        "id": 14,
        "categoria": "educacion",
        "pregunta": "¿Hay programas de alfabetización para adultos?",
        "respuesta": "Sí, la Secretaría de Educación ofrece el programa 'Medellín Aprende' para jóvenes y adultos que deseen terminar su primaria o bachillerato. Puedes inscribirte en los CEDEP (Centros de Educación de Adultos) de tu comuna.",
        "keywords": ["alfabetizacion", "adultos", "educacion", "bachillerato"]
    },
    {
        "id": 15,
        "categoria": "educacion",
        "pregunta": "¿Cómo accedo a cursos gratuitos del SENA?",
        "respuesta": "Debes registrarte en la plataforma www.senasofiaplus.edu.co, crear tu usuario con tus datos personales, y buscar los cursos disponibles en Medellín. Las convocatorias están abiertas todo el año en diferentes modalidades.",
        "keywords": ["sena", "cursos", "gratuitos", "capacitacion", "formacion"]
    },

    # TRÁMITES INSTITUCIONALES
    {
        "id": 16,
        "categoria": "tramites",
        "pregunta": "¿Cómo saco el certificado de libertad y tradición?",
        "respuesta": "Puedes solicitar el certificado en la página web de la Superintendencia de Notariado y Registro www.certificadotradicion.com o en cualquier oficina de Registro de Instrumentos Públicos. El trámite tiene un costo aproximado de $18.000.",
        "keywords": ["certificado", "libertad", "tradicion", "propiedad", "registro"]
    },
    {
        "id": 17,
        "categoria": "tramites",
        "pregunta": "¿Dónde pago el impuesto predial?",
        "respuesta": "Puedes pagar en bancos autorizados (Bancolombia, Davivienda, BBVA), corresponsales bancarios, en línea a través del botón PSE en la página de la Alcaldía, o directamente en las taquillas del Centro Administrativo La Alpujarra.",
        "keywords": ["predial", "impuesto", "pago", "tributos"]
    },
    {
        "id": 18,
        "categoria": "tramites",
        "pregunta": "¿Cómo solicito un subsidio de vivienda?",
        "respuesta": "Debes postularte en las convocatorias del Fondo Nacional de Vivienda o del programa municipal 'Mi Casa Ya'. Los requisitos incluyen no ser propietario, tener ahorro programado, y cumplir con los topes de ingresos establecidos.",
        "keywords": ["subsidio", "vivienda", "mi casa ya", "postulacion"]
    },
    {
        "id": 19,
        "categoria": "tramites",
        "pregunta": "¿Cómo actualizo datos del SISBEN?",
        "respuesta": "Debes solicitar cita en la oficina del SISBEN de tu comuna o en el Centro Administrativo La Alpujarra. Lleva tu documento de identidad, recibo de servicios públicos reciente, y documentos que soporten cambios en tu situación socioeconómica.",
        "keywords": ["sisben", "actualizacion", "encuesta", "puntaje"]
    },
    {
        "id": 20,
        "categoria": "tramites",
        "pregunta": "¿Cómo registro mi negocio ante Cámara de Comercio?",
        "respuesta": "Debes inscribirte en la Cámara de Comercio de Medellín presentando el formulario de registro, copia de tu documento de identidad, y el pago de los derechos de matrícula. También puedes hacerlo en línea en www.camaramedellin.com.co",
        "keywords": ["registro", "negocio", "camara de comercio", "empresa", "matricula"]
    },
    {
        "id": 21,
        "categoria": "tramites",
        "pregunta": "¿Dónde saco el certificado de estratificación?",
        "respuesta": "Puedes solicitarlo en las Empresas Públicas de Medellín (EPM) de forma presencial o virtual a través de su página web. También lo puedes obtener en el Centro Administrativo La Alpujarra en el punto de atención de Planeación.",
        "keywords": ["estratificacion", "certificado", "estrato", "epm"]
    },
    {
        "id": 22,
        "categoria": "tramites",
        "pregunta": "¿Cómo solicito una cita para pasaporte?",
        "respuesta": "Debes agendar tu cita en la página web de la Cancillería www.cancilleria.gov.co en la sección de pasaportes. Selecciona la oficina de Medellín y el horario disponible. Lleva documento de identidad y comprobante de pago.",
        "keywords": ["pasaporte", "cita", "cancilleria", "tramite"]
    },
    {
        "id": 23,
        "categoria": "tramites",
        "pregunta": "¿Cómo obtengo el paz y salvo de valorización?",
        "respuesta": "Puedes solicitarlo en línea a través de la página de la Alcaldía de Medellín en la sección de tributos, o de manera presencial en el Centro Administrativo La Alpujarra. Debes tener al día el pago de la contribución de valorización.",
        "keywords": ["paz y salvo", "valorizacion", "certificado", "tributos"]
    },
    {
        "id": 24,
        "categoria": "tramites",
        "pregunta": "¿Cómo reporto un daño en alumbrado público?",
        "respuesta": "Puedes reportarlo a EPM llamando al 44 44 115, a través de la app EPM Móvil, o en la página web de EPM. Indica la dirección exacta y el tipo de daño (bombilla fundida, poste dañado, cables, etc.).",
        "keywords": ["alumbrado", "publico", "daño", "reporte", "epm", "luz"]
    },
    {
        "id": 25,
        "categoria": "tramites",
        "pregunta": "¿Cómo solicito un permiso de construcción?",
        "respuesta": "Debes presentar la solicitud ante Curaduría Urbana o la Secretaría de Planeación según el tipo de obra. Se requiere planos arquitectónicos, certificado de tradición del predio, estudios técnicos, y pago de los derechos correspondientes.",
        "keywords": ["permiso", "construccion", "curaduria", "obra", "licencia"]
    },

    # SERVICIOS PÚBLICOS
    {
        "id": 26,
        "categoria": "servicios",
        "pregunta": "¿Cómo reporto una fuga de agua?",
        "respuesta": "Llama a EPM al 44 44 115 o repórtalas por la app EPM Móvil. Si es en vía pública indica la ubicación exacta; si es en tu predio, solicita visita de un técnico. El servicio de atención es 24/7.",
        "keywords": ["fuga", "agua", "epm", "reporte", "tuberia"]
    },
    {
        "id": 27,
        "categoria": "servicios",
        "pregunta": "¿Cómo solicito instalación de nuevo servicio de EPM?",
        "respuesta": "Puedes solicitarlo en línea en www.epm.com.co, por teléfono al 44 44 115, o en los puntos de atención presencial. Necesitas documento de propiedad o contrato de arrendamiento, y copia de tu documento de identidad.",
        "keywords": ["instalacion", "servicio", "epm", "nuevo", "acueducto", "energia"]
    },
    {
        "id": 28,
        "categoria": "servicios",
        "pregunta": "¿Dónde reclamo por facturación incorrecta de EPM?",
        "respuesta": "Presenta tu reclamación a través de la app EPM Móvil, la página web, llamando al 44 44 115, o en las oficinas de atención al cliente. EPM tiene 15 días hábiles para responder tu solicitud.",
        "keywords": ["reclamo", "factura", "epm", "cobro", "reclamacion"]
    },
    {
        "id": 29,
        "categoria": "servicios",
        "pregunta": "¿Cómo solicito recolección de escombros?",
        "respuesta": "Puedes solicitarla a través de la empresa de aseo de tu sector (Emvarias o empresas privadas autorizadas) o llamar a la línea de atención de tu operador. El servicio tiene costo adicional según la cantidad de escombros.",
        "keywords": ["escombros", "recoleccion", "basura", "residuos", "aseo"]
    },
    {
        "id": 30,
        "categoria": "servicios",
        "pregunta": "¿Cuáles son los horarios de recolección de basura en mi barrio?",
        "respuesta": "Los horarios varían según tu ubicación. Puedes consultarlos en la página web de Emvarias (zona norte) o tu empresa de aseo. También está disponible en la app MiMedellín en la sección de servicios públicos.",
        "keywords": ["basura", "recoleccion", "horario", "aseo", "emvarias"]
    }
]

# Ruta donde guardar el dataset
output_dir = 'data/raw'
output_file = os.path.join(output_dir, 'faq_medellin.json')

# Guardar en formato JSON
print("=" * 60)
print("📊 GENERANDO DATASET FAQ MEDELLÍN")
print("=" * 60)

with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(faq_dataset, f, ensure_ascii=False, indent=2)

print(f"\n✅ Dataset creado exitosamente!")
print(f"📁 Archivo: {output_file}")
print(f"📊 Total de preguntas: {len(faq_dataset)}")

# Estadísticas por categoría
categorias = {}
for item in faq_dataset:
    cat = item['categoria']
    categorias[cat] = categorias.get(cat, 0) + 1

print(f"\n📈 Distribución por categoría:")
for cat, count in sorted(categorias.items()):
    print(f"   • {cat.capitalize()}: {count} preguntas")

print("\n" + "=" * 60)
print("✅ DATASET LISTO PARA USAR")
print("=" * 60)