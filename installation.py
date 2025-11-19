import sys

print("=" * 60)
print("🔍 VERIFICACIÓN COMPLETA DE INSTALACIÓN")
print("=" * 60)

print(f"\n✅ Python version: {sys.version}\n")

# Lista de bibliotecas a verificar
libraries = [
    ('numpy', 'np'),
    ('pandas', 'pd'),
    ('sklearn', None),
    ('matplotlib', None),
    ('seaborn', 'sns'),
    ('tensorflow', 'tf'),
    ('torch', None),
    ('transformers', None),
    ('nltk', None),
    ('flask', None),
    ('fastapi', None)
]

installed = []
missing = []

for lib_name, alias in libraries:
    try:
        if alias:
            exec(f"import {lib_name} as {alias}")
            version = eval(f"{alias}.__version__")
        else:
            exec(f"import {lib_name}")
            version = eval(f"{lib_name}.__version__")

        print(f"✅ {lib_name:15} {version}")
        installed.append(lib_name)
    except ImportError:
        print(f"❌ {lib_name:15} NO INSTALADO")
        missing.append(lib_name)
    except AttributeError:
        print(f"⚠️  {lib_name:15} instalado (sin versión)")
        installed.append(lib_name)

print("\n" + "=" * 60)
print(f"📊 RESUMEN: {len(installed)}/{len(libraries)} bibliotecas instaladas")
print("=" * 60)

if missing:
    print(f"\n⚠️  Faltan por instalar: {', '.join(missing)}")
else:
    print("\n🎉 ¡TODAS LAS BIBLIOTECAS ESTÁN INSTALADAS!")

# Probar BERT
print("\n" + "=" * 60)
print("🤖 PROBANDO BERT EN ESPAÑOL (BETO)")
print("=" * 60)

try:
    from transformers import BertTokenizer

    print("\n⏳ Descargando BETO (primera vez puede tardar)...")
    tokenizer = BertTokenizer.from_pretrained('dccuchile/bert-base-spanish-wwm-uncased')

    texto = "¿Cómo puedo recargar mi tarjeta Cívica en Medellín?"
    tokens = tokenizer.encode(texto, return_tensors='pt')

    print(f"✅ BETO cargado exitosamente!")
    print(f"📝 Texto de prueba: '{texto}'")
    print(f"🔢 Tokens generados: {tokens.shape[1]}")
    print("\n🎉 ¡BERT FUNCIONA CORRECTAMENTE!")

except Exception as e:
    print(f"❌ Error: {e}")

print("\n" + "=" * 60)