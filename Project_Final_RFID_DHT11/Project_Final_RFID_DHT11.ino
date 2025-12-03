#include <SPI.h>
#include <MFRC522.h>
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <Adafruit_Sensor.h>
#include <DHT.h>

// --- NETWORK CONFIGURATION ---
const char* ssid = "RIUAEMFI";
const char* password = "";

// --- RC522 PIN CONFIGURATION ---
#define RST_PIN 22
#define SS_PIN 21

// --- DHT11 CONFIGURATION ---
#define DHT_PIN 4
#define DHT_TYPE DHT11
DHT dht(DHT_PIN, DHT_TYPE);

const char* rfidServerUrl = "http://172.26.48.217:5000/api/register_attendance";
const char* dhtServerUrl = "http://172.26.48.217:5000/api/dht_data";

MFRC522 mfrc522(SS_PIN, RST_PIN);

#define LED_R 25
#define LED_G 26
#define LED_B 27

unsigned long dhtSendInterval = 5000;
unsigned long lastDhtSend = 0;

void turnGreen() {
    digitalWrite(LED_R, HIGH);
    digitalWrite(LED_G, LOW);
    digitalWrite(LED_B, HIGH);
}

void turnRed() {
    digitalWrite(LED_R, LOW);
    digitalWrite(LED_G, HIGH);
    digitalWrite(LED_B, HIGH);
}

void turnOffLED() {
    digitalWrite(LED_R, HIGH);
    digitalWrite(LED_G, HIGH);
    digitalWrite(LED_B, HIGH);
}

void sendRfidAttendance(String rfid_uid_str) {
    if (WiFi.status() != WL_CONNECTED) {
        Serial.println("Error: WiFi disconnected. Cannot send RFID data.");
        turnRed();
        return;
    }
    
    HTTPClient http;
    http.begin(rfidServerUrl);
    http.addHeader("Content-Type", "application/json");

    StaticJsonDocument<100> doc;
    doc["rfid_uid"] = rfid_uid_str;

    String jsonPayload;
    serializeJson(doc, jsonPayload);

    Serial.println("Sending RFID data to server...");
    int httpResponseCode = http.POST(jsonPayload);

    if (httpResponseCode > 0) {
        String response = http.getString();
        Serial.print("Server response (");
        Serial.print(httpResponseCode);
        Serial.println("):");
        Serial.println(response);

        StaticJsonDocument<300> responseDoc;
        DeserializationError error = deserializeJson(responseDoc, response);

        if (!error) {
            String status = responseDoc["status"] | "none";
            if (status == "success") {
                Serial.println("✔ Access granted. Turning GREEN LED on.");
                turnGreen();
            }
            else if (status == "failure") {
                Serial.println("✖ Access denied. Turning RED LED on.");
                turnRed();
            } else {
                Serial.println("Warning: Unknown response received from server.");
                turnOffLED();
            }
        } else {
            Serial.println("Error: Failed to parse JSON from server.");
            turnRed();
        }

    } else {
        Serial.print("HTTP request error: ");
        Serial.println(httpResponseCode);
        turnRed();
    }
    http.end();
}

void sendDhtReading() {
    float h = dht.readHumidity();
    float t = dht.readTemperature();

    // Comprobación de errores de lectura
    if (isnan(h) || isnan(t)) {
        Serial.println("DHT11 reading failed. Skipping transmission.");
        return;
    }

    Serial.print("DHT Reading - Temp: ");
    Serial.print(t);
    Serial.print("°C, Humidity: ");
    Serial.print(h);
    Serial.println("%");

    if (WiFi.status() != WL_CONNECTED) {
        Serial.println("Error: WiFi disconnected. Cannot send DHT data.");
        return;
    }

    HTTPClient http;
    http.begin(dhtServerUrl);
    http.addHeader("Content-Type", "application/json");

    StaticJsonDocument<150> doc;
    doc["temperature"] = t;
    doc["humidity"] = h;

    String jsonPayload;
    serializeJson(doc, jsonPayload);

    Serial.println("Sending DHT data to server...");
    int httpResponseCode = http.POST(jsonPayload);

    if (httpResponseCode > 0) {
        Serial.print("DHT Server Response Status: ");
        Serial.println(httpResponseCode);
    } else {
        Serial.print("DHT HTTP request error: ");
        Serial.println(httpResponseCode);
    }
    http.end();
}


void setup() {
    Serial.begin(115200);
    SPI.begin();
    mfrc522.PCD_Init();
    dht.begin();

    pinMode(LED_R, OUTPUT);
    pinMode(LED_G, OUTPUT);
    pinMode(LED_B, OUTPUT);

    digitalWrite(LED_R, HIGH);
    digitalWrite(LED_G, HIGH);
    digitalWrite(LED_B, HIGH);

    Serial.println("Connecting to WiFi network...");
    WiFi.begin(ssid, password);
    while (WiFi.status() != WL_CONNECTED) {
        delay(500);
        Serial.print(".");
    }
    Serial.println("\nWiFi connected successfully.");
    Serial.print("Assigned IP address: ");
    Serial.println(WiFi.localIP());
}

void loop() {
    if (mfrc522.PICC_IsNewCardPresent() && mfrc522.PICC_ReadCardSerial()) {
        String rfid_uid_str = "";
        for (byte i = 0; i < mfrc522.uid.size; i++) {
            if (i > 0) rfid_uid_str += ":";
            if (mfrc522.uid.uidByte[i] < 0x10) rfid_uid_str += "0";
            rfid_uid_str += String(mfrc522.uid.uidByte[i], HEX);
        }
        rfid_uid_str.toUpperCase();

        Serial.print("Card detected. UID: ");
        Serial.println(rfid_uid_str);

        sendRfidAttendance(rfid_uid_str);
        
        delay(2000);
        turnOffLED();
        
        mfrc522.PICC_HaltA();
        mfrc522.PCD_StopCrypto1();
    }

    if (millis() - lastDhtSend >= dhtSendInterval) {
        sendDhtReading();
        lastDhtSend = millis();
    }
}