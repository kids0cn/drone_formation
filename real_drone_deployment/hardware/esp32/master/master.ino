/*
 * ESP32主机代码
 * 用于双机编队飞行的主机ESP32通信模块
 */

#include <WiFi.h>
#include <WiFiUdp.h>
#include <ArduinoJson.h>
#include <HardwareSerial.h>

// WiFi配置
const char* ssid = "DroneFormation";
const char* password = "12345678";

// UDP配置
WiFiUDP udp;
const uint16_t udp_port = 14551;
const char* slave_ip = "192.168.4.2";
const uint16_t slave_port = 14551;

// 串口配置
HardwareSerial px4_serial(2);  // UART2
#define PX4_RX_PIN 16
#define PX4_TX_PIN 17
#define BAUD_RATE 115200

// 系统配置
#define SYSTEM_ID 1
#define SEND_RATE 50  // Hz
#define SEND_INTERVAL (1000 / SEND_RATE)

// 数据结构
struct DroneState {
  double lat = 31.230416;
  double lon = 121.473701;
  double alt = 0.0;
  double vx = 0.0;
  double vy = 0.0;
  double vz = 0.0;
  double roll = 0.0;
  double pitch = 0.0;
  double yaw = 0.0;
  double heading = 0.0;
  double ground_speed = 0.0;
  double battery_voltage = 12.6;
  int battery_remaining = 100;
  bool armed = false;
  String flight_mode = "MANUAL";
};

DroneState master_state;
DroneState slave_feedback;

unsigned long last_send_time = 0;
unsigned long last_heartbeat_time = 0;
unsigned int seq = 0;

void setup() {
  // 初始化串口
  Serial.begin(115200);
  px4_serial.begin(BAUD_RATE, SERIAL_8N1, PX4_RX_PIN, PX4_TX_PIN);
  
  Serial.println("=== PX4编队飞行系统 - 主机ESP32 ===");
  
  // 初始化WiFi
  WiFi.softAP(ssid, password);
  Serial.print("AP IP地址: ");
  Serial.println(WiFi.softAPIP());
  
  // 初始化UDP
  udp.begin(udp_port);
  
  Serial.println("系统初始化完成");
}

void loop() {
  unsigned long current_time = millis();
  
  // 从PX4读取数据
  readFromPX4();
  
  // 发送状态数据给从机
  if (current_time - last_send_time >= SEND_INTERVAL) {
    sendStateToSlave();
    last_send_time = current_time;
  }
  
  // 发送心跳包
  if (current_time - last_heartbeat_time >= 1000) {
    sendHeartbeat();
    last_heartbeat_time = current_time;
  }
  
  // 接收从机反馈
  receiveSlaveFeedback();
  
  // 转发数据给地面站
  forwardToGroundStation();
}

void readFromPX4() {
  // 从PX4读取MAVLink数据
  // 这里简化处理，实际应该解析MAVLink消息
  while (px4_serial.available()) {
    // 解析MAVLink消息
    // 更新master_state
  }
}

void sendStateToSlave() {
  // 创建JSON数据
  StaticJsonDocument<512> doc;
  
  doc["type"] = "state";
  doc["timestamp"] = millis() / 1000.0;
  doc["seq"] = seq++;
  doc["system_id"] = SYSTEM_ID;
  
  JsonObject position = doc.createNestedObject("position");
  position["lat"] = master_state.lat;
  position["lon"] = master_state.lon;
  position["alt"] = master_state.alt;
  
  JsonObject velocity = doc.createNestedObject("velocity");
  velocity["vx"] = master_state.vx;
  velocity["vy"] = master_state.vy;
  velocity["vz"] = master_state.vz;
  
  JsonObject attitude = doc.createNestedObject("attitude");
  attitude["roll"] = master_state.roll;
  attitude["pitch"] = master_state.pitch;
  attitude["yaw"] = master_state.yaw;
  
  doc["heading"] = master_state.heading;
  doc["ground_speed"] = master_state.ground_speed;
  
  JsonObject battery = doc.createNestedObject("battery");
  battery["voltage"] = master_state.battery_voltage;
  battery["remaining"] = master_state.battery_remaining;
  
  // 序列化并发送
  char buffer[512];
  size_t len = serializeJson(doc, buffer);
  
  udp.beginPacket(slave_ip, slave_port);
  udp.write((uint8_t*)buffer, len);
  udp.endPacket();
}

void sendHeartbeat() {
  StaticJsonDocument<128> doc;
  doc["type"] = "heartbeat";
  doc["timestamp"] = millis() / 1000.0;
  doc["system_id"] = SYSTEM_ID;
  doc["status"] = "active";
  
  char buffer[128];
  size_t len = serializeJson(doc, buffer);
  
  udp.beginPacket(slave_ip, slave_port);
  udp.write((uint8_t*)buffer, len);
  udp.endPacket();
}

void receiveSlaveFeedback() {
  int packet_size = udp.parsePacket();
  if (packet_size > 0) {
    char buffer[512];
    int len = udp.read(buffer, sizeof(buffer));
    buffer[len] = '\0';
    
    StaticJsonDocument<512> doc;
    DeserializationError error = deserializeJson(doc, buffer);
    
    if (!error) {
      String type = doc["type"];
      if (type == "feedback") {
        slave_feedback.lat = doc["position"]["lat"];
        slave_feedback.lon = doc["position"]["lon"];
        slave_feedback.alt = doc["position"]["alt"];
        
        Serial.print("从机反馈: ");
        Serial.print("位置误差 x=");
        Serial.print(doc["formation_error"]["dx"]);
        Serial.print(" y=");
        Serial.print(doc["formation_error"]["dy"]);
        Serial.print(" z=");
        Serial.println(doc["formation_error"]["dz"]);
      }
    }
  }
}

void forwardToGroundStation() {
  // 转发数据到地面站（端口14552）
  // 地面站监听端口14552
  // 这里简化处理，实际应该发送完整的状态数据
  StaticJsonDocument<256> doc;
  doc["type"] = "ground_station_update";
  doc["system_id"] = SYSTEM_ID;
  doc["timestamp"] = millis() / 1000.0;
  
  JsonObject position = doc.createNestedObject("position");
  position["lat"] = master_state.lat;
  position["lon"] = master_state.lon;
  position["alt"] = master_state.alt;
  
  char buffer[256];
  size_t len = serializeJson(doc, buffer);
  
  // 地面站IP（假设在同一网络）
  IPAddress gs_ip(192, 168, 4, 255);  // 广播地址
  udp.beginPacket(gs_ip, 14552);
  udp.write((uint8_t*)buffer, len);
  udp.endPacket();
}
