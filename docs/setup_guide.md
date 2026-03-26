# 安装配置指南

## 1. 硬件准备

### 1.1 所需硬件
- 2架PX4飞控无人机（如Holybro X500, DJI F450等）
- 2个ESP32开发板（推荐ESP32-WROOM-32）
- 2个WiFi天线（可选，增强信号）
- USB转TTL模块（用于ESP32调试）
- 电池和充电器
- 地面站电脑

### 1.2 接线图
```
ESP32 <-> PX4 接线：
┌─────────┐         ┌─────────┐
│  ESP32  │         │   PX4   │
│         │         │         │
│  TX (GPIO17) ────►│  RX     │
│  RX (GPIO16) ◄────│  TX     │
│  GND     │────────│  GND    │
│  3.3V    │         │         │
└─────────┘         └─────────┘

注意：PX4的UART电压为3.3V，与ESP32兼容
```

## 2. 软件环境

### 2.1 开发工具
- Arduino IDE 2.x 或 PlatformIO
- QGroundControl 4.x
- Python 3.8+（用于地面站程序）
- MAVLink库

### 2.2 Arduino IDE配置
1. 安装Arduino IDE 2.x
2. 添加ESP32开发板支持：
   - 打开 `文件` -> `首选项`
   - 在"附加开发板管理器网址"中添加：
     ```
     https://dl.espressif.com/dl/package_esp32_index.json
     ```
3. 安装ESP32开发板：
   - 打开 `工具` -> `开发板` -> `开发板管理器`
   - 搜索"esp32"并安装

### 2.3 安装所需库
在Arduino IDE中安装以下库：
- `ArduinoJson` - JSON解析
- `WiFi` - ESP32内置
- `AsyncUDP` - UDP通信
- `MAVLink` - MAVLink协议

## 3. ESP32配置

### 3.1 主机ESP32配置
编辑 `esp32/master/master.ino` 文件：

```cpp
// WiFi配置
const char* ssid = "DroneFormation";
const char* password = "12345678";

// 网络配置
const char* slave_ip = "192.168.4.2";  // 从机IP
const int udp_port = 14551;             // ESP32间通信端口
const int mavlink_port = 14550;         // MAVLink端口

// UART配置
#define RXD2 16
#define TXD2 17
#define BAUD_RATE 115200
```

### 3.2 从机ESP32配置
编辑 `esp32/slave/slave.ino` 文件：

```cpp
// WiFi配置
const char* ssid = "DroneFormation";
const char* password = "12345678";

// 网络配置
const char* master_ip = "192.168.4.1";  // 主机IP
const int udp_port = 14551;
const int mavlink_port = 14550;

// UART配置
#define RXD2 16
#define TXD2 17
#define BAUD_RATE 115200
```

### 3.3 上传代码
1. 连接ESP32到电脑
2. 选择正确的开发板和端口
3. 点击上传按钮

## 4. PX4配置

### 4.1 主机PX4配置
1. 连接PX4到QGroundControl
2. 进入 `参数` 设置
3. 配置以下参数：

```
# MAVLink配置
MAV_1_CONFIG = TELEM 2 (或对应的UART端口)
MAV_1_MODE = Normal
MAV_1_RATE = 120000 (120kbps)

# UART配置
SER_TEL2_BAUD = 115200

# 安全配置
COM_RC_LOSS_T = 5.0 (遥控器丢失超时)
COM_OBL_ACT = 2 (通信丢失时返航)
```

### 4.2 从机PX4配置
1. 连接PX4到QGroundControl
2. 进入 `参数` 设置
3. 配置以下参数：

```
# MAVLink配置
MAV_1_CONFIG = TELEM 2
MAV_1_MODE = Normal
MAV_1_RATE = 120000

# UART配置
SER_TEL2_BAUD = 115200

# OFFBOARD模式配置
COM_OF_LOSS_T = 2.0 (OFFBOARD通信丢失超时)
COM_OBL_ACT = 2 (通信丢失时返航)

# 位置控制参数
MPC_XY_P = 1.0
MPC_Z_P = 1.0
MPC_XY_VEL_P = 0.2
MPC_Z_VEL_P = 0.2

# 速度限制
MPC_XY_VEL_MAX = 10.0
MPC_Z_VEL_MAX = 3.0

# 安全配置
COM_RC_LOSS_T = 5.0
COM_OBL_ACT = 2
```

## 5. 地面站配置

### 5.1 安装Python依赖
```bash
pip install pymavlink pyserial
```

### 5.2 配置地面站程序
编辑 `ground_station/formation_control.py`：

```python
# 网络配置
MASTER_UDP_PORT = 14550
SLAVE_UDP_PORT = 14551

# 编队配置
FORMATION_OFFSET = {
    'x': -5.0,  # 前后偏移（米）
    'y': 5.0,   # 左右偏移（米）
    'z': 0.0    # 上下偏移（米）
}
```

## 6. 系统测试

### 6.1 通信测试
1. 给两个ESP32上电
2. 检查WiFi连接状态
3. 运行测试脚本：
   ```bash
   python tests/test_communication.py
   ```

### 6.2 PX4连接测试
1. 连接主机PX4到地面站
2. 检查MAVLink连接
3. 验证数据接收

### 6.3 编队测试
1. 在室外开阔场地进行测试
2. 先进行地面测试，验证通信
3. 进行低空悬停测试
4. 逐步增加编队飞行测试

## 7. 安全注意事项

### 7.1 测试环境
- 选择开阔的室外场地
- 远离人群和建筑物
- 确保GPS信号良好
- 准备紧急接管设备

### 7.2 飞行前检查
- [ ] 电池电量充足（> 80%）
- [ ] GPS信号良好（HDOP < 1.5）
- [ ] 通信连接正常
- [ ] 安全保护功能正常
- [ ] 地理围栏设置正确
- [ ] 紧急返航功能正常

### 7.3 紧急情况处理
1. **通信丢失**: 从机自动悬停或返航
2. **低电量**: 自动返航
3. **失控**: 切换到手动模式
4. **碰撞风险**: 紧急降落

## 8. 故障排除

### 8.1 ESP32无法连接WiFi
- 检查SSID和密码是否正确
- 检查WiFi信号强度
- 尝试重启ESP32

### 8.2 PX4无法连接MAVLink
- 检查UART接线
- 检查波特率设置
- 检查MAVLink参数配置

### 8.3 编队控制不准确
- 检查GPS信号质量
- 调整PID控制参数
- 检查通信延迟

### 8.4 从机不响应
- 检查通信连接
- 检查OFFBOARD模式是否激活
- 检查安全保护是否触发

## 9. 性能优化

### 9.1 通信优化
- 使用5GHz WiFi频段（减少干扰）
- 优化数据包大小
- 调整发送频率

### 9.2 控制优化
- 调整PID参数
- 优化控制频率
- 使用前馈控制

### 9.3 安全优化
- 增加冗余通信链路
- 实现多传感器融合
- 优化故障检测算法
