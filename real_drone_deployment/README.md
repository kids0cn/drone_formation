# 真机部署 - PX4 + ESP32 + 地面站

## 项目简介

本项目实现双机编队飞行系统的真机部署，包括：
- ESP32通信模块（主机和从机）
- PX4飞控配置
- 地面站控制程序
- 安全保护机制

通过本项目，你将掌握：
- ESP32与PX4的硬件连接
- ESP32代码烧录和配置
- PX4参数配置
- 地面站程序使用
- 真机飞行测试流程

## 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                      地面站电脑                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  遥控器     │  │  QGround    │  │  编队控制   │         │
│  │  接口       │  │  Control    │  │  程序       │         │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘         │
│         │                │                │                 │
│         └────────────────┼────────────────┘                 │
│                          │                                  │
│                    ┌─────▼─────┐                           │
│                    │  WiFi     │                           │
│                    │  网络     │                           │
│                    └─────┬─────┘                           │
└──────────────────────────┼──────────────────────────────────┘
                           │
         ┌─────────────────┴─────────────────┐
         │                                   │
    ┌────▼────┐                         ┌────▼────┐
    │  主机   │                         │  从机   │
    │  ESP32  │                         │  ESP32  │
    └────┬────┘                         └────┬────┘
         │                                   │
    ┌────▼────┐                         ┌────▼────┐
    │  主机   │                         │  从机   │
    │  PX4    │                         │  PX4    │
    └─────────┘                         └─────────┘
```

## 系统要求

### 硬件要求

**必需硬件**：
- 2架PX4飞控无人机（推荐Holybro X500或DJI F450套装）
- 2个ESP32开发板（推荐ESP32-WROOM-32）
- 2个USB数据线（用于连接ESP32和电脑）
- 2根杜邦线（母对母，用于连接ESP32和PX4）
- 1台电脑（Windows/Mac/Linux均可）
- 2块电池（确保电量充足）

**可选硬件**：
- WiFi天线（增强信号，推荐）
- USB转TTL模块（用于调试ESP32）
- 遥控器（用于手动控制主机）

### 软件要求

**必需软件**：
- Arduino IDE 2.x（用于上传ESP32代码）
- QGroundControl 4.x（用于配置PX4）
- Python 3.8+（用于运行地面站程序）
- pymavlink库（用于MAVLink通信）

## 环境准备

### 1. 安装Arduino IDE

1. 访问 https://www.arduino.cc/en/software
2. 下载Arduino IDE 2.x
3. 安装并启动Arduino IDE

### 2. 配置ESP32开发环境

1. 打开Arduino IDE
2. 点击 `文件` -> `首选项`
3. 在"附加开发板管理器网址"中添加：
   ```
   https://dl.espressif.com/dl/package_esp32_index.json
   ```
4. 点击 `工具` -> `开发板` -> `开发板管理器`
5. 搜索"esp32"
6. 点击"安装"（约需5分钟）

### 3. 安装所需库

1. 点击 `工具` -> `管理库`
2. 搜索并安装以下库：
   - `ArduinoJson`（JSON解析库）
   - `AsyncUDP`（UDP通信库）

### 4. 安装Python

1. 访问 https://www.python.org/downloads/
2. 下载Python 3.8或更高版本
3. 安装时勾选"Add Python to PATH"

### 5. 安装Python依赖

打开命令行，输入：
```bash
pip install pymavlink pyserial
```

### 6. 安装QGroundControl

1. 访问 https://qgroundcontrol.com/
2. 下载适合你操作系统的版本
3. 安装并启动QGroundControl

## 目录结构

```
real_drone_deployment/
├── README.md                     # 本文档
├── hardware/
│   ├── esp32/
│   │   ├── master/
│   │   │   └── master.ino        # 主机ESP32代码
│   │   └── slave/
│   │       └── slave.ino         # 从机ESP32代码
│   └── wiring/
│       └── wiring_guide.md       # 接线指南
├── px4_config/
│   ├── master_params.txt         # 主机PX4参数
│   └── slave_params.txt          # 从机PX4参数
├── ground_station/
│   └── formation_control.py      # 地面站程序
├── scripts/
│   ├── test_communication.py     # 通信测试脚本
│   └── pre_flight_check.py       # 飞行前检查脚本
└── docs/
    ├── safety_checklist.md       # 安全检查清单
    └── flight_test_guide.md      # 飞行测试指南
