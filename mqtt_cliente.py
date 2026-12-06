
import socket
import dns.resolver
import paho.mqtt.client as mqtt

BROKER_HOST = "broker.hivemq.com"
BROKER_IP_RESPALDO = "3.76.15.224"
PUERTO = 1883
TOPICO_MEDICIONES = "wokwi-weather"


def resolver_broker():
    # 1. DNS normal de Windows
    try:
        return socket.gethostbyname(BROKER_HOST)
    except socket.gaierror:
        pass

    # 2. DNS de Cloudflare y Google
    try:
        r = dns.resolver.Resolver(configure=False)
        r.nameservers = ["1.1.1.1", "8.8.8.8"]
        r.lifetime = 5
        return r.resolve(BROKER_HOST, "A")[0].to_text()
    except Exception:
        pass

    # 3. IP de respaldo
    return BROKER_IP_RESPALDO


class ClienteMQTT:

    def __init__(self):
        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2,
            client_id="tkinter_cultivos_" + socket.gethostname(),
        )

        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message
        self.client.on_disconnect = self._on_disconnect

        self.conectado = False

    def _on_connect(self, client, userdata, flags,
                    reason_code, properties):

        self.conectado = (reason_code == 0)

        if self.conectado:
            print("MQTT conectado")
            client.subscribe(TOPICO_MEDICIONES)
            print("Suscripcion a mediciones solicitada")
        else:
            print(f"Error MQTT: {reason_code}")

    def _on_message(self, client, userdata, msg):
        print("Datos recibidos:", msg.payload.decode())

    def _on_disconnect(self, client, userdata,
                       disconnect_flags, reason_code, properties):

        self.conectado = False
        print("MQTT desconectado:", reason_code)

    def conectar(self):
        ip = resolver_broker()
        print("Conectando a", ip)

        self.client.connect(ip, PUERTO, keepalive=60)
        self.client.loop_start()

    def publicar(self, topic, mensaje):
        if self.conectado:
            self.client.publish(topic, mensaje)
        else:
            print("Aun no hay conexion MQTT")
