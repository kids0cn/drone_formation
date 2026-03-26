/*
 * PX4无人机编队飞行系统 - 从机ESP32代码
 * 功能：接收主机状态数据，计算编队控制指令，发送给从机PX4
 */

#include <WiFi.h>
#include <AsyncUDP.h>
#include <ArduinoJson.h>
#include <MAVLink.h>
#include <math.h>

// ==================== 配置参数 ====================

// WiFi配置
const char* ssid = "DroneFormation";
const char* password = "12345678";

// 网络配置
const char* master_ip = "192.168.4.1";
const int udp_port = 14551;         // ESP32间通信端口
const int mavlink_port = 14550;     // MAVLink端口

// UART配置 (连接PX4)
#define RXD2 16
#define TXD2 17
#define BAUD_RATE 115200

// 系统配置
#define SYSTEM_ID 2                 // 从机系统ID
#define COMPONENT_ID 1              // 组件ID
#define HEARTBEAT_INTERVAL 1000     // 心跳间隔 (ms)
#define CONTROL_INTERVAL 20         // 控制间隔 (ms) - 50Hz
#define SERIAL_TIMEOUT 100          // 串口超时 (ms)

// 编队配置
#define FORMATION_OFFSET_X -5.0     // X轴偏移 (米，前为正)
#define FORMATION_OFFSET_Y 5.0      // Y轴偏移 (米，右为正)
#define FORMATION_OFFSET_Z 0.0      // Z轴偏移 (米，上为正)
#define MAX_SPEED 10.0              // 最大速度 (m/s)
#define MAX_ACCEL 2.0               // 最大加速度 (m/s²)
#define HOLD_DISTANCE 3.0           // 保持距离阈值 (米)

// PID参数
#define KP_XY 1.0                   // XY轴比例增益
#define KI_XY 0.1                   // XY轴积分增益
#define KD_XY 0.5                   // XY轴微分增益
#define KP_Z 1.0                    // Z轴比例增益
#define KI_Z 0.1                    // Z轴积分增益
#define KD_Z 0.5                    // Z轴微分增益

// 安全配置
#define LOST_LINK_TIMEOUT 2.0       // 通信丢失超时 (秒)
#define MAX_ALTITUDE 100.0          // 最大高度 (米)
#define GEOFENCE_RADIUS 500.0       // 地理围栏半径 (米)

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

// 控制变量
struct ControlOutput {
    double vx_cmd;
    double vy_cmd;
    double vz_cmd;
};

ControlOutput control_output;

// PID积分项
double integral_x = 0.0;
double integral_y = 0.0;
double integral_z = 0.0;

// 上一次误差
double last_error_x = 0.0;
double last_error_y = 0.0;
double last_error_z = 0.0;

// 通信状态
unsigned long last_heartbeat = 0;
unsigned long last_control = 0;
unsigned long last_master_heartbeat = 0;
bool master_connected = false;

// MAVLink消息
mavlink_message_t msg;
mavlink_status_t status;

// 地理围栏中心点
double geofence_center_lat = 0.0;
double geofence_center_lon = 0.0;
bool geofence_initialized = false;

// ==================== 初始化 ====================

void setup() {
    // 初始化串口
    Serial.begin(115200);
    Serial.println("=== PX4编队飞行系统 - 从机ESP32 ===");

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
    memset(&control_output, 0, sizeof(ControlOutput));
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

    // 执行编队控制
    if (current_time - last_control >= CONTROL_INTERVAL) {
        if (master_connected) {
            executeFormationControl();
        }
        last_control = current_time;
    }

    // 检查主机连接状态
    checkMasterConnection();

    // 安全检查
    performSafetyCheck();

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
            slave_state.latitude = pos.lat / 1e7;
            slave_state.longitude = pos.lon / 1e7;
            slave_state.altitude = pos.alt / 1000.0;
            slave_state.velocity_x = pos.vx / 100.0;
            slave_state.velocity_y = pos.vy / 100.0;
            slave_state.velocity_z = pos.vz / 100.0;
            slave_state.heading = pos.hdg / 100.0;

            // 初始化地理围栏中心点
            if (!geofence_initialized) {
                geofence_center_lat = slave_state.latitude;
                geofence_center_lon = slave_state.longitude;
                geofence_initialized = true;
            }
            break;

        case MAVLINK_MSG_ID_ATTITUDE:
            // 姿态信息
            mavlink_attitude_t att;
            mavlink_msg_attitude_decode(&msg, &att);
            slave_state.roll = att.roll;
            slave_state.pitch = att.pitch;
            slave_state.yaw = att.yaw;
            break;

        case MAVLINK_MSG_ID_VFR_HUD:
            // VFR HUD信息
            mavlink_vfr_hud_t hud;
            mavlink_msg_vfr_hud_decode(&msg, &hud);
            slave_state.ground_speed = hud.groundspeed;
            slave_state.air_speed = hud.airspeed;
            break;

        case MAVLINK_MSG_ID_BATTERY_STATUS:
            // 电池状态
            mavlink_battery_status_t bat;
            mavlink_msg_battery_status_decode(&msg, &bat);
            slave_state.battery_voltage = bat.voltages[0] / 1000.0;
            slave_state.battery_remaining = bat.battery_remaining;
            break;

        case MAVLINK_MSG_ID_SYS_STATUS:
            // 系统状态
            mavlink_sys_status_t sys;
            mavlink_msg_sys_status_decode(&msg, &sys);
            slave_state.battery_voltage = sys.voltage_battery / 1000.0;
            slave_state.battery_remaining = sys.battery_remaining;
            break;
    }
}

