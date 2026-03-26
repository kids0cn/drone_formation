/*
 * PX4无人机编队飞行系统 - 主机ESP32代码
 * 功能：接收主机PX4状态数据，发送给从机ESP32
 */

#include <WiFi.h>
#include <AsyncUDP.h>
#include <ArduinoJson.h>
#include <MAVLink.h>

// ==================== 配置参数 ====================

// WiFi配置
const char* ssid = "DroneFormation";
const char* password = "12345678";

// 网络配置
const char* slave_ip = "192.168.4.2";
const int udp_port = 14551;         // ESP32间通信端口
const int mavlink_port = 14550;     // MAVLink端口

// UART配置 (连接PX4)
#define RXD2 16
#define TXD2 17
#define BAUD_RATE 115200

// 系统配置
#define SYSTEM_ID 1                 // 主机系统ID
#define COMPONENT_ID 1              // 组件ID
#define HEARTBEAT_INTERVAL 1000     // 心跳间隔 (ms)
#define STATE_SEND_INTERVAL 20      // 状态发送间隔 (ms) - 50Hz
#define SERIAL_TIMEOUT 100          // 串口超时 (ms)

// ==================== 全局变量 ====================

AsyncUDP udp;
HardwareSerial SerialPX4(2);        // UART2连接PX4

// 状态数据
struct DroneState {
    double latitude;
    double longitude;
    double altitude;
    double velocity_x;
    double velocity_y;
    double velocity_z;
    double roll;
    double pitch;
    double yaw;
    double heading;
    double ground_speed;
    double air_speed;
    double battery_voltage;
    double battery_remaining;
    uint64_t timestamp;
    uint32_t sequence;
};

DroneState master_state;
DroneState slave_state;

// 通信状态
unsigned long last_heartbeat = 0;
unsigned long last_state_send = 0;
unsigned long last_slave_heartbeat = 0;
bool slave_connected = false;

// MAVLink消息
mavlink_message_t msg;
mavlink_status_t status;

// ==================== 初始化 ====================

void setup() {
    // 初始化串口
    Serial.begin(115200);
    Serial.println("=== PX4编队飞行系统 - 主机ESP32 ===");

    // 初始化PX4串口
    SerialPX4.begin(BAUD_RATE, SERIAL_8N1, RXD2, TXD2);
    Serial.println("PX4串口初始化完成");

    // 初始化WiFi
    initWiFi();

    // 初始化UDP
    initUDP();

    // 初始化状态数据
    initState();

    Serial.println("系统初始化完成");
}

void initWiFi() {
    Serial.println("正在连接WiFi...");
    WiFi.mode(WIFI_STA);
    WiFi.begin(ssid, password);

    int attempts = 0;
    while (WiFi.status() != WL_CONNECTED && attempts < 20) {
        delay(500);
        Serial.print(".");
        attempts++;
    }

    if (WiFi.status() == WL_CONNECTED) {
        Serial.println("\nWiFi连接成功");
        Serial.print("IP地址: ");
        Serial.println(WiFi.localIP());
    } else {
        Serial.println("\nWiFi连接失败，创建热点...");
        WiFi.mode(WIFI_AP);
        WiFi.softAP(ssid, password);
        Serial.print("热点IP: ");
        Serial.println(WiFi.softAPIP());
    }
}

void initUDP() {
    if (udp.listen(udp_port)) {
        Serial.print("UDP监听端口: ");
        Serial.println(udp_port);

        udp.onPacket([](AsyncUDPPacket packet) {
            // 处理接收到的数据包
            handleUDPPacket(packet);
        });
    }
}

void initState() {
    memset(&master_state, 0, sizeof(DroneState));
    memset(&slave_state, 0, sizeof(DroneState));
    master_state.sequence = 0;
}

// ==================== 主循环 ====================

void loop() {
    unsigned long current_time = millis();

    // 读取PX4数据
    readPX4Data();

    // 发送心跳包
    if (current_time - last_heartbeat >= HEARTBEAT_INTERVAL) {
        sendHeartbeat();
        last_heartbeat = current_time;
    }

    // 发送状态数据给从机
    if (current_time - last_state_send >= STATE_SEND_INTERVAL) {
        sendStateToSlave();
        last_state_send = current_time;
    }

    // 检查从机连接状态
    checkSlaveConnection();

    // 转发数据给地面站
    forwardToGroundStation();
}

