import time
import datetime
import pytz
import re
import streamlit as st
import threading
import subprocess
import pandas as pd
import os
import winsound
import json

# === PERSISTENCIA DE DATOS ENTRE PESTAÑAS ===
def guardar_maquinas(maquinas):
    """Guarda las máquinas en un archivo JSON"""
    try:
        datos = []
        for m in maquinas:
            datos.append({
                'numero': m.numero,
                'conductor': m.conductor,
                'hora_salida': m.hora_salida,
                'minutos_alerta': m.minutos_alerta,
                'sonido_alerta': m.sonido_alerta,
                'sonido_salida': m.sonido_salida,
                'sonido_llegada': m.sonido_llegada,
                'hora_llegada': m.hora_llegada,
                'hora_alerta_previa': m.hora_alerta_previa,
                'salida_notificada': m.salida_notificada,
                'llegada_notificada': m.llegada_notificada,
                'alerta_previa_notificada': m.alerta_previa_notificada,
                'sonido_alerta_reproducido': m.sonido_alerta_reproducido,
                'sonido_salida_reproducido': m.sonido_salida_reproducido,
                'sonido_llegada_reproducido': m.sonido_llegada_reproducido
            })
        with open('maquinas_data.json', 'w', encoding='utf-8') as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Error guardando máquinas: {e}")

def cargar_maquinas():
    """Carga las máquinas desde el archivo JSON"""
    try:
        if os.path.exists('maquinas_data.json'):
            with open('maquinas_data.json', 'r', encoding='utf-8') as f:
                datos = json.load(f)
            
            maquinas = []
            for item in datos:
                maquina = Maquina(
                    item['numero'],
                    item['conductor'],
                    item['hora_salida'],
                    item.get('minutos_alerta', 1),
                    item.get('sonido_alerta', "AlertaLarga"),
                    item.get('sonido_salida', "Notification"),
                    item.get('sonido_llegada', "LlegadaLarga")
                )
                # Restaurar estados
                maquina.hora_llegada = item.get('hora_llegada', maquina.hora_llegada)
                maquina.hora_alerta_previa = item.get('hora_alerta_previa', maquina.hora_alerta_previa)
                maquina.salida_notificada = item.get('salida_notificada', False)
                maquina.llegada_notificada = item.get('llegada_notificada', False)
                maquina.alerta_previa_notificada = item.get('alerta_previa_notificada', False)
                maquina.sonido_alerta_reproducido = item.get('sonido_alerta_reproducido', False)
                maquina.sonido_salida_reproducido = item.get('sonido_salida_reproducido', False)
                maquina.sonido_llegada_reproducido = item.get('sonido_llegada_reproducido', False)
                
                maquinas.append(maquina)
            
            return maquinas
        return []
    except Exception as e:
        print(f"Error cargando máquinas: {e}")
        return []