// ==================== 编队控制算法 ====================

void executeFormationControl() {
    // 计算目标位置（NED坐标系）
    double target_north, target_east, target_down;
    calculateTargetPosition(target_north, target_east, target_down);

    // 计算当前位置（NED坐标系）
    double current_north, current_east, current_down;
    gpsToNED(slave_state.latitude, slave_state.longitude, slave_state.altitude,
             master_state.latitude, master_state.longitude, master_state.altitude,
             current_north, current_east, current_down);

    // 计算位置误差
    double error_x = target_north - current_north;
    double error_y = target_east - current_east;
    double error_z = target_down - current_down;

    // PID控制
    control_output.vx_cmd = pidControl(error_x, last_error_x, integral_x, KP_XY, KI_XY, KD_XY);
    control_output.vy_cmd = pidControl(error_y, last_error_y, integral_y, KP_XY, KI_XY, KD_XY);
    control_output.vz_cmd = pidControl(error_z, last_error_z, integral_z, KP_Z, KI_Z, KD_Z);

    // 速度限制
    control_output.vx_cmd = constrain(control_output.vx_cmd, -MAX_SPEED, MAX_SPEED);
    control_output.vy_cmd = constrain(control_output.vy_cmd, -MAX_SPEED, MAX_SPEED);
    control_output.vz_cmd = constrain(control_output.vz_cmd, -MAX_SPEED, MAX_SPEED);

    // 更新上一次误差
    last_error_x = error_x;
    last_error_y = error_y;
    last_error_z = error_z;

    // 发送控制指令给PX4
    sendVelocityCommand(control_output.vx_cmd, control_output.vy_cmd, control_output.vz_cmd);

    // 发送状态反馈
    sendFeedback(error_x, error_y, error_z);
}

void calculateTargetPosition(double& north, double& east, double& down) {
    // 将编队偏移转换为NED坐标
    // 考虑主机的航向角，将偏移旋转到正确的方向
    double heading_rad = master_state.heading * M_PI / 180.0;

    // 旋转偏移量
    double offset_north = FORMATION_OFFSET_X * cos(heading_rad) - FORMATION_OFFSET_Y * sin(heading_rad);
    double offset_east = FORMATION_OFFSET_X * sin(heading_rad) + FORMATION_OFFSET_Y * cos(heading_rad);
    double offset_down = -FORMATION_OFFSET_Z;  // NED坐标系

    // 计算目标位置
    north = offset_north;
    east = offset_east;
    down = offset_down;
}

double pidControl(double error, double& last_error, double& integral, double kp, double ki, double kd) {
    // 积分项
    integral += error * (CONTROL_INTERVAL / 1000.0);

    // 积分限幅
    integral = constrain(integral, -10.0, 10.0);

    // 微分项
    double derivative = (error - last_error) / (CONTROL_INTERVAL / 1000.0);

    // PID输出
    double output = kp * error + ki * integral + kd * derivative;

    return output;
}

// ==================== 坐标转换 ====================

void gpsToNED(double lat, double lon, double alt,
              double ref_lat, double ref_lon, double ref_alt,
              double& north, double& east, double& down) {
    // GPS坐标转NED坐标
    north = (lat - ref_lat) * 111320.0;
    east = (lon - ref_lon) * 111320.0 * cos(ref_lat * M_PI / 180.0);
    down = -(alt - ref_alt);  // NED坐标系
}