// ==================== PX4数据读取 ====================

void readPX4Data() {
    while (SerialPX4.available()) {
        uint8_t byte = SerialPX4.read();
        if (mavlink_parse_char(MAVLINK_COMM_0, byte, &msg, &status)) {
            processMAVLinkMessage(msg);
        }
    }
}

void processMAVLinkMessage(mavlink_message_t& msg) {
    switch (msg.msgid) {
        case MAVLINK_MSG_ID_HEARTBEAT:
            // 处理心跳包
            break;

        case MAVLINK_MSG_ID_GLOBAL_POSITION_INT:
            // 全局位置信息
            mavlink_global_position_int_t pos;
            mavlink_msg_global_position_int_decode(&msg, &pos);
            master_state.latitude = pos.lat / 1e7;
            master_state.longitude = pos.lon / 1e7;
            master_state.altitude = pos.alt / 1000.0;
            master_state.velocity_x = pos.vx / 100.0;
            master_state.velocity_y = pos.vy / 100.0;
            master_state.velocity_z = pos.vz / 100.0;
            master_state.heading = pos.hdg / 100.0;
            break;

        case MAVLINK_MSG_ID_ATTITUDE:
            // 姿态信息
            mavlink_attitude_t att;
            mavlink_msg_attitude_decode(&msg, &att);
            master_state.roll = att.roll;
            master_state.pitch = att.pitch;
            master_state.yaw = att.yaw;
            break;

        case MAVLINK_MSG_ID_VFR_HUD:
            // VFR HUD信息
            mavlink_vfr_hud_t hud;
            mavlink_msg_vfr_hud_decode(&msg, &hud);
            master_state.ground_speed = hud.groundspeed;
            master_state.air_speed = hud.airspeed;
            break;

        case MAVLINK_MSG_ID_BATTERY_STATUS:
            // 电池状态
            mavlink_battery_status_t bat;
            mavlink_msg_battery_status_decode(&msg, &bat);
            master_state.battery_voltage = bat.voltages[0] / 1000.0;
            master_state.battery_remaining = bat.battery_remaining;
            break;

        case MAVLINK_MSG_ID_SYS_STATUS:
            // 系统状态
            mavlink_sys_status_t sys;
            mavlink_msg_sys_status_decode(&msg, &sys);
            master_state.battery_voltage = sys.voltage_battery / 1000.0;
            master_state.battery_remaining = sys.battery_remaining;
            break;
    }
}

// ==================== 数据发送 ====================

void sendHeartbeat() {
    StaticJsonDocument<200> doc;
    doc["type"] = "heartbeat";
    doc["timestamp"] = millis() / 1000.0;
    doc["system_id"] = SYSTEM_ID;
    doc["status"] = "active";

    char buffer[200];
    serializeJson(doc, buffer, sizeof(buffer));

    // 发送给从机
    sendUDP(slave_ip, udp_port, buffer);

    // 发送给地面站
    sendUDP("192.168.4.255", mavlink_port, buffer);
}

void sendStateToSlave() {
    StaticJsonDocument<512> doc;
    doc["type"] = "state";
    doc["timestamp"] = millis() / 1000.0;
    doc["seq"] = master_state.sequence++;

    JsonObject position = doc.createNestedObject("position");
    position["lat"] = master_state.latitude;
    position["lon"] = master_state.longitude;
    position["alt"] = master_state.altitude;

    JsonObject velocity = doc.createNestedObject("velocity");
    velocity["vx"] = master_state.velocity_x;
    velocity["vy"] = master_state.velocity_y;
    velocity["vz"] = master_state.velocity_z;

    JsonObject attitude = doc.createNestedObject("attitude");
    attitude["roll"] = master_state.roll;
    attitude["pitch"] = master_state.pitch;
    attitude["yaw"] = master_state.yaw;

    doc["heading"] = master_state.heading;
    doc["ground_speed"] = master_state.ground_speed;
    doc["air_speed"] = master_state.air_speed;

    JsonObject battery = doc.createNestedObject("battery");
    battery["voltage"] = master_state.battery_voltage;
    battery["remaining"] = master_state.battery_remaining;

    char buffer[512];
    serializeJson(doc, buffer, sizeof(buffer));

    sendUDP(slave_ip, udp_port, buffer);
}