# === CONFIGURACIÓN DE ESTILOS Y COLORES MEJORADOS ===
st.set_page_config(
    page_title="Sistema Gestión Flota L22", 
    page_icon="🚌", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Aplicar estilos CSS personalizados MEJORADOS
st.markdown("""
<style>
    /* COLORES PRINCIPALES MEJORADOS - AZULES MÁS SUAVES */
    :root {
        --primary-color: #1E40AF;
        --secondary-color: #3B82F6;
        --accent-color: #10B981;
        --warning-color: #F59E0B;
        --danger-color: #EF4444;
        --background-color: #F0F9FF;
        --card-background: #FFFFFF;
        --text-primary: #1E293B;
        --text-secondary: #475569;
        --border-color: #E2E8F0;
    }
    
    /* FONDO PRINCIPAL MEJORADO - AZUL MUY SUAVE */
    .stApp {
        background: linear-gradient(135deg, #E0F2FE 0%, #DBEAFE 50%, #E0E7FF 100%);
        background-attachment: fixed;
    }
    
    /* CONTENEDOR PRINCIPAL */
    .main .block-container {
        background-color: var(--card-background);
        border-radius: 16px;
        padding: 2.5rem;
        margin-top: 1rem;
        margin-bottom: 1rem;
        box-shadow: 0 8px 30px rgba(0,0,0,0.08);
        border: 1px solid var(--border-color);
    }
    
    /* BARRA LATERAL MEJORADA */
    .css-1d391kg, .css-1lcbmhc {
        background: linear-gradient(180deg, #1E3A8A 0%, #2563EB 100%);
    }
    
    .css-1d391kg h1, .css-1d391kg h2, .css-1d391kg h3,
    .css-1d391kg .stMarkdown, .css-1d391kg .stMarkdown p {
        color: white !important;
    }
    
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #1E3A8A 0%, #2563EB 100%);
    }
    
    /* TÍTULOS MEJORADOS */
    h1 {
        color: var(--primary-color) !important;
        font-weight: 700 !important;
        border-bottom: 3px solid var(--secondary-color);
        padding-bottom: 0.5rem;
        margin-bottom: 1.5rem !important;
        text-align: center;
        font-size: 2.8rem !important;
    }
    
    h2 {
        color: var(--primary-color) !important;
        font-weight: 600 !important;
        margin-top: 1.5rem !important;
        border-left: 4px solid var(--secondary-color);
        padding-left: 1rem;
    }
    
    h3 {
        color: var(--secondary-color) !important;
        font-weight: 500 !important;
    }
    
    /* TARJETAS Y EXPANDERS MEJORADOS */
    .stExpander {
        background-color: var(--card-background);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        margin-bottom: 1rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    
    .streamlit-expanderHeader {
        background: linear-gradient(90deg, #1E40AF 0%, #3B82F6 100%) !important;
        color: white !important;
        border-radius: 12px 12px 0 0 !important;
        font-weight: 600;
        font-size: 1.1rem;
    }
    
    /* BOTONES MEJORADOS */
    .stButton button {
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
        border: none !important;
    }
    
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.15);
    }
    
    /* PESTAÑAS MEJORADAS */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #F8FAFC;
        padding: 8px;
        border-radius: 12px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: #F1F5F9 !important;
        border-radius: 8px !important;
        padding: 12px 24px !important;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, #1E40AF 0%, #3B82F6 100%) !important;
        color: white !important;
        box-shadow: 0 2px 8px rgba(30, 64, 175, 0.3);
    }
    
    /* TABLAS MEJORADAS */
    .dataframe {
        border-radius: 12px !important;
        overflow: hidden !important;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08) !important;
        border: 1px solid var(--border-color) !important;
    }
    
    .dataframe thead th {
        background: linear-gradient(90deg, #1E40AF 0%, #3B82F6 100%) !important;
        color: white !important;
        font-weight: 600 !important;
        font-size: 0.95rem;
    }
    
    /* ALERTAS Y MENSAJES MEJORADOS */
    .stAlert {
        border-radius: 12px;
        border-left: 6px solid;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
    }
    
    .stAlert [data-testid="stMarkdownContainer"] {
        font-weight: 500;
    }
    
    /* SLIDERS Y SELECTBOX MEJORADOS */
    .stSlider, .stSelectbox {
        margin-bottom: 1rem;
    }
    
    .stSlider div div div div {
        background-color: var(--secondary-color) !important;
    }
    
    /* RELOJ MEJORADO */
    #clock {
        background: linear-gradient(135deg, #1E40AF 0%, #3B82F6 100%);
        color: white !important;
        padding: 20px;
        border-radius: 16px;
        text-align: center;
        font-family: 'Courier New', monospace;
        font-weight: bold;
        box-shadow: 0 8px 25px rgba(30, 64, 175, 0.3);
        font-size: 2rem;
        margin: 1rem 0;
    }
    
    /* RELOJ FULLSCREEN COMPACTO */
    #clock-fullscreen {
        background: linear-gradient(135deg, #1E40AF 0%, #3B82F6 100%);
        color: white !important;
        padding: 15px;
        border-radius: 12px;
        text-align: center;
        font-family: 'Courier New', monospace;
        font-weight: bold;
        box-shadow: 0 6px 20px rgba(30, 64, 175, 0.3);
        font-size: 1.8rem;
        margin: 0.5rem 0;
        border: 2px solid white;
        min-height: auto;
    }
    
    /* ESTADOS DE MÁQUINAS MEJORADOS */
    .estado-pendiente { color: #F59E0B; font-weight: bold; }
    .estado-alerta { color: #EF4444; font-weight: bold; }
    .estado-ruta { color: #3B82F6; font-weight: bold; }
    .estado-llegada { color: #10B981; font-weight: bold; }
    
    /* FOOTER MEJORADO */
    .footer {
        background: linear-gradient(90deg, #1E40AF 0%, #3B82F6 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 16px;
        margin-top: 2rem;
        text-align: center;
        box-shadow: 0 4px 15px rgba(30, 64, 175, 0.2);
    }
    
    /* TEXTO DEL SUBTÍTULO MEJORADO */
    .subtitle {
        background: linear-gradient(90deg, #1E40AF 0%, #3B82F6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: 600;
        font-size: 1.4rem;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    /* MEJORAS EN FORMULARIOS */
    .stTextInput input, .stSelectbox select {
        border-radius: 8px !important;
        border: 2px solid #E2E8F0 !important;
    }
    
    .stTextInput input:focus, .stSelectbox select:focus {
        border-color: var(--secondary-color) !important;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1) !important;
    }
    
    /* BADGES PARA ESTADOS */
    .badge {
        padding: 4px 12px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.85rem;
    }
    
    .badge-success { background: #D1FAE5; color: #065F46; }
    .badge-warning { background: #FEF3C7; color: #92400E; }
    .badge-danger { background: #FEE2E2; color: #991B1B; }
    .badge-info { background: #DBEAFE; color: #1E40AF; }
    
    /* BOTÓN FULLSCREEN MEJORADO */
    .fullscreen-btn {
        background: linear-gradient(135deg, #10B981 0%, #059669 100%) !important;
        color: white !important;
        border: 2px solid white !important;
        font-weight: bold !important;
    }
    
    .fullscreen-btn:hover {
        transform: scale(1.05) !important;
        box-shadow: 0 8px 25px rgba(16, 185, 129, 0.4) !important;
    }
    
    /* ESTILO ESPECÍFICO PARA VISTA COMPLETA */
    .fullscreen-view {
        margin-top: 1rem;
        padding: 0 !important;
    }
    
    .fullscreen-table {
        max-height: 70vh !important;
        overflow-y: auto !important;
    }
</style>
""", unsafe_allow_html=True)

# === CLASES MODIFICADAS PARA ORDEN AUTOMÁTICO ===
class Maquina:
    def __init__(self, numero, conductor, hora_salida, minutos_alerta=1, sonido_alerta="AlertaLarga", sonido_salida="Submarine", sonido_llegada="LlegadaLarga"):
        self.numero = numero
        self.conductor = conductor
        self.hora_salida = hora_salida
        self.minutos_alerta = minutos_alerta
        self.sonido_alerta = sonido_alerta
        self.sonido_salida = sonido_salida
        self.sonido_llegada = sonido_llegada
        try:
            hora_dt = datetime.datetime.strptime(hora_salida, "%H:%M")
            hora_llegada_dt = hora_dt + datetime.timedelta(minutes=73)
            self.hora_llegada = hora_llegada_dt.strftime("%H:%M")
            hora_alerta_dt = hora_dt - datetime.timedelta(minutes=minutos_alerta)
            self.hora_alerta_previa = hora_alerta_dt.strftime("%H:%M")
        except ValueError:
            self.hora_llegada = "Error"
            self.hora_alerta_previa = "Error"
        self.salida_notificada = False
        self.llegada_notificada = False
        self.alerta_previa_notificada = False
        self.sonido_alerta_reproducido = False
        self.sonido_salida_reproducido = False
        self.sonido_llegada_reproducido = False

class SistemaMaquinas:
    def __init__(self):
        self.maquinas = cargar_maquinas()  # ← CAMBIO: Cargar desde archivo
        try:
            self.zona_horaria = pytz.timezone('America/Santiago')
        except pytz.UnknownTimeZoneError:
            self.zona_horaria = pytz.utc
        self.actualizar_hora()
        self.alertas_activas = []
    
    def guardar_estado(self):
        """Guarda el estado actual de las máquinas"""
        guardar_maquinas(self.maquinas)
    
    def actualizar_hora(self):
        ahora = datetime.datetime.now(self.zona_horaria)
        self.hora_actual = ahora.strftime("%H:%M:%S")
        self.hora_actual_simple = ahora.strftime("%H:%M")
        self.fecha_actual = ahora.strftime("%d/%m/%Y")
        self.hora_actual_dt = ahora
        self.segundos_actual = ahora.timestamp()
    
    def validar_numero_maquina(self, numero):
        if not numero.strip():
            raise ValueError("El número de máquina no puede estar vacío")
        return numero
    
    def validar_nombre_conductor(self, conductor):
        if not conductor.strip():
            raise ValueError("El nombre del conductor no puede estar vacío")
        if not re.match(r'^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s\-]+$', conductor):
            raise ValueError("El nombre debe contener solo letras y espacios")
        return conductor.strip()
    
    def validar_hora(self, hora_str):
        if not re.match(r'^\d{1,2}:\d{2}$', hora_str):
            raise ValueError("Formato debe ser HH:MM")
        horas, minutos = map(int, hora_str.split(':'))
        if horas < 0 or horas > 23 or minutos < 0 or minutos > 59:
            raise ValueError("Hora inválida (00-23:00-59)")
        return hora_str
    
    def ordenar_maquinas(self):
        """Ordena automáticamente las máquinas por hora de salida"""
        try:
            self.maquinas.sort(key=lambda x: datetime.datetime.strptime(x.hora_salida, "%H:%M"))
        except ValueError:
            # Si hay error en el formato, mantener el orden actual
            pass
    
    def agregar_maquina(self, numero, conductor, hora_salida, minutos_alerta=1, sonido_alerta="AlertaLarga", sonido_salida="Notification", sonido_llegada="LlegadaLarga"):
        try:
            numero = self.validar_numero_maquina(numero)
            conductor = self.validar_nombre_conductor(conductor)
            hora_salida = self.validar_hora(hora_salida)
            
            # ✅ PERMITIR MÚLTIPLES REGISTROS - Solo verificar conflictos de horario
            hora_salida_nueva = datetime.datetime.strptime(hora_salida, "%H:%M")
            
            for maquina_existente in self.maquinas:
                if maquina_existente.numero == numero:
                    try:
                        hora_llegada_existente = datetime.datetime.strptime(maquina_existente.hora_llegada, "%H:%M")
                        
                        # Verificar si la nueva salida es ANTES de que llegue la existente
                        if hora_salida_nueva <= hora_llegada_existente:
                            return False, f"❌ Máquina {numero} tiene llegada programada a las {maquina_existente.hora_llegada}. La nueva salida debe ser posterior a las {maquina_existente.hora_llegada}."
                            
                    except ValueError:
                        # Si hay error en el formato, permitir el registro
                        pass
            
            nueva_maquina = Maquina(numero, conductor, hora_salida, minutos_alerta, sonido_alerta, sonido_salida, sonido_llegada)
            self.maquinas.append(nueva_maquina)
            
            # ✅ ORDENAR AUTOMÁTICAMENTE después de agregar
            self.ordenar_maquinas()
            
            # ✅ FORZAR CÁLCULO INMEDIATO DE FRECUENCIAS
            self.calcular_frecuencias()
            
            self.guardar_estado()  # ← AGREGAR: Guardar después de agregar
            
            return True, f"✅ Máquina {numero} registrada para salida a las {hora_salida}!"
        
        except ValueError as e:
            return False, f"Error: {e}"
    
    def eliminar_maquina(self, numero):
        for i, maquina in enumerate(self.maquinas):
            if maquina.numero == numero:
                self.maquinas.pop(i)
                # Recalcular frecuencias después de eliminar
                self.calcular_frecuencias()
                self.guardar_estado()  # ← AGREGAR: Guardar después de eliminar
                return True, f"Máquina {numero} eliminada."
        return False, "Máquina no encontrada."

    def eliminar_todas(self):
        if len(self.maquinas) == 0:
            return False, "No hay máquinas para eliminar."
        self.maquinas.clear()
        self.guardar_estado()  # ← AGREGAR: Guardar después de eliminar todas
        return True, "Todas las máquinas eliminadas."

    def eliminar_sin_ajuste(self, numero_eliminar):
        """Elimina una máquina sin alterar las frecuencias"""
        return self.eliminar_maquina(numero_eliminar)

    def ajustar_frecuencias_eliminar(self, numero_eliminar):
        """Ajusta automáticamente las frecuencias después de eliminar una máquina"""
        # Encontrar la máquina a eliminar
        maquina_eliminar = None
        for maquina in self.maquinas:
            if maquina.numero == numero_eliminar:
                maquina_eliminar = maquina
                break
        
        if not maquina_eliminar:
            return False, "Máquina no encontrada"
        
        # Obtener índice de la máquina a eliminar
        indice_eliminar = self.maquinas.index(maquina_eliminar)
        
        # Si es la última máquina, no hay ajuste necesario
        if indice_eliminar == len(self.maquinas) - 1:
            self.eliminar_maquina(numero_eliminar)
            return True, f"Máquina {numero_eliminar} eliminada. No se requirió ajuste de frecuencias."
        
        # Si no es la última, preguntar por la nueva frecuencia deseada
        return "solicitar_frecuencia", {
            "numero_eliminar": numero_eliminar,
            "indice_eliminar": indice_eliminar,
            "hora_salida_eliminar": maquina_eliminar.hora_salida
        }

    def aplicar_ajuste_frecuencia_eliminar(self, numero_eliminar, nueva_frecuencia):
        """Aplica el ajuste de frecuencia después de eliminar una máquina"""
        try:
            frecuencia_minutos = int(nueva_frecuencia)
            
            # Encontrar máquina anterior a la eliminada
            maquina_anterior = None
            indice_eliminar = -1
            
            for i, maquina in enumerate(self.maquinas):
                if maquina.numero == numero_eliminar:
                    indice_eliminar = i
                    if i > 0:
                        maquina_anterior = self.maquinas[i-1]
                    break
            
            if indice_eliminar == -1:
                return False, "Máquina no encontrada"
            
            # Si hay máquina anterior, ajustar las horas de salida de las máquinas siguientes
            if maquina_anterior:
                hora_base = datetime.datetime.strptime(maquina_anterior.hora_salida, "%H:%M")
                
                # Recalcular horas de salida para todas las máquinas desde la posición de eliminación
                for i in range(indice_eliminar, len(self.maquinas)):
                    if i == indice_eliminar:
                        continue  # Saltar la máquina que se eliminará
                    
                    nueva_hora = hora_base + datetime.timedelta(minutes=frecuencia_minutos)
                    self.maquinas[i].hora_salida = nueva_hora.strftime("%H:%M")
                    
                    # Recalcular hora de llegada y alerta
                    try:
                        hora_dt = datetime.datetime.strptime(self.maquinas[i].hora_salida, "%H:%M")
                        hora_llegada_dt = hora_dt + datetime.timedelta(minutes=73)
                        self.maquinas[i].hora_llegada = hora_llegada_dt.strftime("%H:%M")
                        hora_alerta_dt = hora_dt - datetime.timedelta(minutes=self.maquinas[i].minutos_alerta)
                        self.maquinas[i].hora_alerta_previa = hora_alerta_dt.strftime("%H:%M")
                    except ValueError:
                        self.maquinas[i].hora_llegada = "Error"
                        self.maquinas[i].hora_alerta_previa = "Error"
                    
                    hora_base = nueva_hora
            
            # Finalmente eliminar la máquina
            self.eliminar_maquina(numero_eliminar)
            
            # ✅ ORDENAR después del ajuste
            self.ordenar_maquinas()
            
            self.guardar_estado()  # ← AGREGAR: Guardar después del ajuste
            
            return True, f"✅ Máquina {numero_eliminar} eliminada y frecuencias ajustadas a {frecuencia_minutos} minutos"
            
        except ValueError:
            return False, "Error: La frecuencia debe ser un número entero"

    def agregar_maquina_con_ajuste(self, numero, conductor, posicion, frecuencia_deseada):
        """Agrega una máquina y ajusta las frecuencias automáticamente"""
        try:
            frecuencia_minutos = int(frecuencia_deseada)
            
            if posicion < 0 or posicion > len(self.maquinas):
                return False, "Posición inválida"
            
            # Determinar hora de salida según la posición
            if len(self.maquinas) == 0:
                # Primera máquina - usar hora actual + 5 minutos como default
                hora_actual = datetime.datetime.now()
                hora_salida = (hora_actual + datetime.timedelta(minutes=5)).strftime("%H:%M")
            elif posicion == 0:
                # Insertar al inicio
                primera_maquina_hora = datetime.datetime.strptime(self.maquinas[0].hora_salida, "%H:%M")
                hora_salida = (primera_maquina_hora - datetime.timedelta(minutes=frecuencia_minutos)).strftime("%H:%M")
            elif posicion == len(self.maquinas):
                # Agregar al final
                ultima_maquina_hora = datetime.datetime.strptime(self.maquinas[-1].hora_salida, "%H:%M")
                hora_salida = (ultima_maquina_hora + datetime.timedelta(minutes=frecuencia_minutos)).strftime("%H:%M")
            else:
                # Insertar en medio
                maquina_anterior_hora = datetime.datetime.strptime(self.maquinas[posicion-1].hora_salida, "%H:%M")
                hora_salida = (maquina_anterior_hora + datetime.timedelta(minutes=frecuencia_minutos)).strftime("%H:%M")
            
            # Agregar la nueva máquina
            success, msg = self.agregar_maquina(
                numero, 
                conductor, 
                hora_salida,
                st.session_state.minutos_alerta_global,
                st.session_state.sonido_alerta_global,
                st.session_state.sonido_salida_global,
                st.session_state.sonido_llegada_global
            )
            
            if not success:
                return False, msg
            
            # Si se insertó en medio, ajustar las máquinas siguientes
            if posicion < len(self.maquinas) - 1:
                hora_base = datetime.datetime.strptime(hora_salida, "%H:%M")
                
                for i in range(posicion + 1, len(self.maquinas)):
                    nueva_hora = hora_base + datetime.timedelta(minutes=frecuencia_minutos)
                    self.maquinas[i].hora_salida = nueva_hora.strftime("%H:%M")
                    
                    # Recalcular hora de llegada y alerta
                    try:
                        hora_dt = datetime.datetime.strptime(self.maquinas[i].hora_salida, "%H:%M")
                        hora_llegada_dt = hora_dt + datetime.timedelta(minutes=73)
                        self.maquinas[i].hora_llegada = hora_llegada_dt.strftime("%H:%M")
                        hora_alerta_dt = hora_dt - datetime.timedelta(minutes=self.maquinas[i].minutos_alerta)
                        self.maquinas[i].hora_alerta_previa = hora_alerta_dt.strftime("%H:%M")
                    except ValueError:
                        self.maquinas[i].hora_llegada = "Error"
                        self.maquinas[i].hora_alerta_previa = "Error"
                    
                    hora_base = nueva_hora
            
            # ✅ ORDENAR después del ajuste
            self.ordenar_maquinas()
            
            self.guardar_estado()  # ← AGREGAR: Guardar después del ajuste
            
            return True, f"✅ Máquina {numero} agregada en posición {posicion + 1} con frecuencia de {frecuencia_minutos} minutos"
            
        except ValueError:
            return False, "Error: La frecuencia debe ser un número entero"

    def agregar_en_cola(self, numero, conductor, frecuencia_deseada):
        """Agrega una máquina al final de la cola con ajuste de frecuencia"""
        return self.agregar_maquina_con_ajuste(numero, conductor, len(self.maquinas), frecuencia_deseada)

    def limpiar_maquinas_completadas(self):
        """Elimina máquinas que ya han notificado su llegada después de un tiempo"""
        maquinas_a_eliminar = []
        
        for maquina in self.maquinas:
            # Considerar para eliminación si ya llegó y pasó un tiempo razonable
            if maquina.llegada_notificada:
                try:
                    hora_llegada = datetime.datetime.strptime(maquina.hora_llegada, "%H:%M").time()
                    hora_actual = self.hora_actual_dt.time()
                    
                    # Si pasó más de 5 minutos desde la llegada, marcar para eliminar
                    hora_llegada_dt = datetime.datetime.combine(datetime.date.today(), hora_llegada)
                    hora_actual_dt = datetime.datetime.combine(datetime.date.today(), hora_actual)
                    
                    if (hora_actual_dt - hora_llegada_dt).total_seconds() > 300:  # 5 minutos
                        maquinas_a_eliminar.append(maquina.numero)
                except:
                    # Si hay error en el cálculo, eliminar después de 10 minutos por defecto
                    maquinas_a_eliminar.append(maquina.numero)
        
        # Eliminar máquinas marcadas
        for numero in maquinas_a_eliminar:
            self.eliminar_maquina(numero)
        
        return len(maquinas_a_eliminar)

    def calcular_frecuencias(self):
        """Calcula la frecuencia entre máquinas consecutivas - CORREGIDO"""
        if len(self.maquinas) == 0:
            return []
        
        # Inicializar todas las frecuencias como vacío
        frecuencias = [""] * len(self.maquinas)
        
        if len(self.maquinas) < 2:
            return frecuencias
        
        # Ordenar máquinas por hora de salida para calcular frecuencias correctamente
        maquinas_ordenadas = sorted(self.maquinas, key=lambda x: x.hora_salida)
        
        # Crear un mapeo de número de máquina + hora a índice original
        indice_por_maquina = {}
        for i, maquina in enumerate(self.maquinas):
            clave = f"{maquina.numero}_{maquina.hora_salida}"
            indice_por_maquina[clave] = i
        
        # SOLO calcular frecuencias para las máquinas que no son la primera en orden cronológico
        # La primera máquina ordenada mantiene su frecuencia vacía
        for i in range(1, len(maquinas_ordenadas)):
            try:
                hora_anterior = datetime.datetime.strptime(maquinas_ordenadas[i-1].hora_salida, "%H:%M")
                hora_actual = datetime.datetime.strptime(maquinas_ordenadas[i].hora_salida, "%H:%M")
                
                # Calcular diferencia en minutos
                diferencia = hora_actual - hora_anterior
                minutos_diferencia = int(diferencia.total_seconds() / 60)
                
                # Encontrar índice original de la máquina actual
                maquina_actual = maquinas_ordenadas[i]
                clave = f"{maquina_actual.numero}_{maquina_actual.hora_salida}"
                if clave in indice_por_maquina:
                    indice_original = indice_por_maquina[clave]
                    frecuencias[indice_original] = f"{minutos_diferencia} min"
                    
            except ValueError:
                # Si hay error en el formato de hora, dejar vacío
                maquina_actual = maquinas_ordenadas[i]
                clave = f"{maquina_actual.numero}_{maquina_actual.hora_salida}"
                if clave in indice_por_maquina:
                    indice_original = indice_por_maquina[clave]
                    frecuencias[indice_original] = "Error"
        
        return frecuencias

    def verificar_alertas(self):
        self.alertas_activas = []
        
        # Primero limpiar máquinas completadas
        eliminadas = self.limpiar_maquinas_completadas()
        if eliminadas > 0:
            st.toast(f"🗑️ Se limpiaron {eliminadas} máquinas completadas", icon="✅")
        
        # Luego verificar alertas normales
        for maquina in self.maquinas:
            try:
                hora_actual = self.hora_actual_dt.time()
                hora_alerta = datetime.datetime.strptime(maquina.hora_alerta_previa, "%H:%M").time()
                hora_salida = datetime.datetime.strptime(maquina.hora_salida, "%H:%M").time()
                hora_llegada = datetime.datetime.strptime(maquina.hora_llegada, "%H:%M").time()
                if not maquina.alerta_previa_notificada and hora_actual >= hora_alerta:
                    self.alertas_activas.append(("ALERTA PREVIA", maquina))
                    maquina.alerta_previa_notificada = True
                    if not maquina.sonido_alerta_reproducido:
                        threading.Thread(target=play_alert_sound, args=(maquina.sonido_alerta,)).start()
                        maquina.sonido_alerta_reproducido = True
                if not maquina.salida_notificada and hora_actual >= hora_salida:
                    self.alertas_activas.append(("SALIDA", maquina))
                    maquina.salida_notificada = True
                    if not maquina.sonido_salida_reproducido:
                        threading.Thread(target=play_departure_sound, args=(maquina.sonido_salida,)).start()
                        maquina.sonido_salida_reproducido = True
                if not maquina.llegada_notificada and hora_actual >= hora_llegada:
                    self.alertas_activas.append(("LLEGADA", maquina))
                    maquina.llegada_notificada = True
                    if not maquina.sonido_llegada_reproducido:
                        threading.Thread(target=play_arrival_sound, args=(maquina.sonido_llegada,)).start()
                        maquina.sonido_llegada_reproducido = True
            except Exception as e:
                st.error(f"Error en máquina {maquina.numero}: {str(e)}")
                continue

    def obtener_datos_tabla(self):
        """Convierte los datos de las máquinas en un DataFrame para la tabla"""
        datos = []
        frecuencias = self.calcular_frecuencias()
        
        for i, maquina in enumerate(self.maquinas):
            # Determinar estado (solo emoji)
            if maquina.llegada_notificada:
                estado = "🏁"
            elif maquina.salida_notificada:
                estado = "🚌"  # Cambiado de 🚛 a 🚌 (micro)
            elif maquina.alerta_previa_notificada:
                estado = "⚠️"
            else:
                estado = "⏳"
            
            datos.append({
                "Máquina": maquina.numero,
                "Conductor": maquina.conductor,
                "Hora Salida": maquina.hora_salida,
                "Hora Llegada": maquina.hora_llegada,
                "Frecuencia": frecuencias[i],
                "Estado": estado
            })
        
        return pd.DataFrame(datos)

# === SONIDOS PERSONALIZADOS MÁS LARGOS ===
def play_custom_alert():
    """Sonido de alerta personalizado - 5 segundos, fuerte y repetitivo"""
    try:
        # Frecuencia alta (1000Hz) en intervalos rápidos por 5 segundos
        for _ in range(10):
            winsound.Beep(1000, 250)
            time.sleep(0.25)
    except Exception as e:
        st.error(f"Error sonido alerta personalizado: {e}")

def play_custom_arrival():
    """Sonido de llegada personalizado - 3 segundos, melódico"""
    try:
        # Secuencia melódica ascendente por 3 segundos
        frecuencias = [523, 659, 784, 1047]
        for freq in frecuencias:
            winsound.Beep(freq, 700)
            time.sleep(0.05)
    except Exception as e:
        st.error(f"Error sonido llegada personalizado: {e}")

# === SONIDOS PARA WINDOWS ===
SONIDOS_DISPONIBLES = {
    "AlertaLarga": "custom_alert",
    "LlegadaLarga": "custom_arrival",
    "Asterisk": "SystemAsterisk",
    "Exclamation": "SystemExclamation",
    "Exit": "SystemExit",
    "Hand": "SystemHand",
    "Question": "SystemQuestion",
    "Beep": "SystemDefault",
    "Notification": "Notification.Default",
    "IM": "Notification.IM",
    "Mail": "Notification.Mail",
    "Reminder": "Notification.Reminder",
    "SMS": "Notification.SMS",
    "Looping.Alarm": "Looping.Alarm",
    "Looping.Alarm2": "Looping.Alarm2",
    "Looping.Alarm3": "Looping.Alarm3",
    "Looping.Alarm4": "Looping.Alarm4",
    "Looping.Alarm5": "Looping.Alarm5",
    "Looping.Alarm6": "Looping.Alarm6",
    "Looping.Alarm7": "Looping.Alarm7",
    "Looping.Alarm8": "Looping.Alarm8",
    "Looping.Alarm9": "Looping.Alarm9",
    "Looping.Alarm10": "Looping.Alarm10"
}

def play_alert_sound(sonido="AlertaLarga"):
    try:
        if sonido == "AlertaLarga":
            play_custom_alert()
        elif sonido in SONIDOS_DISPONIBLES:
            winsound.PlaySound(SONIDOS_DISPONIBLES[sonido], winsound.SND_ALIAS)
        else:
            winsound.PlaySound("SystemExclamation", winsound.SND_ALIAS)
    except Exception as e:
        st.error(f"Error sonido alerta ({sonido}): {e}")

def play_departure_sound(sonido="Notification"):
    try:
        if sonido in SONIDOS_DISPONIBLES:
            winsound.PlaySound(SONIDOS_DISPONIBLES[sonido], winsound.SND_ALIAS)
        else:
            winsound.PlaySound("SystemExclamation", winsound.SND_ALIAS)
    except Exception as e:
        st.error(f"Error sonido salida ({sonido}): {e}")

def play_arrival_sound(sonido="LlegadaLarga"):
    try:
        if sonido == "LlegadaLarga":
            play_custom_arrival()
        elif sonido in SONIDOS_DISPONIBLES:
            winsound.PlaySound(SONIDOS_DISPONIBLES[sonido], winsound.SND_ALIAS)
        else:
            winsound.PlaySound("SystemExclamation", winsound.SND_ALIAS)
    except Exception as e:
        st.error(f"Error sonido llegada ({sonido}): {e}")

# === TÍTULO PRINCIPAL CON DISEÑO MEJORADO ===
st.markdown("""
<div style="text-align: center; padding: 2rem 0;">
    <h1>🚌 Sistema Gestión Flota L22</h1>
    <div class="subtitle">Monitoreo en Tiempo Real • Control de Operaciones</div>
</div>
""", unsafe_allow_html=True)

# === ESTADO ===
if 'sistema' not in st.session_state:
    st.session_state.sistema = SistemaMaquinas()
    st.session_state.ultima_actualizacion = datetime.datetime.now().strftime('%H:%M:%S')
    st.session_state.contador_actualizaciones = 0
    st.session_state.show_confirm_delete_all = False
    st.session_state.show_confirm_delete_all_sidebar = False
    st.session_state.minutos_alerta_global = 1
    st.session_state.sonido_alerta_global = "AlertaLarga"
    st.session_state.sonido_salida_global = "Notification"
    st.session_state.sonido_llegada_global = "LlegadaLarga"
    st.session_state.form_submitted = False
    st.session_state.ajuste_eliminar = None
    st.session_state.mostrar_form_agregar_ajustado = False
    st.session_state.mostrar_form_agregar_cola = False
    st.session_state.mostrar_form_eliminar = False
    st.session_state.fullscreen_mode = False  # Nuevo estado para modo fullscreen

sistema = st.session_state.sistema

# === BARRA LATERAL ===
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 1rem 0;">
        <h2 style="color: white; margin-bottom: 0;">⚙️ Configuración</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Selector de minutos de alerta (0-10 minutos)
    st.markdown("### ⏰ Alertas")
    minutos_alerta = st.slider(
        "Minutos de alerta previa:",
        min_value=0,
        max_value=10,
        value=st.session_state.minutos_alerta_global,
        help="Selecciona cuántos minutos antes quieres recibir la alerta (0 = al momento de salida)"
    )
    st.session_state.minutos_alerta_global = minutos_alerta
    
    # Selector de sonidos
    st.markdown("### 🔊 Sonidos")
    
    sonido_alerta = st.selectbox(
        "Sonido para alerta previa:",
        options=list(SONIDOS_DISPONIBLES.keys()),
        index=list(SONIDOS_DISPONIBLES.keys()).index(st.session_state.sonido_alerta_global),
        help="Sonido de 5 segundos que se reproducirá en la alerta previa"
    )
    st.session_state.sonido_alerta_global = sonido_alerta
    
    sonido_salida = st.selectbox(
        "Sonido para salida:",
        options=list(SONIDOS_DISPONIBLES.keys()),
        index=list(SONIDOS_DISPONIBLES.keys()).index(st.session_state.sonido_salida_global),
        help="Selecciona el sonido que se reproducirá cuando la máquina salga"
    )
    st.session_state.sonido_salida_global = sonido_salida
    
    sonido_llegada = st.selectbox(
        "Sonido para llegada:",
        options=list(SONIDOS_DISPONIBLES.keys()),
        index=list(SONIDOS_DISPONIBLES.keys()).index(st.session_state.sonido_llegada_global),
        help="Sonido de 3 segundos que se reproducirá cuando la máquina llegue"
    )
    st.session_state.sonido_llegada_global = sonido_llegada
    
    # Mostrar configuración actual
    st.markdown("### 📋 Configuración Actual")
    st.info(f"""
    **Configuración activa:**
    - ⏰ Alerta: {minutos_alerta} minutos antes
    - 🔊 Alerta: {sonido_alerta} (5 segundos)
    - 🚌 Salida: {sonido_salida}
    - 🏁 Llegada: {sonido_llegada} (3 segundos)
    """)
    
    st.markdown("### 🕐 Reloj en Tiempo Real")
    clock_html = """
    <div id="clock" style="text-align: center; color: white; font-size: 1.8em; font-weight: bold; font-family: 'Courier New', monospace;">
        Cargando...
    </div>
    <script>
    function updateClock() {
        const now = new Date();
        const options = { timeZone: 'America/Santiago', hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false };
        const formatter = new Intl.DateTimeFormat('es-CL', options);
        document.getElementById('clock').innerHTML = formatter.format(now);
    }
    setInterval(updateClock, 1000);
    updateClock();
    </script>
    """
    st.markdown(clock_html, unsafe_allow_html=True)
    
    with st.expander("➕ Registrar Nueva Máquina", expanded=True):
        with st.form(key='maquina_form', clear_on_submit=True):
            numero = st.text_input("Número de máquina", key="numero_input")
            conductor = st.text_input("Nombre del conductor", key="conductor_input")
            hora_salida = st.text_input("Hora salida (HH:MM)", placeholder="08:30", key="hora_input")
            
            # Mostrar la configuración actual
            st.caption(f"⏰ Alerta previa: {st.session_state.minutos_alerta_global} minutos")
            st.caption(f"🔊 Sonido alerta: {st.session_state.sonido_alerta_global} (5 segundos)")
            st.caption(f"🚌 Sonido salida: {st.session_state.sonido_salida_global}")
            st.caption(f"🏁 Sonido llegada: {st.session_state.sonido_llegada_global} (3 segundos)")
            
            submitted = st.form_submit_button("Agregar Máquina", type="primary")
            if submitted:
                if numero and conductor and hora_salida:
                    success, msg = sistema.agregar_maquina(
                        numero, 
                        conductor, 
                        hora_salida, 
                        st.session_state.minutos_alerta_global,
                        st.session_state.sonido_alerta_global,
                        st.session_state.sonido_salida_global,
                        st.session_state.sonido_llegada_global
                    )
                    if success:
                        st.success(msg)
                        st.session_state.form_submitted = True
                    else:
                        st.error(msg)
                    st.rerun()
                else:
                    st.error("Por favor complete todos los campos")
        
        # BOTÓN PARA BORRAR TODAS LAS MÁQUINAS
        st.divider()
        st.markdown("### 🗑️ Gestión Masiva")
        if st.button("🗑️ Borrar Todas las Máquinas", type="secondary", width='stretch', key="borrar_todas_sidebar"):
            st.session_state.show_confirm_delete_all_sidebar = True
        
        if st.session_state.get("show_confirm_delete_all_sidebar"):
            st.warning("¿Está seguro de que desea eliminar **TODAS** las máquinas?")
            c1, c2 = st.columns(2)
            with c1:
                if st.button("✅ Confirmar", type="primary", width='stretch', key="confirmar_borrar_sidebar"):
                    success, msg = sistema.eliminar_todas()
                    if success:
                        st.success(msg)
                    else:
                        st.error(msg)
                    st.session_state.show_confirm_delete_all_sidebar = False
                    st.rerun()
            with c2:
                if st.button("❌ Cancelar", width='stretch', key="cancelar_borrar_sidebar"):
                    st.session_state.show_confirm_delete_all_sidebar = False
                    st.rerun()
    
    st.divider()
    st.markdown("### 📊 Estado del Sistema")
    st.write(f"**Máquinas registradas:** {len(sistema.maquinas)}")
    st.write(f"**Última actualización:** {st.session_state.ultima_actualizacion}")
    st.write(f"**Alerta configurada:** {st.session_state.minutos_alerta_global} min")
    st.write(f"**Sonido alerta:** {st.session_state.sonido_alerta_global}")
    st.write(f"**Sonido salida:** {st.session_state.sonido_salida_global}")
    st.write(f"**Sonido llegada:** {st.session_state.sonido_llegada_global}")
    
    st.divider()
    st.markdown("### 🔊 Prueba de Sonidos")
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("⏰", help="Probar sonido de alerta", key="probar_alerta", width='stretch'):
            threading.Thread(target=play_alert_sound, args=(st.session_state.sonido_alerta_global,)).start()
    with col2:
        if st.button("🚌", help="Probar sonido de salida", key="probar_salida", width='stretch'):
            threading.Thread(target=play_departure_sound, args=(st.session_state.sonido_salida_global,)).start()
    with col3:
        if st.button("🏁", help="Probar sonido de llegada", key="probar_llegada", width='stretch'):
            threading.Thread(target=play_arrival_sound, args=(st.session_state.sonido_llegada_global,)).start()

# === CONTENEDOR ===
update_container = st.empty()

def update_ui():
    with update_container.container():
        sistema.actualizar_hora()
        sistema.verificar_alertas()
        
        # === BOTÓN FULLSCREEN MEJORADO ===
        col1, col2, col3 = st.columns([2, 3, 2])
        with col2:
            if st.button(
                "🖥️ MODO FULLSCREEN - VER TODAS LAS MÁQUINAS", 
                type="primary", 
                width='stretch',
                key="fullscreen_btn"
            ):
                st.session_state.fullscreen_mode = not st.session_state.fullscreen_mode
                st.rerun()
        
        # Mostrar configuración actual
        st.markdown("### 🔔 Configuración Activa")
        st.info(f"""
        **Configuración actual:** 
        - ⏰ Alertas programadas {st.session_state.minutos_alerta_global} minutos antes de la salida
        - 🔊 Sonido alerta: {st.session_state.sonido_alerta_global} (5 segundos)
        - 🚌 Sonido salida: {st.session_state.sonido_salida_global}
        - 🏁 Sonido llegada: {st.session_state.sonido_llegada_global} (3 segundos)
        """)
        
        # === ALERTAS ===
        if sistema.alertas_activas:
            st.markdown("### 🚨 Alertas Activas")
            for tipo, maquina in sistema.alertas_activas:
                if tipo == "ALERTA PREVIA":
                    st.error(f"⏰ **{tipo}**: Máquina {maquina.numero} saldrá a las {maquina.hora_salida} (Conductor: {maquina.conductor}) - Sonido: {maquina.sonido_alerta}")
                elif tipo == "SALIDA":
                    st.warning(f"🚀 **{tipo}**: Máquina {maquina.numero} ha salida (Conductor: {maquina.conductor}) - Sonido: {maquina.sonido_salida}")
                else:
                    st.success(f"🏁 **{tipo}**: Máquina {maquina.numero} ha llegado (Conductor: {maquina.conductor}) - Sonido: {maquina.sonido_llegada}")

        # === MODO FULLSCREEN MEJORADO ===
        if st.session_state.fullscreen_mode:
            st.markdown("### 🖥️ VISTA COMPLETA - TODAS LAS MÁQUINAS")
            
            # Reloj COMPACTO en fullscreen
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                clock_fullscreen_html = f"""
                <div id="clock-fullscreen" style="text-align: center;">
                    <div style="font-size: 0.9rem; margin-bottom: 5px;">⏰ HORA ACTUAL CHILE</div>
                    <div id="fullscreen-clock" style="font-size: 1.8rem; font-weight: bold;">{sistema.hora_actual}</div>
                    <div style="font-size: 0.8rem; margin-top: 5px;">{sistema.fecha_actual}</div>
                </div>
                <script>
                function updateFullscreenClock() {{
                    const now = new Date();
                    const options = {{ timeZone: 'America/Santiago', hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false }};
                    const formatter = new Intl.DateTimeFormat('es-CL', options);
                    document.getElementById('fullscreen-clock').innerHTML = formatter.format(now);
                }}
                setInterval(updateFullscreenClock, 1000);
                </script>
                """
                st.markdown(clock_fullscreen_html, unsafe_allow_html=True)
            
            if sistema.maquinas:
                # Obtener datos para la tabla
                df = sistema.obtener_datos_tabla()
                
                # CALCULAR ALTURA DINÁMICA para vista completa
                num_filas = len(df)
                altura_por_fila = 45  # Altura por fila en píxeles
                altura_encabezado = 60  # Altura del encabezado
                altura_total = altura_encabezado + (num_filas * altura_por_fila)
                
                # Limitar la altura máxima a un valor razonable (600px o el 70% de la pantalla)
                altura_maxima = min(600, altura_total)
                
                # Usar un contenedor con estilo CSS personalizado para vista completa
                st.markdown('<div class="fullscreen-view">', unsafe_allow_html=True)
                
                # CORRECCIÓN PRINCIPAL: Usar altura dinámica calculada
                st.dataframe(
                    df,
                    width='stretch',
                    hide_index=True,
                    height=altura_maxima,  # Altura dinámica basada en número de filas
                    column_config={
                        "Máquina": st.column_config.TextColumn("Máquina", width="small"),
                        "Conductor": st.column_config.TextColumn("Conductor", width="medium"),
                        "Hora Salida": st.column_config.TextColumn("Hora Salida", width="small"),
                        "Hora Llegada": st.column_config.TextColumn("Hora Llegada", width="small"),
                        "Frecuencia": st.column_config.TextColumn("Frecuencia", width="small"),
                        "Estado": st.column_config.TextColumn("Estado", width="small")
                    }
                )
                
                st.markdown('</div>', unsafe_allow_html=True)
                
                # Mostrar información sobre el número de máquinas
                st.success(f"📊 Mostrando todas las {len(df)} máquinas en vista completa (altura: {altura_maxima}px)")
                
                # Botón para salir del modo fullscreen
                if st.button("↩️ SALIR DEL MODO FULLSCREEN", type="secondary", width='stretch'):
                    st.session_state.fullscreen_mode = False
                    st.rerun()
            
            else:
                st.info("📝 No hay máquinas registradas. Usa el formulario lateral para agregar nuevas máquinas.")
                if st.button("↩️ SALIR DEL MODO FULLSCREEN", type="secondary", width='stretch'):
                    st.session_state.fullscreen_mode = False
                    st.rerun()
        
        else:
            # === VISTA NORMAL ===
            st.markdown(f"### 📊 Estado de Máquinas - {sistema.hora_actual_simple}")

            if sistema.maquinas:
                # Obtener datos para la tabla
                df = sistema.obtener_datos_tabla()
                
                # Mostrar tabla con estilo compacto y altura máxima
                altura_tabla = min(400, 50 + len(df) * 35)  # Altura dinámica según cantidad de filas
                altura_maxima = 350  # Altura máxima para evitar superposición

                st.dataframe(
                    df,
                    width='stretch',
                    hide_index=True,
                    height=min(altura_tabla, altura_maxima),  # Limitar altura máxima
                    column_config={
                        "Máquina": st.column_config.TextColumn("Máquina", width="small"),
                        "Conductor": st.column_config.TextColumn("Conductor", width="medium"),
                        "Hora Salida": st.column_config.TextColumn("Hora Salida", width="small"),
                        "Hora Llegada": st.column_config.TextColumn("Hora Llegada", width="small"),
                        "Frecuencia": st.column_config.TextColumn("Frecuencia", width="small"),
                        "Estado": st.column_config.TextColumn("Estado", width="small")
                    }
                )

                # Agregar indicador visual cuando hay muchas máquinas
                if len(df) > 8:
                    st.info(f"📋 Mostrando {len(df)} máquinas. Usa el botón **FULLSCREEN** arriba para ver todas las máquinas sin scroll.")
                
                # === NUEVO MENÚ DE GESTIÓN COMPACTO ===
                st.markdown("### 🔄 Gestión de Máquinas")
                
                # Crear pestañas para diferentes operaciones
                tab1, tab2, tab3 = st.tabs(["🗑️ Eliminar", "➕ Agregar en Cola", "➕ Agregar en Posición"])
                
                with tab1:
                    st.markdown("#### Eliminar Máquina")
                    col1, col2, col3 = st.columns([3, 1, 1])
                    with col1:
                        maquina_a_eliminar = st.selectbox(
                            "Seleccione máquina a eliminar:",
                            options=[m.numero for m in sistema.maquinas],
                            key="delete_select"
                        )
                    with col2:
                        if st.button("❌ Eliminar", type="secondary", width='stretch', key="eliminar_simple"):
                            success, msg = sistema.eliminar_sin_ajuste(maquina_a_eliminar)
                            if success:
                                st.success(msg)
                            else:
                                st.error(msg)
                            st.rerun()
                    with col3:
                        if st.button("🔄 Eliminar con Ajuste", type="primary", width='stretch', key="eliminar_con_ajuste"):
                            resultado, info = sistema.ajustar_frecuencias_eliminar(maquina_a_eliminar)
                            if resultado == "solicitar_frecuencia":
                                st.session_state.ajuste_eliminar = info
                                st.rerun()
                            elif resultado:
                                st.success(info)
                                st.session_state.ajuste_eliminar = None
                                st.rerun()
                            else:
                                st.error(info)
                    
                    # Formulario para ajuste de frecuencia al eliminar
                    if st.session_state.get("ajuste_eliminar"):
                        st.info(f"🔧 Eliminando máquina **{st.session_state.ajuste_eliminar['numero_eliminar']}** programada a las **{st.session_state.ajuste_eliminar['hora_salida_eliminar']}**")
                        with st.form(key="form_ajuste_eliminar"):
                            nueva_frecuencia = st.number_input(
                                "¿Qué frecuencia desea establecer entre las máquinas restantes? (minutos):",
                                min_value=1,
                                max_value=60,
                                value=5,
                                key="frecuencia_eliminar"
                            )
                            col1, col2 = st.columns(2)
                            with col1:
                                submit_ajuste = st.form_submit_button("✅ Aplicar Ajuste", type="primary", width='stretch')
                                if submit_ajuste:
                                    success, msg = sistema.aplicar_ajuste_frecuencia_eliminar(
                                        st.session_state.ajuste_eliminar['numero_eliminar'], 
                                        nueva_frecuencia
                                    )
                                    if success:
                                        st.success(msg)
                                    else:
                                        st.error(msg)
                                    st.session_state.ajuste_eliminar = None
                                    st.rerun()
                            with col2:
                                cancelar_ajuste = st.form_submit_button("❌ Cancelar", type="secondary", width='stretch')
                                if cancelar_ajuste:
                                    st.session_state.ajuste_eliminar = None
                                    st.rerun()
                
                with tab2:
                    st.markdown("#### Agregar al Final de la Cola")
                    if st.button("📋 Mostrar formulario", type="secondary", width='stretch', key="mostrar_form_cola"):
                        st.session_state.mostrar_form_agregar_cola = True
                    
                    if st.session_state.get("mostrar_form_agregar_cola"):
                        with st.form(key="form_agregar_cola"):
                            st.write("**Agregar Máquina al Final de la Cola**")
                            
                            numero_nuevo = st.text_input("Número de máquina:", key="numero_cola")
                            conductor_nuevo = st.text_input("Nombre del conductor:", key="conductor_cola")
                            
                            frecuencia_cola = st.number_input(
                                "Frecuencia deseada desde la última máquina (minutos):",
                                min_value=1,
                                max_value=60,
                                value=5,
                                key="frecuencia_cola"
                            )
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                submit_cola = st.form_submit_button("✅ Agregar en Cola", type="primary", width='stretch')
                                if submit_cola:
                                    if numero_nuevo and conductor_nuevo:
                                        success, msg = sistema.agregar_en_cola(
                                            numero_nuevo, conductor_nuevo, frecuencia_cola
                                        )
                                        if success:
                                            st.success(msg)
                                            st.session_state.mostrar_form_agregar_cola = False
                                        else:
                                            st.error(msg)
                                        st.rerun()
                                    else:
                                        st.error("Complete todos los campos")
                            with col2:
                                cancelar_cola = st.form_submit_button("❌ Cancelar", type="secondary", width='stretch')
                                if cancelar_cola:
                                    st.session_state.mostrar_form_agregar_cola = False
                                    st.rerun()
                
                with tab3:
                    st.markdown("#### Agregar en Posición Específica")
                    if st.button("📋 Mostrar formulario", type="secondary", width='stretch', key="mostrar_form_posicion"):
                        st.session_state.mostrar_form_agregar_ajustado = True
                    
                    if st.session_state.get("mostrar_form_agregar_ajustado"):
                        with st.form(key="form_agregar_ajustado"):
                            st.write("**Agregar Máquina en Posición Específica**")
                            
                            numero_nuevo = st.text_input("Número de máquina:", key="numero_ajustado")
                            conductor_nuevo = st.text_input("Nombre del conductor:", key="conductor_ajustado")
                            
                            # Seleccionar posición
                            posiciones = ["Al inicio"] + [f"Después de {m.numero}" for m in sistema.maquinas] + ["Al final"]
                            posicion_seleccionada = st.selectbox(
                                "Posición donde insertar:",
                                options=posiciones,
                                key="posicion_agregar"
                            )
                            
                            # Obtener índice numérico
                            if posicion_seleccionada == "Al inicio":
                                posicion = 0
                            elif posicion_seleccionada == "Al final":
                                posicion = len(sistema.maquinas)
                            else:
                                # Extraer número de máquina del texto "Después de X"
                                numero_anterior = posicion_seleccionada.replace("Después de ", "")
                                posicion = next((i+1 for i, m in enumerate(sistema.maquinas) if m.numero == numero_anterior), len(sistema.maquinas))
                            
                            frecuencia_agregar = st.number_input(
                                "Frecuencia deseada (minutos):",
                                min_value=1,
                                max_value=60,
                                value=5,
                                key="frecuencia_agregar"
                            )
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                submit_posicion = st.form_submit_button("✅ Agregar con Ajuste", type="primary", width='stretch')
                                if submit_posicion:
                                    if numero_nuevo and conductor_nuevo:
                                        success, msg = sistema.agregar_maquina_con_ajuste(
                                            numero_nuevo, conductor_nuevo, posicion, frecuencia_agregar
                                        )
                                        if success:
                                            st.success(msg)
                                            st.session_state.mostrar_form_agregar_ajustado = False
                                        else:
                                            st.error(msg)
                                        st.rerun()
                                    else:
                                        st.error("Complete todos los campos")
                            with col2:
                                cancelar_posicion = st.form_submit_button("❌ Cancelar", type="secondary", width='stretch')
                                if cancelar_posicion:
                                    st.session_state.mostrar_form_agregar_ajustado = False
                                    st.rerun()
                
                st.markdown("---")
                st.markdown("""
                **📋 Leyenda:**  
                ⚠️ = Alerta activa ({minutos} min antes)  
                🚌 = Máquina en ruta  
                🏁 = Máquina llegó (se eliminará automáticamente en 5 minutos)  
                ⏳ = Pendiente  
                **Frecuencia:** Tiempo entre salidas consecutivas (primera máquina vacía)
                """.format(minutos=st.session_state.minutos_alerta_global))

                # Botón para borrar todas las máquinas
                st.divider()
                if st.button("🗑️ Borrar todas las máquinas", type="secondary", width='stretch', key="borrar_todas_main"):
                    st.session_state.show_confirm_delete_all = True

                if st.session_state.get("show_confirm_delete_all"):
                    st.warning("¿Está seguro de que desea eliminar **TODAS** las máquinas?")
                    c1, c2 = st.columns(2)
                    with c1:
                        if st.button("✅ Sí, borrar todo", type="primary", width='stretch', key="confirmar_borrar_todas"):
                            success, msg = sistema.eliminar_todas()
                            if success:
                                st.success(msg)
                            else:
                                st.error(msg)
                            st.session_state.show_confirm_delete_all = False
                            st.rerun()
                    with c2:
                        if st.button("❌ Cancelar", width='stretch', key="cancelar_borrar_todas"):
                            st.session_state.show_confirm_delete_all = False
                            st.rerun()

            else:
                st.info("📝 No hay máquinas registradas. Usa el formulario lateral para agregar nuevas máquinas.")

# === PIE DE PÁGINA ===
st.markdown("---")
st.markdown("""
<div class="footer">
    <div style="display: flex; justify-content: space-between; align-items: center;">
        <div>🕐 Última actualización: {}</div>
        <div>🔄 Actualizaciones: {}</div>
        <div>⏰ Alerta: {} min | 🔊: {} | 🚌: {} | 🏁: {}</div>
    </div>
</div>
""".format(
    st.session_state.ultima_actualizacion,
    st.session_state.contador_actualizaciones,
    st.session_state.minutos_alerta_global,
    st.session_state.sonido_alerta_global,
    st.session_state.sonido_salida_global,
    st.session_state.sonido_llegada_global
), unsafe_allow_html=True)

# === ACTUALIZACIÓN ===
st.session_state.contador_actualizaciones += 1
st.session_state.ultima_actualizacion = datetime.datetime.now().strftime('%H:%M:%S')
update_ui()

# === GUARDADO AUTOMÁTICO AL FINAL DE CADA ACTUALIZACIÓN ===
sistema.guardar_estado()

# === AUTO-RERUN ===
time.sleep(5)
st.rerun()
