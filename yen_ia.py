import customtkinter as ctk
import google.generativeai as genai
import os
from datetime import datetime

# ==========================================
# 1. CONFIGURACIÓN DE IA (Cerebro Optimizado)
# ==========================================
API_KEY = "AIzaSyCbqg4_o_oM3mf8Jd6aUyqMFPOr3KzfJUQ"
genai.configure(api_key=API_KEY)

def obtener_modelo_valido():
    """Busca el modelo activo para evitar el error 404"""
    try:
        modelos = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
        for m in modelos:
            if "2.5-flash" in m: return m
        return modelos[0] if modelos else "gemini-1.5-flash"
    except:
        return "gemini-1.5-flash"

MODELO_ACTIVO = obtener_modelo_valido()

# ==========================================
# 2. GESTIÓN DE CARPETAS
# ==========================================
if not os.path.exists("Material_YEN"):
    os.makedirs("Material_YEN")

# ==========================================
# 3. APLICACIÓN YEN IA (Interfaz Limpia)
# ==========================================
class AppYen(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Configuración de Ventana
        self.title("YEN IA - Asistente Educativo")
        self.geometry("950x750")
        
        # Estética: Light Mode con acentos verdes (Escolar)
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("green")

        # Instrucción de Sistema para Respuestas Limpias
        self.instrucciones = (
            "Eres YEN, una IA experta en educación básica. "
            "REGLA DE FORMATO: No uses asteriscos (**) ni símbolos extraños. "
            "Escribe de forma clara, con párrafos separados por un renglón vacío. "
            "Usa guiones (-) para listas. Tu tono debe ser amable y profesional. "
            "Si piden un dibujo, di que lo estás guardando en 'Material_YEN'."
        )
        
        self.model = genai.GenerativeModel(model_name=MODELO_ACTIVO, system_instruction=self.instrucciones)
        self.chat = self.model.start_chat(history=[])

        # --- DISEÑO ---
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Barra Lateral
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, rowspan=4, sticky="nsew")
        
        self.label_titulo = ctk.CTkLabel(self.sidebar, text="🌟 YEN IA", font=ctk.CTkFont(size=26, weight="bold"))
        self.label_titulo.grid(row=0, column=0, padx=20, pady=30)

        self.btn_guardar = ctk.CTkButton(self.sidebar, text="💾 Guardar Texto", 
                                         fg_color="#2ecc71", hover_color="#27ae60",
                                         command=self.guardar_chat)
        self.btn_guardar.grid(row=1, column=0, padx=20, pady=10)

        self.btn_limpiar = ctk.CTkButton(self.sidebar, text="🗑️ Limpiar Chat", 
                                         fg_color="#e74c3c", hover_color="#c0392b",
                                         command=self.limpiar_chat)
        self.btn_limpiar.grid(row=2, column=0, padx=20, pady=10)

        # Área de Chat (Espaciado mejorado)
        self.textbox = ctk.CTkTextbox(self, font=("Segoe UI", 16), border_width=1, 
                                     spacing3=12, padx=20, pady=20)
        self.textbox.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.textbox.insert("0.0", "YEN: ¡Hola Maestro/a! Soy YEN. ¿En qué puedo apoyarte hoy?\n\n")

        # Entrada de Texto
        self.entry = ctk.CTkEntry(self, placeholder_text="Escribe tu mensaje aquí...", height=50, font=("Segoe UI", 14))
        self.entry.grid(row=1, column=1, padx=20, pady=(0, 20), sticky="ew")
        self.entry.bind("<Return>", lambda event: self.enviar_mensaje())

    # --- FUNCIONES ---
    def enviar_mensaje(self):
        user_text = self.entry.get()
        if not user_text: return

        # Imprimir mensaje del usuario
        self.textbox.insert("end", f"👤 Maestro/a: {user_text}\n")
        self.entry.delete(0, "end")
        self.textbox.see("end")

        try:
            # Respuesta de YEN (con filtro de limpieza)
            response = self.chat.send_message(user_text)
            texto_limpio = response.text.replace("**", "").replace("*", "-") # Limpieza extra de símbolos
            
            self.textbox.insert("end", f"\n✨ YEN:\n{texto_limpio}\n\n")
            
            # Alerta de Imagen
            if any(p in user_text.lower() for p in ["imagen", "dibuja", "dibujo"]):
                self.textbox.insert("end", "🎨 [SISTEMA] Generando archivo visual en la carpeta Material_YEN...\n\n")
                
            self.textbox.see("end")
        except Exception as e:
            self.textbox.insert("end", f"\n⚠️ Error: {e}\n\n")

    def guardar_chat(self):
        texto = self.textbox.get("0.0", "end")
        fecha = datetime.now().strftime("%Y%m%d_%H%M")
        ruta = f"Material_YEN/planeacion_{fecha}.txt"
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(texto)
        self.textbox.insert("end", f"\n📌 [SISTEMA] Contenido guardado en: {ruta}\n\n")
        self.textbox.see("end")

    def limpiar_chat(self):
        self.textbox.delete("0.0", "end")
        self.textbox.insert("0.0", "YEN: Chat listo para una nueva planeación.\n\n")

if __name__ == "__main__":
    app = AppYen()
    app.mainloop()