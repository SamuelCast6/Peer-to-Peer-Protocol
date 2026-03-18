import asyncio
import json
import os
import time
from bleak import BleakScanner

NOMBRE_ARCHIVO = "buzon.json"
TIEMPO_ESPERA = 30 
recientes = {}

def obtener_ruta_archivo():
    ruta = os.path.abspath(NOMBRE_ARCHIVO)
    return ruta

def guardar_encuentro(nombre, juego, rssi):
    ruta = obtener_ruta_archivo()
    
    nuevo_encuentro = {
        "nombre": nombre,
        "juego": juego,
        "rssi": rssi,
        "hora": time.strftime("%H:%M:%S")
    }

    datos_existentes = []

    if os.path.exists(ruta):
        try:
            with open(ruta, "r", encoding="utf-8") as f:
                contenido = f.read()
                if contenido:
                    datos_existentes = json.loads(contenido)
        except Exception as e:
            print(f"Error leyendo archivo antiguo: {e}")
            datos_existentes = []

    datos_existentes.insert(0, nuevo_encuentro)
    
    try:
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(datos_existentes, f, indent=4, ensure_ascii=False)
        print(f"Guardado en: {ruta}")
    except Exception as e:
        print(f"Error al guardar el JSON: {e}")

async def main():
    print("INICIANDO SISTEMA CONEXIÓM")
    print(f"El archivo JSON se guardará aquí:\n   {obtener_ruta_archivo()}")
    print("Buscando señales:")

    while True:
        try:
            dispositivos = await BleakScanner.discover(return_adv=True, timeout=2.0)
            
            for device, adv_data in dispositivos.values():
                nombre = device.name or adv_data.local_name or ""
                
                if nombre.startswith("Nui:"):
                    partes = nombre.split(":")
                    if len(partes) >= 3:
                        nombre_nui = partes[1]
                        juego = partes[2]
                        
                        #ANTI-SPAM
                        ahora = time.time()
                        ultima_vez = recientes.get(nombre_nui, 0)
                        
                        if (ahora - ultima_vez) > TIEMPO_ESPERA:
                            rssi = adv_data.rssi
                            print(f"\n¡NUEVO ENCUENTRO! -> {nombre_nui} ({juego})")
                            
                            guardar_encuentro(nombre_nui, juego, rssi)
                            
                            recientes[nombre_nui] = ahora
                        else:
                            pass
                            
        except Exception as e:
            print(f"Error en el escáner: {e}")
        await asyncio.sleep(0.5)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n Cerrando radar...")