// Пилот: ESP32 + Wi-Fi + MQTT + датчик + реле.
// Замените пины, Wi-Fi и MQTT-сервер под своё устройство.
#include <WiFi.h>
#include <PubSubClient.h>
#include <DHT.h>

#define DHTPIN 4
#define DHTTYPE DHT22
#define RELAY_PIN 5

const char* WIFI_SSID = "ВАШ_WIFI";
const char* WIFI_PASS = "ВАШ_ПАРОЛЬ";
const char* MQTT_HOST = "192.168.1.10";
const int   MQTT_PORT = 1883;
const char* MQTT_TOPIC_DATA = "home/room1/data";
const char* MQTT_TOPIC_CMD  = "home/room1/cmd";

WiFiClient espClient;
PubSubClient mqtt(espClient);
DHT dht(DHTPIN, DHTTYPE);

void connectWifi() {
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) delay(500);
}

void onMessage(char* topic, byte* payload, unsigned int len) {
  String cmd;
  for (unsigned int i = 0; i < len; i++) cmd += (char)payload[i];
  if (cmd == "on") digitalWrite(RELAY_PIN, HIGH);
  if (cmd == "off") digitalWrite(RELAY_PIN, LOW);
}

void connectMqtt() {
  while (!mqtt.connected()) {
    mqtt.connect("esp32-room1");
    mqtt.subscribe(MQTT_TOPIC_CMD);
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(RELAY_PIN, OUTPUT);
  dht.begin();
  connectWifi();
  mqtt.setServer(MQTT_HOST, MQTT_PORT);
  mqtt.setCallback(onMessage);
  connectMqtt();
}

void loop() {
  if (!mqtt.connected()) connectMqtt();
  mqtt.loop();

  static unsigned long last = 0;
  if (millis() - last > 10000) {
    last = millis();
    float t = dht.readTemperature();
    float h = dht.readHumidity();
    String data = String("{\"temp\":") + t + ",\"hum\":" + h + "}";
    mqtt.publish(MQTT_TOPIC_DATA, data.c_str());
  }
}
