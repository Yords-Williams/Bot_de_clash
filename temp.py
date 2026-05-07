from ppadb.client import Client
from PIL import Image, ImageEnhance, ImageFilter
import cv2
import numpy as np
import re
import pytesseract
import os

"""
En el PowerShell debes escribir el comando:
adb devices
Y te tiene que salir el siguiente resultado:
List of devices attached
ZLQC7H49XOROEILF        device
"""

# Configurar Tesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# --- PRIMERA PARTE: Captura y procesamiento de imagen ---
client = Client(host="127.0.0.1", port=5037)
devices = client.devices()
device_0 = devices[0]

# Tomar captura de pantalla
myimage = device_0.screencap()
with open('mybase.png','wb') as f:
    f.write(myimage)
            
# Recortar imagen del oro
myimage = Image.open('mybase.png')
myimage_gold = myimage.crop((1416,28,1496,56)) 
myimage_gold.save('mygold.png')

img = Image.open('mygold.png')
texto1 = pytesseract.image_to_string(img, config='--psm 7 digits')

if texto1:  # Si no está vacío
    texto_limpio = texto1.strip()

    if len(texto_limpio) == 5:
        # Eliminar el segundo dígito ANTES de convertir a número
        digitos = list(texto_limpio)
        del digitos[1]
        numero1 = int(''.join(digitos))
        print(f"💰 Oro detectado: {texto_limpio} -> {numero1}")
    else:
        numero1 = int(texto_limpio)
        print(f"💰 Oro detectado: {numero1}")
else:
    print("⚠️ No se detectaron números en el texto OCR:", texto1)
    numero1 = 0  # O algún valor por defecto

device_0.shell('input swipe 136 624 0 0 1') 
device_0.shell('sleep 1') 
device_0.shell('input swipe 248 545 0 0 1') 
device_0.shell('sleep 10') 

# Tomar captura de pantalla
image = device_0.screencap()
with open('base.png','wb') as f:
    f.write(image)
            
# Recortar imagen del oro
image = Image.open('base.png')
image_gold = image.crop((91,101,157,124)) 
image_gold.save('gold.png')


img = Image.open('gold.png')
texto2 = pytesseract.image_to_string(img, config='--psm 7 digits')

numero2 = int(texto2) 

print(f"💰 Oro enemigo detectado: {texto2}")

while 4000 > numero1:
    
    numero1 = numero1 - 10    
 
    # Caso de insuficiente oro
    if numero1 <= 10:
        device_0.shell('input swipe 137 543 0 0 1')  # Hace el swipe
        print("Tienes poco oro")
        break    
 
    # Caso de enemigo accesible por oro nulo
    if numero2 == 0:
        print("Enemigo accesible")
        for i in range(5):  
            device_0.shell('input swipe 291 641 298 754')  
            device_0.shell('sleep 0.3') 
        from game_bot import GameBot
        
        # Crear instancia del bot
        bot = GameBot()
        
        # Estrategia personalizada
        def mi_estrategia_personalizada():
            mis_tropas = [
                (300, 620, 320, 520),
                (350, 620, 380, 500),
                (400, 620, 420, 480),
            ]
            
            resultados = bot.colocar_multiples_tropas(mis_tropas, delay_entre_tropas=0.6)
            return resultados
        
        # Usar estrategias predefinidas
        resultados = bot.ejecutar_estrategia_rapida() 
        
        break
        
    # Caso de enemigo accesible 
    if numero1 > numero2:
        print("Enemigo accesible")
        for i in range(5):  
            device_0.shell('input swipe 291 641 298 754')  
            device_0.shell('sleep 0.3') 
        from game_bot import GameBot
        
        # Crear instancia del bot
        bot = GameBot()
        
        # Estrategia personalizada
        def mi_estrategia_personalizada():
            mis_tropas = [
                (300, 620, 320, 520),
                (350, 620, 380, 500),
                (400, 620, 420, 480),
            ]
            
            resultados = bot.colocar_multiples_tropas(mis_tropas, delay_entre_tropas=0.6)
            return resultados
        
        # Usar estrategias predefinidas
        resultados = bot.ejecutar_estrategia_rapida()   
        break
    
    device_0.shell('input swipe 1447 521 0 0 1')  # Hace el swipe
    device_0.shell('sleep 10') 

    # Tomar captura de pantalla
    image = device_0.screencap()
    with open('base2.png','wb') as f:
        f.write(image)
                
    # Recortar imagen del oro
    image = Image.open('base2.png')
    image_gold = image.crop((91,101,157,124)) 
    image_gold.save('gold.png')
    
    img = Image.open('gold.png')
    texto3 = pytesseract.image_to_string(img, config='--psm 7 digits')
    
    numero2 = int(texto3) 
    
    print(f"💰 Oro enemigo detectado: {numero2}")


print("Límite de oro alcanzado")