void sendUDP(const char* ip, int port, const char* data) {
    AsyncUDPMessage message;
    message.print(data);
    udp.sendTo(message, IPAddress(ip), port);
}

// ==================== 数据接收处理 ====================

void handleUDPPacket(AsyncUDPPacket packet) {
    // 解析JSON数据
    StaticJsonDocument<512> doc;
    DeserializationError error = deserializeJson(doc, packet.data(), packet.length());

    if (error) {
        Serial.print("JSON解析错误: ");
        Serial.println(error.c_str());
        return;
    }

    const char* type = doc["type"];

    if (strcmp(type, "heartbeat") == 0) {
        // 处理从机心跳
        int system_id = doc["system_id"];
        if (system_id == 2) {  // 从机系统ID
            last_slave_heartbeat = millis();
            slave_connected = true;
        }
    } else if (strcmp(type, "feedback") == 0) {
        // 处理从机状态反馈
        processSlaveFeedback(doc);
    }
}

void processSlaveFeedback(JsonDocument& doc) {
    // 更新从机状态
    slave_state.latitude = doc["position"]["lat"];
    slave_state.longitude = doc["position"]["lon"];
    slave_state.altitude = doc["position"]["alt"];

    slave_state.velocity_x = doc["velocity"]["vx"];
    slave_state.velocity_y = doc["velocity"]["vy"];
    slave_state.velocity_z = doc["velocity"]["vz"];

    // 转发给地面站
    char buffer[512];
    serializeJson(doc, buffer, sizeof(buffer));
    sendUDP("192.168.4.255", mavlink_port, buffer);
}

// ==================== 连接状态检查 ====================

void checkSlaveConnection() {
    unsigned long current_time = millis();
    if (current_time - last_slave_heartbeat > 2000) {  // 2秒超时
        if (slave_connected) {
            slave_connected = false;
            Serial.println("警告: 从机连接丢失");
        }
    }
}

// ==================== 地面站通信 ====================

void forwardToGroundStation() {
    // 转发PX4 MAVLink消息到地面站
    while (SerialPX4.available()) {
        uint8_t byte = SerialPX4.read();
        if (mavlink_parse_char(MAVLINK_COMM_0, byte, &msg, &status)) {
            // 转发到地面站
            uint8_t buffer[MAVLINK_MAX_PACKET_LEN];
            uint16_t len = mavlink_msg_to_send_buffer(buffer, &msg);

            // 通过UDP发送给地面站
            AsyncUDPMessage message;
            message.write(buffer, len);
            udp.sendTo(message, IPAddress("192.168.4.255"), mavlink_port);
        }
    }
}

// ==================== 辅助函数 ====================

void printState() {
    Serial.println("=== 主机状态 ===");
    Serial.print("位置: ");
    Serial.print(master_state.latitude, 6);
    Serial.print(", ");
    Serial.print(master_state.longitude, 6);
    Serial.print(", ");
    Serial.println(master_state.altitude, 2);

    Serial.print("速度: ");
    Serial.print(master_state.velocity_x, 2);
    Serial.print(", ");
    Serial.print(master_state.velocity_y, 2);
    Serial.print(", ");
    Serial.println(master_state.velocity_z, 2);

    Serial.print("姿态: ");
    Serial.print(master_state.roll, 3);
    Serial.print(", ");
    Serial.print(master_state.pitch, 3);
    Serial.print(", ");
    Serial.println(master_state.yaw, 3);

    Serial.print("电池: ");
    Serial.print(master_state.battery_voltage, 1);
    Serial.print("V, ");
    Serial.print(master_state.battery_remaining);
    Serial.println("%");
}
