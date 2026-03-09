import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import google.generativeai as genai

app = Flask(__name__)
# Permitimos CORS para que tu HTML (dominio externo) pueda consultar a este Python
CORS(app)

# ==========================================
# 1. CONFIGURACIÓN DE IA
# ==========================================
# Se intenta leer de las variables de entorno de Render, si no existe, usa tu clave directamente.
API_KEY = os.environ.get("GEMINI_API_KEY", "AIzaSyCbqg4_o_oM3mf8Jd6aUyqMFPOr3KzfJUQ") 
genai.configure(api_key=API_KEY)

def obtener_modelo_valido():
    """Busca un modelo activo que soporte generación de contenido"""
    try:
        modelos = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
        # Buscamos específicamente versiones Flash que son rápidas y baratas
        for m in modelos:
            if "1.5-flash" in m: 
                return m
        return modelos[0] if modelos else "models/gemini-1.5-flash"
    except Exception as e:
        print(f"Error al listar modelos: {e}")
        return "models/gemini-1.5-flash"

MODELO_ACTIVO = obtener_modelo_valido()

# Configuración de YEN (Instrucciones del Sistema)
instrucciones = (
    "Eres YEN, una IA experta en educación básica. "
    "REGLA DE FORMATO: No uses asteriscos (**) ni símbolos extraños. "
    "Escribe de forma clara, con párrafos separados por un renglón vacío. "
    "Usa guiones (-) para listas. Tu tono debe ser amable y profesional."
)

model = genai.GenerativeModel(
    model_name=MODELO_ACTIVO, 
    system_instruction=instrucciones
)

# ==========================================
# 2. RUTAS DEL SERVIDOR
# ==========================================

@app.route('/')
def home():
    return "Servidor de YEN IA activo y funcionando correctamente.", 200

@app.route('/preguntar', methods=['POST'])
def preguntar():
    try:
        data = request.json
        mensaje_usuario = data.get("mensaje", "")
        
        if not mensaje_usuario:
            return jsonify({"error": "No se recibió ningún mensaje"}), 400
            
        # Generar contenido usando Gemini
        response = model.generate_content(mensaje_usuario)
        
        # Limpieza de símbolos para asegurar que el formato de YEN sea impecable
        texto_limpio = response.text.replace("**", "").replace("*", "-")
        
        return jsonify({"respuesta": texto_limpio})
    
    except Exception as e:
        print(f"❌ Error en la petición: {e}")
        return jsonify({"error": str(e)}), 500

# ==========================================
# 3. LANZAMIENTO PARA PRODUCCIÓN
# ==========================================
if __name__ == '__main__':
    # Render asigna el puerto mediante la variable de entorno PORT
    puerto = int(os.environ.get("PORT", 5000))
    # host='0.0.0.0' es fundamental para que el servidor sea visible en internet
    print(f"🚀 Servidor de YEN IA iniciando en el puerto {puerto}...")
    app.run(host='0.0.0.0', port=puerto)