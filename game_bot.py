from ppadb.client import Client
from PIL import Image, ImageEnhance, ImageFilter
import cv2
import numpy as np
import re
import pytesseract
import os
import uiautomator2 as u2
import time


class GameBot:
    def __init__(self, screen_width=1600, screen_height=720):
        """
        Inicializa el bot para el juego
        
        Args:
            screen_width: Ancho de la pantalla en píxeles
            screen_height: Alto de la pantalla en píxeles
        """
        # Configurar Tesseract
        pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        
        # Configuración de pantalla
        self.SCREEN_W = screen_width
        self.SCREEN_H = screen_height
        
        # Inicializar conexiones
        self._initialize_connections()
        
        print("GameBot inicializado correctamente")

    def _initialize_connections(self):
        """Inicializa las conexiones ADB y uiautomator2"""
        try:
            # Conexión ADB
            self.client = Client(host="127.0.0.1", port=5037)
            devices = self.client.devices()
            if not devices:
                raise Exception("No se encontraron dispositivos ADB")
            
            self.device_0 = devices[0]
            print("Conexión ADB establecida")
            
            # Conexión uiautomator2
            self.d = u2.connect()
            print("Conexión uiautomator2 establecida")
            print("Info del dispositivo:", self.d.info)
            
        except Exception as e:
            print(f"Error en inicialización: {e}")
            raise

    def take_screenshot(self, filename='screenshot.png'):
        """
        Toma una captura de pantalla y la guarda
        
        Args:
            filename: Nombre del archivo para guardar
        """
        myimage = self.device_0.screencap()
        with open(filename, 'wb') as f:
            f.write(myimage)
        print(f"Captura guardada como: {filename}")

    def abs_to_rel(self, x, y):
        """
        Convierte coordenadas absolutas a relativas
        
        Args:
            x: Coordenada X en píxeles
            y: Coordenada Y en píxeles
            
        Returns:
            tuple: (x_rel, y_rel) coordenadas relativas (0-1)
        """
        return x / self.SCREEN_W, y / self.SCREEN_H

    def tap_abs(self, x, y, delay_after=0.12):
        """
        Toca una coordenada absoluta (píxeles)
        
        Args:
            x: Coordenada X en píxeles
            y: Coordenada Y en píxeles
            delay_after: Tiempo de espera después del tap
        """
        xr, yr = self.abs_to_rel(x, y)
        self.d.click(xr, yr)
        time.sleep(delay_after)

    def long_press_abs(self, x, y, duration_s=0.8, pre_wait=0.06, post_wait=0.12):
        """
        Presiona largo en coordenada absoluta
        
        Args:
            x: Coordenada X en píxeles
            y: Coordenada Y en píxeles
            duration_s: Duración de la pulsación en segundos
            pre_wait: Espera antes de comenzar
            post_wait: Espera después de soltar
        """
        xr, yr = self.abs_to_rel(x, y)
        # Touch down
        self.d.touch.down(xr, yr)
        time.sleep(pre_wait)
        # Mantener presionado
        time.sleep(duration_s)
        # Soltar
        self.d.touch.up(xr, yr)
        time.sleep(post_wait)

    def select_and_place(self, tropa_x, tropa_y, target_x, target_y,
                        max_attempts=3, verify_region=None, verify_threshold=200000):
        """
        Selecciona una tropa y la coloca en el objetivo
        
        Args:
            tropa_x, tropa_y: Coordenadas de la tropa
            target_x, target_y: Coordenadas del objetivo
            max_attempts: Máximo número de intentos
            verify_region: Tupla (x,y,w,h) para verificación visual
            verify_threshold: Umbral para considerar cambio significativo
            
        Returns:
            bool: True si la acción fue exitosa, False si falló
        """
        attempts = 0
        while attempts < max_attempts:
            attempts += 1
            print(f"Intento {attempts} para colocar tropa...")
            
            # Captura antes para ver cambio (si se solicita verificación)
            if verify_region:
                before = self.d.screenshot(format='opencv')
                before_gray = cv2.cvtColor(before, cv2.COLOR_BGR2GRAY)

            # 1) Seleccionar tropa
            self.tap_abs(tropa_x, tropa_y, delay_after=0.18)
            time.sleep(0.12)  # Espera para que la UI muestre la selección

            # 2) Colocar en objetivo
            self.tap_abs(target_x, target_y, delay_after=0.08)
            self.long_press_abs(target_x, target_y, duration_s=0.6, pre_wait=0.05, post_wait=0.2)

            # Verificación de cambio visual
            if verify_region:
                after = self.d.screenshot(format='opencv')
                after_gray = cv2.cvtColor(after, cv2.COLOR_BGR2GRAY)

                x, y, w, h = verify_region
                ra = before_gray[y:y+h, x:x+w]
                rb = after_gray[y:y+h, x:x+w]
                
                if ra.shape != rb.shape:
                    rb = cv2.resize(rb, (ra.shape[1], ra.shape[0]))
                
                diff = cv2.absdiff(ra, rb)
                diff_sum = int(np.sum(diff))

                print(f"[Verificación] Intento {attempts}: diff_sum={diff_sum}")
                
                if diff_sum > verify_threshold:
                    print("[ÉXITO] Cambio detectado → acción exitosa")
                    return True
                else:
                    print("[ADVERTENCIA] No se detectó cambio, reintentando...")
                    time.sleep(0.6)
                    continue
            else:
                # Si no hay verificación, asumir éxito
                time.sleep(0.3)
                return True

        print("[ERROR] No se pudo colocar la tropa tras varios intentos")
        return False

    def colocar_multiples_tropas(self, lista_acciones, delay_entre_tropas=0.5, 
                                verify_region=None, verify_threshold=150000):
        """
        Coloca múltiples tropas en secuencia
        
        Args:
            lista_acciones: Lista de tuplas [(tropa_x, tropa_y, destino_x, destino_y), ...]
            delay_entre_tropas: Tiempo entre cada colocación
            verify_region: Región para verificación visual
            verify_threshold: Umbral para verificación
            
        Returns:
            list: Lista de resultados (True/False) para cada tropa
        """
        resultados = []
        
        for i, (tropa_x, tropa_y, destino_x, destino_y) in enumerate(lista_acciones, 1):
            print(f"\n--- Colocando tropa {i} de {len(lista_acciones)} ---")
            
            resultado = self.select_and_place(
                tropa_x, tropa_y, destino_x, destino_y,
                max_attempts=3,
                verify_region=verify_region,
                verify_threshold=verify_threshold
            )
            
            resultados.append(resultado)
            print(f"Tropa {i} resultado: {resultado}")
            
            # Esperar entre tropas (excepto después de la última)
            if i < len(lista_acciones):
                time.sleep(delay_entre_tropas)
        
        return resultados

    def ejecutar_estrategia_rapida(self):
        """Ejecuta una estrategia predefinida de ataque rápido"""
        acciones = [
            (303, 623, 325, 530),   # Tropa 1 → Destino 1
            (350, 623, 400, 500),   # Tropa 2 → Destino 2  
            (400, 623, 450, 470),   # Tropa 3 → Destino 3
            (450, 623, 500, 530),   # Tropa 4 → Destino 4
        ]
        
        verify_region = (280, 590, 120, 140)
        return self.colocar_multiples_tropas(acciones, delay_entre_tropas=0.5, 
                                           verify_region=verify_region)

    def ejecutar_estrategia_defensiva(self):
        """Ejecuta una estrategia predefinida defensiva"""
        acciones = [
            (303, 623, 400, 600),   # Defensor cerca de base
            (350, 623, 380, 580),   # Defensor medio
            (400, 623, 420, 550),   # Defensor lejano
        ]
        
        verify_region = (280, 590, 120, 140)
        return self.colocar_multiples_tropas(acciones, delay_entre_tropas=0.8, 
                                           verify_region=verify_region)


# Ejemplo de uso
if __name__ == "__main__":
    # Crear instancia del bot
    bot = GameBot()
    
    # Tomar captura inicial (opcional)
    bot.take_screenshot('captura_inicial.png')
    
    print("=== INICIANDO ESTRATEGIA RÁPIDA ===")
    resultados_ataque = bot.ejecutar_estrategia_rapida()
    print(f"Resultados ataque: {resultados_ataque}")
    
    time.sleep(2)
    
    print("\n=== INICIANDO ESTRATEGIA DEFENSIVA ===")
    resultados_defensa = bot.ejecutar_estrategia_defensiva()
    print(f"Resultados defensa: {resultados_defensa}")
    
    print("\n=== EJECUCIÓN COMPLETADA ===")