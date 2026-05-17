import serial
import time

# Conecta ao Arduino na COM5
arduino = serial.Serial('COM5', 9600)

# Espera a conexão estabilizar
time.sleep(2)

print("Controle conectado!")
print("Mexa no joystick ou aperte os botões...\n")

while True:
    if arduino.in_waiting > 0:
        comando = arduino.readline().decode('utf-8').strip()
        print(comando)