void nedToGPS(double north, double east, double down,
              double ref_lat, double ref_lon, double ref_alt,
              double& lat, double& lon, double& alt) {
    // NED坐标转GPS坐标
    lat = ref_lat + north / 111320.0;
    lon = ref_lon + east / (111320.0 * cos(ref_lat * M_PI / 180.0));
    alt = ref_alt - down;
}

// ==================== PX4控制指令 ====================

void sendVelocityCommand(double vx, double vy, double vz) {
    // 发送速度控制指令给PX4
    mavlink_message_t msg;
    uint8_t buffer[MAVLINK_MAX_PACKET_LEN];

    // 设置目标速度（NED坐标系）
    mavlink_msg_set_position_target_local_ned_pack(
        SYSTEM_ID,
        COMPONENT_ID,
        &msg,
        millis(),                           // 时间戳
        1,                                  // 目标系统
        1,                                  // 目标组件
        MAV_FRAME_LOCAL_NED,                // 坐标系
        0b0000111111000111,                 // 类型掩码（仅速度）
        0, 0, 0,                            // 位置（不使用）
        vx, vy, vz,                         // 速度
        0, 0, 0,                            // 加速度（不使用）
        0, 0                                // 偏航角（不使用）
    );

    uint16_t len = mavlink_msg_to_send_buffer(buffer, &msg);
    SerialPX4.write(buffer, len);
}

void sendPositionCommand(double lat, double lon, double alt) {
    // 发送位置控制指令给PX4
    mavlink_message_t msg;
    uint8_t buffer[MAVLINK_MAX_PACKET_LEN];

    mavlink_msg_set_position_target_global_int_pack(
        SYSTEM_ID,
        COMPONENT_ID,
        &msg,
        millis(),                           // 时间戳
        1,                                  // 目标系统
        1,                                  // 目标组件
        MAV_FRAME_GLOBAL_RELATIVE_ALT_INT,  // 坐标系
        0b0000111111111000,                 // 类型掩码（仅位置）
        (int32_t)(lat * 1e7),               // 纬度
        (int32_t)(lon * 1e7),               // 经度
        alt,                                // 高度
        0, 0, 0,                            // 速度（不使用）
        0, 0, 0,                            // 加速度（不使用）
        0, 0                                // 偏航角（不使用）
    );

    uint16_t len = mavlink_msg_to_send_buffer(buffer, &msg);
    SerialPX4.write(buffer, len);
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

    // 发送给主机
    sendUDP(master_ip, udp_port, buffer);

    // 发送给地面站
    sendUDP("192.168.4.255", mavlink_port, buffer);
}

void sendFeedback(double error_x, double error_y, double error_z) {
    StaticJsonDocument<512> doc;
    doc["type"] = "feedback";
    doc["timestamp"] = millis() / 1000.0;
    doc["seq"] = master_state.sequence++;

    JsonObject position = doc.createNestedObject("position");
    position["lat"] = slave_state.latitude;
    position["lon"] = slave_state.longitude;
    position["alt"] = slave_state.altitude;

    JsonObject velocity = doc.createNestedObject("velocity");
    velocity["vx"] = slave_state.velocity_x;
    velocity["vy"] = slave_state.velocity_y;
    velocity["vz"] = slave_state.velocity_z;

    JsonObject formation_error = doc.createNestedObject("formation_error");
    formation_error["dx"] = error_x;
    formation_error["dy"] = error_y;
    formation_error["dz"] = error_z;

    JsonObject control = doc.createNestedObject("control_output");
    control["vx_cmd"] = control_output.vx_cmd;
    control["vy_cmd"] = control_output.vy_cmd;
    control["vz_cmd"] = control_output.vz_cmd;

    JsonObject status = doc.createNestedObject("status");
    status["armed"] = true;  // 需要从PX4获取
    status["mode"] = "OFFBOARD";
    status["battery"] = slave_state.battery_remaining;
    status["comm_quality"] = master_connected ? 95 : 0;

    char buffer[512];
    serializeJson(doc, buffer, sizeof(buffer));

    // 发送给主机
    sendUDP(master_ip, udp_port, buffer);

    // 发送给地面站
    sendUDP("192.168.4.255", mavlink_port, buffer);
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
        // 处理主机心跳
        int system_id = doc["system_id"];
        if (system_id == 1) {  // 主机系统ID
            last_master_heartbeat = millis();
            master_connected = true;
        }
    } else if (strcmp(type, "state") == 0) {
        // 处理主机状态数据
        processMasterState(doc);
    } else if (strcmp(type, "config") == 0) {
        // 处理配置数据
        processConfig(doc);
    }
}