```

## 硬件连接

### ESP32与PX4接线

```
ESP32              PX4
─────              ───
GPIO17 (TX)  ────► TELEM2 RX
GPIO16 (RX)  ◄──── TELEM2 TX
GND          ───── GND
```

**详细步骤**：
1. 找到PX4的TELEM2接口（通常在飞控侧面）
2. 找到ESP32的GPIO16和GPIO17引脚
3. 使用杜邦线连接：
   - ESP32 GPIO17 → PX4 TELEM2 RX
   - ESP32 GPIO16 → PX4 TELEM2 TX
   - ESP32 GND → PX4 GND

**注意事项**：
- 确保连接牢固，避免松动
- 不要接错TX/RX（TX接RX，RX接TX）
- 如果PX4的TELEM2接口是6针插头，需要使用转接线

## 软件配置

### 1. 上传ESP32代码

**主机ESP32：**
1. 打开Arduino IDE
2. 打开 `hardware/esp32/master/master.ino`
3. 修改WiFi配置（如果需要）：
   ```cpp
   const char* ssid = "DroneFormation";  // WiFi名称
   const char* password = "12345678";    // WiFi密码
   ```
4. 选择开发板：`工具` -> `开发板` -> `ESP32 Dev Module`
5. 选择端口：`工具` -> `端口` -> 选择ESP32对应的端口
6. 点击上传按钮
7. 等待上传完成

**从机ESP32：**
1. 打开 `hardware/esp32/slave/slave.ino`
2. 修改WiFi配置（与主机相同）
3. 选择开发板和端口
4. 点击上传

### 2. 配置PX4参数

**主机PX4：**
1. 连接PX4到电脑（通过USB）
2. 启动QGroundControl
3. 等待连接成功
4. 点击顶部菜单的齿轮图标（设置）
5. 点击"参数"
6. 加载 `px4_config/master_params.txt`
7. 重启PX4

**从机PX4：**
1. 连接从机PX4到电脑
2. 重复上述步骤，加载 `px4_config/slave_params.txt`
3. 重启PX4

### 3. 配置地面站

1. 打开 `ground_station/formation_control.py`
2. 修改IP地址（如果需要）：
   ```python
   MASTER_UDP_IP = "192.168.4.1"  # 主机ESP32 IP
   SLAVE_UDP_IP = "192.168.4.2"   # 从机ESP32 IP
   ```
3. 保存文件

## 系统测试

### 1. 通信测试

1. 给两个ESP32上电
2. 打开串口监视器（Arduino IDE中）
3. 设置波特率为115200
4. 观察输出，应该看到：
   ```
   === PX4编队飞行系统 - 主机ESP32 ===
   WiFi连接成功
   IP地址: 192.168.4.1
   系统初始化完成
   ```

5. 运行通信测试脚本：
   ```bash
   python scripts/test_communication.py
   ```

### 2. 启动地面站

```bash
python ground_station/formation_control.py
```

**地面站命令**：
- `status` - 显示系统状态
- `config` - 发送配置
- `offset x y z` - 设置编队偏移
- `speed v` - 设置最大速度
- `altitude h` - 设置最大高度

## 飞行测试

### 地面测试（推荐先做）

**目的**：验证通信和控制逻辑，不起飞

**步骤**：
1. 将两架无人机放在地面上（相距2-3米）
2. 启动地面站程序
3. 检查编队配置

**检查清单**：
- [ ] 主机ESP32显示"WiFi连接成功"
- [ ] 从机ESP32显示"WiFi连接成功"
- [ ] 地面站显示"主机已连接"
- [ ] 地面站显示"从机已连接"
- [ ] 位置数据正常显示

### 低空悬停测试

**目的**：验证从机是否能跟随主机

**步骤**：
1. 在室外开阔场地进行测试
2. 确保GPS信号良好（HDOP < 1.5）
3. 先解锁主机，起飞到2-3米高度
4. 解锁从机，切换到"OFFBOARD"模式
5. 观察从机是否跟随主机

### 编队飞行测试

**目的**：验证完整编队功能

**步骤**：
1. 手动控制主机飞行
2. 观察从机是否保持相对位置
3. 测试不同飞行方向

## 安全注意事项

### 测试环境
- 选择开阔的室外场地
- 远离人群和建筑物
- 确保GPS信号良好
- 准备紧急接管设备

### 飞行前检查
- [ ] 电池电量充足（> 80%）
- [ ] GPS信号良好（HDOP < 1.5）
- [ ] 通信连接正常
- [ ] 安全保护功能正常
- [ ] 地理围栏设置正确
- [ ] 紧急返航功能正常

### 紧急情况处理
1. **通信丢失**：从机自动悬停或返航
2. **低电量**：自动返航
3. **失控**：切换到手动模式
4. **碰撞风险**：紧急降落

## 常见问题

### ESP32无法连接WiFi

**症状**：串口显示"WiFi连接失败"

**解决方案**：
1. 检查SSID和密码是否正确
2. 检查WiFi是否为2.4GHz
3. 检查WiFi信号强度
4. 尝试重启ESP32

### PX4无法连接MAVLink

**症状**：QGroundControl显示"未连接"

**解决方案**：
1. 检查UART接线是否正确
2. 检查波特率设置（应为115200）
3. 检查MAVLink参数配置
4. 尝试重启PX4

### 编队控制不准确

**症状**：从机无法准确跟随主机

**解决方案**：
1. 检查GPS信号质量（HDOP应<1.5）
2. 调整PID控制参数
3. 检查通信延迟（应<50ms）
4. 检查编队偏移配置

## 性能指标

### 通信性能
- 数据传输频率：50Hz
- 通信延迟：< 50ms
- 丢包率：< 1%

### 控制性能
- 位置跟踪误差：< 1m（稳态）
- 响应时间：< 200ms
- 最大跟随速度：10 m/s

### 系统可靠性
- 平均无故障时间：> 10小时
- 故障检测时间：< 1秒
- 安全保护响应时间：< 500ms

## 下一步

完成真机部署后，可以：
1. 阅读项目文档了解更多细节
2. 尝试调整PID参数优化性能
3. 扩展到多机编队
4. 实现更复杂的队形变换
