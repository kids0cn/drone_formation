/*
 * ESP32从机代码
 * 用于双机编队飞行的从机ESP32通信模块
 */

#include <WiFi.h>
#include <WiFiUdp.h>
#include <ArduinoJson.h>
#include <HardwareSerial.h>
#include <math.h>

// WiFi配置
const char* ssid = "DroneFormation";
const char* password = "12345678";

// UDP配置
WiFiUDP udp;
const uint16_t udp_port = 14551;
const char* master_ip = "192.168.4.1";
const uint16_t master_port = 14551;

// 串口配置
HardwareSerial px4_serial(2);  // UART2
#define PX4_RX_PIN 16
#define PX4_TX_PIN 17
#define BAUD_RATE 115200

// 系统配置
#define SYSTEM_ID 2
#define SEND_RATE 50  // Hz
#define SEND_INTERVAL (1000 / SEND_RATE)

// 编队配置
struct FormationConfig {
  float offset_x = -5.0;  // 前后偏移（米）
  float offset_y = 5.0;   // 左右偏移（米）
  float offset_z = 0.0;   // 上下偏移（米）
  float max_speed = 10.0; // 最大速度（m/s）
  float max_accel = 2.0;  // 最大加速度（m/s²）
};

FormationConfig formation_config;

// PID控制器
struct PIDController {
  float kp = 1.0;
  float ki = 0.1;
  float kd = 0.5;
  float integral = 0.0;
  float last_error = 0.0;
  float last_time = 0.0;
  float max_output = 10.0;
};

PIDController pid_x, pid_y, pid_z;

// 编队误差（全局变量，由executeFormationControl更新）
float formation_error_x = 0.0;
float formation_error_y = 0.0;
float formation_error_z = 0.0;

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
DroneState slave_state;

unsigned long last_send_time = 0;
unsigned long last_heartbeat_time = 0;
unsigned long last_control_time = 0;
unsigned int seq = 0;
bool master_connected = false;
unsigned long last_master_msg_time = 0;

void setup() {
  // 初始化串口
  Serial.begin(115200);
  px4_serial.begin(BAUD_RATE, SERIAL_8N1, PX4_RX_PIN, PX4_TX_PIN);
  
  Serial.println("=== PX4编队飞行系统 - 从机ESP32 ===");
  
  // 初始化WiFi
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("");
  Serial.print("WiFi连接成功，IP地址: ");
  Serial.println(WiFi.localIP());
  
  // 初始化UDP
  udp.begin(udp_port);
  
  // 初始化PID控制器
  pid_x.last_time = millis() / 1000.0;
  pid_y.last_time = millis() / 1000.0;
  pid_z.last_time = millis() / 1000.0;
  
  Serial.println("系统初始化完成");
}

void loop() {
  unsigned long current_time = millis();
  
  // 接收主机数据
  receiveMasterData();
  
  // 检查主机连接状态
  checkMasterConnection();
  
  // 从PX4读取数据
  readFromPX4();
  
  // 执行编队控制
  if (current_time - last_control_time >= SEND_INTERVAL) {
    executeFormationControl();
    last_control_time = current_time;
  }
  
  // 发送反馈给主机
  if (current_time - last_send_time >= SEND_INTERVAL) {
    sendFeedbackToMaster();
    last_send_time = current_time;
  }
  
  // 发送心跳包
  if (current_time - last_heartbeat_time >= 1000) {
    sendHeartbeat();
    last_heartbeat_time = current_time;
  }
}

void receiveMasterData() {
  int packet_size = udp.parsePacket();
  if (packet_size > 0) {
    char buffer[512];
    int len = udp.read(buffer, sizeof(buffer));
    buffer[len] = '\0';
    
    StaticJsonDocument<512> doc;
    DeserializationError error = deserializeJson(doc, buffer);
    
    if (!error) {
      String type = doc["type"];
      
      if (type == "state") {
        master_state.lat = doc["position"]["lat"];
        master_state.lon = doc["position"]["lon"];
        master_state.alt = doc["position"]["alt"];
        master_state.vx = doc["velocity"]["vx"];
        master_state.vy = doc["velocity"]["vy"];
        master_state.vz = doc["velocity"]["vz"];
        master_state.roll = doc["attitude"]["roll"];
        master_state.pitch = doc["attitude"]["pitch"];
        master_state.yaw = doc["attitude"]["yaw"];
        master_state.heading = doc["heading"];
        master_state.ground_speed = doc["ground_speed"];
        master_state.battery_voltage = doc["battery"]["voltage"];
        master_state.battery_remaining = doc["battery"]["remaining"];
        
        master_connected = true;
        last_master_msg_time = millis();
      } else if (type == "config") {
        formation_config.offset_x = doc["formation"]["offset"]["x"];
        formation_config.offset_y = doc["formation"]["offset"]["y"];
        formation_config.offset_z = doc["formation"]["offset"]["z"];
        formation_config.max_speed = doc["formation"]["max_speed"];
        formation_config.max_accel = doc["formation"]["max_accel"];
        
        Serial.println("收到编队配置");
      } else if (type == "heartbeat") {
        last_master_msg_time = millis();
      }
    }
  }
}