void processMasterState(JsonDocument& doc) {
    // 更新主机状态
    master_state.latitude = doc["position"]["lat"];
    master_state.longitude = doc["position"]["lon"];
    master_state.altitude = doc["position"]["alt"];

    master_state.velocity_x = doc["velocity"]["vx"];
    master_state.velocity_y = doc["velocity"]["vy"];
    master_state.velocity_z = doc["velocity"]["vz"];

    master_state.roll = doc["attitude"]["roll"];
    master_state.pitch = doc["attitude"]["pitch"];
    master_state.yaw = doc["attitude"]["yaw"];

    master_state.heading = doc["heading"];
    master_state.ground_speed = doc["ground_speed"];
    master_state.air_speed = doc["air_speed"];

    master_state.battery_voltage = doc["battery"]["voltage"];
    master_state.battery_remaining = doc["battery"]["remaining"];

    master_state.timestamp = doc["timestamp"];
    master_state.sequence = doc["seq"];
}

void processConfig(JsonDocument& doc) {
    // 处理编队配置
    Serial.println("收到配置更新");
    // 这里可以动态更新编队参数
}

// ==================== 连接状态检查 ====================

void checkMasterConnection() {
    unsigned long current_time = millis();
    if (current_time - last_master_heartbeat > 2000) {  // 2秒超时
        if (master_connected) {
            master_connected = false;
            Serial.println("警告: 主机连接丢失");
            // 执行安全保护
            executeLostLinkProcedure();
        }
    }
}

// ==================== 安全检查 ====================

void performSafetyCheck() {
    // 检查高度限制
    if (slave_state.altitude > MAX_ALTITUDE) {
        Serial.println("警告: 超出最大高度限制");
        sendPositionCommand(slave_state.latitude, slave_state.longitude, MAX_ALTITUDE - 5.0);
    }

    // 检查地理围栏
    if (geofence_initialized) {
        double distance = calculateDistance(
            slave_state.latitude, slave_state.longitude,
            geofence_center_lat, geofence_center_lon
        );

        if (distance > GEOFENCE_RADIUS) {
            Serial.println("警告: 超出地理围栏");
            // 返航到围栏中心
            sendPositionCommand(geofence_center_lat, geofence_center_lon, slave_state.altitude);
        }
    }

    // 检查电池电量
    if (slave_state.battery_remaining < 20) {
        Serial.println("警告: 电池电量低");
        // 返航
        sendPositionCommand(geofence_center_lat, geofence_center_lon, 0);
    }
}

double calculateDistance(double lat1, double lon1, double lat2, double lon2) {
    // 计算两个GPS点之间的距离（米）
    double dlat = (lat2 - lat1) * 111320.0;
    double dlon = (lon2 - lon1) * 111320.0 * cos(lat1 * M_PI / 180.0);
    return sqrt(dlat * dlat + dlon * dlon);
}

void executeLostLinkProcedure() {
    // 通信丢失处理程序
    Serial.println("执行通信丢失保护程序");

    // 悬停在当前位置
    sendVelocityCommand(0, 0, 0);

    // 或者返航
    // sendPositionCommand(geofence_center_lat, geofence_center_lon, 0);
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
    Serial.println("=== 从机状态 ===");
    Serial.print("位置: ");
    Serial.print(slave_state.latitude, 6);
    Serial.print(", ");
    Serial.print(slave_state.longitude, 6);
    Serial.print(", ");
    Serial.println(slave_state.altitude, 2);

    Serial.print("速度: ");
    Serial.print(slave_state.velocity_x, 2);
    Serial.print(", ");
    Serial.print(slave_state.velocity_y, 2);
    Serial.print(", ");
    Serial.println(slave_state.velocity_z, 2);

    Serial.print("控制指令: ");
    Serial.print(control_output.vx_cmd, 2);
    Serial.print(", ");
    Serial.print(control_output.vy_cmd, 2);
    Serial.print(", ");
    Serial.println(control_output.vz_cmd, 2);

    Serial.print("电池: ");
    Serial.print(slave_state.battery_voltage, 1);
    Serial.print("V, ");
    Serial.print(slave_state.battery_remaining);
    Serial.println("%");
}
