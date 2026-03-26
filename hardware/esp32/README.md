# ESP32通信模块 (硬件)

## 目标
使用ESP32实现无人机间的无线通信，实现从机对主机的状态接收和跟随控制。

## 目录结构
```
esp32/
├── docs/
│   ├── hardware_connection.md  # 硬件连接说明
│   ├── wifi_setup.md          # WiFi配置指南
│   └── troubleshooting.md     # 故障排查
├── master/
│   ├── master.ino             # 主机ESP32代码
│   └── config.h               # 主机配置
├── slave/
│   ├── slave.ino              # 从机ESP32代码
│   └── config.h               # 从机配置
├── common/
│   ├── mavlink.h              # MAVLink封装
│   ├── communication.cpp      # 通信实现
│   └── communication.h        # 通信头文件
├── test/
│   └── test_esp32_comm.py     # 通信测试脚本
└── hardware/
    ├── pinout.md              # 引脚定义
    └── schematic.md           # 原理图说明
```

## 硬件连接

### ESP32 ↔ PX4连接
```
ESP32              PX4
──────              ───
GPIO17 (TX)  ────► TELEM2 RX
GPIO16 (RX)  ◄──── TELEM2 TX
GND          ───── GND
3.3V         ───── (可选供电)
```

| ESP32引脚 | PX4 TELEM2 | 说明 |
|-----------|------------|------|
| GPIO17    | RX         | ESP32发送→PX4接收 |
| GPIO16    | TX         | ESP32接收←PX4发送 |
| GND       | GND        | 共地 |

### ESP32模块
- 推荐: ESP32-WROOM-32
- 供电: 3.3V (来自PX4或独立供电)
- 通信: UART 115200波特率

## WiFi配置

### AP模式（主机创建热点）
```cpp
const char* ssid = "DroneFormation";
const char* password = "12345678";
WiFi.mode(WIFI_AP);
WiFi.softAP(ssid, password);
```

### STA模式（连接到路由器）
```cpp
const char* ssid = "YourWiFi";
const char* password = "YourPassword";
WiFi.mode(WIFI_STA);
WiFi.begin(ssid, password);
```

## UDP通信端口

| 端口 | 用途 |
|------|------|
| 14551 | ESP32间通信 |
| 14550 | MAVLink地面站 |

## 数据协议

### 主机发送的状态数据包
```json
{
  "type": "state",
  "timestamp": 1234567890.123,
  "seq": 1,
  "position": {
    "lat": 31.230416,
    "lon": 121.473701,
    "alt": 50.5
  },
  "velocity": {
    "vx": 2.5,
    "vy": 1.2,
    "vz": -0.3
  },
  "attitude": {
    "roll": 0.1,
    "pitch": 0.05,
    "yaw": 1.57
  },
  "heading": 90.0,
  "battery": {
    "voltage": 22.2,
    "remaining": 85
  }
}
```

## 烧录步骤

### 1. 安装开发环境
```bash
# Arduino IDE
# 添加开发板: https://dl.espressif.com/dl/package_esp32_index.json

# 安装库
Arduino Library Manager: ArduinoJson, AsyncUDP
```

### 2. 烧录主机代码
```bash
# 选择开发板: ESP32 Dev Module
# 选择端口: /dev/ttyUSB0
# 烧录 esp32/master/master.ino
```

### 3. 烧录从机代码
```bash
# 烧录 esp32/slave/slave.ino
```

## 测试

### 通信测试
```bash
python3 test/test_communication.py
```

### 查看串口输出
```bash
# 波特率115200
screen /dev/ttyUSB0 115200
```

## 学习内容
1. ESP32编程基础
2. UDP Socket通信
3. MAVLink协议解析
4. UART与飞控通信

## 下一步
完成通信测试后，回到 [ROS仿真模拟](../../simulation/2_uav_formation/) 进行联合调试。