import asyncio
import ssl
import websockets
import json
import paho.mqtt.client as mqtt

# INITIALISATIE
URL = "wss://192.168.0.35/ws"                                         # URL: IP ADRES + POORT (hier onnodig)
API_KEY = "Z1Q8M7"                                                    # API KEY                              
MQTT_BROKER = "192.168.0.119"                                         # IP ADRES MQTT_BROKER
MQTT_PORT = 1883
MQTT_TOPIC = "noano"                                                  # TOPIC NAAM

# CERTIFICAAT CHECKEN
ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
ssl_context.load_verify_locations("cert.pem")

# MQTT CLIENT INITIALISEREN
mqtt_client = mqtt.Client()
mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)

# DECRYPTIE FUNCTIE
def decrypt(zin, key):
    resultaat = ""
    for char in zin:
        if char >= "a" and char <= "z":
            resultaat += chr((ord(char) - ord("a") - key) % 26 + ord("a"))
        elif char >= "A" and char <= "Z":
            resultaat += chr((ord(char) - ord("A") - key) % 26 + ord("A"))
        else:
            resultaat += char
    return resultaat

# CLIENT FUNCTIE (komt uit websockets opdracht)
async def client():
    print("Verbinden met server...")
    
    try:
        async with websockets.connect(URL, ssl=ssl_context) as ws:
            print("Verbonden met server")

            await ws.send(API_KEY)
            print(f"API {API_KEY} verzonden, wacht op bevestiging...")

            naam = await ws.recv()
            print("Initieel bericht ontvangen:", naam)

            counter = 1

            while True:
                await ws.send("get")
                print(f"{counter}: Get-commando verzonden, wacht op antwoord...")

                msg = await ws.recv()
                data = json.loads(msg)

                # UITLEZEN VAN DATA JSON
                encrypted_name = data["encrypted_name"]
                caesarcode = data["caesarcode"]
                encrypted_boodschap = data["encrypted_boodschap"]

                gedecodeerde_naam = decrypt(encrypted_name, caesarcode)
                gedecodeerde_boodschap = decrypt(encrypted_boodschap, caesarcode)

                # TONEN VAN DATA IN MONITOR/TERMINAL (kweet ni hoe dat noemt in python ...)
                print("\n--------------------------------------------------------------")
                print(f"Ontvangen van server: {counter}")
                print("--------------------------------------------------------------")
                print("Geëncrypteerde naam:", encrypted_name)
                print("Gedecrypteerde naam:", gedecodeerde_naam)
                print("Sleutel:", caesarcode)
                print("Geëncrypteerde boodschap:", encrypted_boodschap)
                print("Gedecrypteerde boodschap:", gedecodeerde_boodschap)
                print("--------------------------------------------------------------")
                print("Verzonden via MQTT:")
                print("--------------------------------------------------------------")

                # VERZENDEN VAN DATA VIA MQTT
                bericht = json.dumps({
                    "NAAMENC": encrypted_name,
                    "NAAMDEC": gedecodeerde_naam,
                    "SLEUTEL": caesarcode,
                    "ENCBO": encrypted_boodschap,
                    "DECBO": gedecodeerde_boodschap
                })
                mqtt_client.publish(MQTT_TOPIC, bericht)

                await asyncio.sleep(5)
                counter += 1

    except Exception as e:
        print("Fout opgetreden:", e)

print("Starten client...")
asyncio.run(client())