void checkMasterConnection() {
  if (millis() - last_master_msg_time > 2000) {
    if (master_connected) {
      Serial.println("警告：主机连接丢失！");
      master_connected = false;
      // 执行安全保护：悬停
      executeHover();
    }
  }
}

void readFromPX4() {
  // 从PX4读取MAVLink数据
  while (px4_serial.available()) {
    // 解析MAVLink消息
    // 更新slave_state
  }
}

float computePID(PIDController &pid, float error) {
  float current_time = millis() / 1000.0;
  float dt = current_time - pid.last_time;
  
  if (dt <= 0) return 0.0;
  
  // 比例项
  float p_term = pid.kp * error;
  
  // 积分项
  pid.integral += error * dt;
  float i_term = pid.ki * pid.integral;
  
  // 微分项
  float derivative = (error - pid.last_error) / dt;
  float d_term = pid.kd * derivative;
  
  // 计算输出
  float output = p_term + i_term + d_term;
  
  // 限制输出
  output = max(-pid.max_output, min(pid.max_output, output));
  
  // 更新状态
  pid.last_error = error;
  pid.last_time = current_time;
  
  return output;
}

void executeFormationControl() {
  if (!master_connected) return;
  
  // 计算目标位置（使用主机位置 + 编队偏移）
  // 注意：这里使用经纬度和高度作为位置参考
  // 实际应用中应该转换为NED坐标或使用本地坐标
  float target_lat = master_state.lat + (formation_config.offset_x / 111320.0);
  float target_lon = master_state.lon + (formation_config.offset_y / (111320.0 * cos(master_state.lat * PI / 180.0)));
  float target_alt = master_state.alt - formation_config.offset_z;  // NED坐标系下，Down为正
  
  // 计算位置误差
  float error_x = target_lat - slave_state.lat;
  float error_y = target_lon - slave_state.lon;
  float error_z = target_alt - slave_state.alt;
  
  // PID控制
  float vx_cmd = computePID(pid_x, error_x);
  float vy_cmd = computePID(pid_y, error_y);
  float vz_cmd = computePID(pid_z, error_z);
  
  // 速度限制
  vx_cmd = constrain(vx_cmd, -formation_config.max_speed, formation_config.max_speed);
  vy_cmd = constrain(vy_cmd, -formation_config.max_speed, formation_config.max_speed);
  vz_cmd = constrain(vz_cmd, -formation_config.max_speed, formation_config.max_speed);
  
  // 发送速度指令给PX4
  sendVelocityToPX4(vx_cmd, vy_cmd, vz_cmd);
  
  // 保存误差用于反馈（使用全局变量）
  formation_error_x = error_x;
  formation_error_y = error_y;
  formation_error_z = error_z;
}

void sendVelocityToPX4(float vx, float vy, float vz) {
  // 发送MAVLink SET_POSITION_TARGET_LOCAL_NED消息
  // 这里简化处理
}

void executeHover() {
  // 发送悬停指令给PX4
  sendVelocityToPX4(0, 0, 0);
}

void sendFeedbackToMaster() {
  StaticJsonDocument<512> doc;
  
  doc["type"] = "feedback";
  doc["timestamp"] = millis() / 1000.0;
  doc["seq"] = seq++;
  doc["system_id"] = SYSTEM_ID;
  
  JsonObject position = doc.createNestedObject("position");
  position["lat"] = slave_state.lat;
  position["lon"] = slave_state.lon;
  position["alt"] = slave_state.alt;
  
  JsonObject formation_error = doc.createNestedObject("formation_error");
  formation_error["dx"] = formation_error_x;
  formation_error["dy"] = formation_error_y;
  formation_error["dz"] = formation_error_z;
  
  JsonObject status = doc.createNestedObject("status");
  status["armed"] = slave_state.armed;
  status["mode"] = slave_state.flight_mode;
  status["battery"] = slave_state.battery_remaining;
  status["comm_quality"] = master_connected ? 100 : 0;
  
  char buffer[512];
  size_t len = serializeJson(doc, buffer);
  
  udp.beginPacket(master_ip, master_port);
  udp.write((uint8_t*)buffer, len);
  udp.endPacket();
}

void sendHeartbeat() {
  StaticJsonDocument<128> doc;
  doc["type"] = "heartbeat";
  doc["timestamp"] = millis() / 1000.0;
  doc["system_id"] = SYSTEM_ID;
  doc["status"] = master_connected ? "active" : "waiting";
  
  char buffer[128];
  size_t len = serializeJson(doc, buffer);
  
  udp.beginPacket(master_ip, master_port);
  udp.write((uint8_t*)buffer, len);
  udp.endPacket();
}
