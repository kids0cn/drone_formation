# 详细快速入门指南（新手版）

## 前言
本指南专为新手编写，包含完整的步骤说明、代码示例和调试技巧，确保你能成功复现双机编队飞行系统。

## 第一部分：环境准备（约30分钟）

### 1.1 硬件清单

**必需硬件**：
- 2架PX4飞控无人机（推荐Holybro X500或DJI F450套装）
- 2个ESP32开发板（推荐ESP32-WROOM-32，约30元/个）
- 2根USB数据线（用于连接ESP32和电脑）
- 2根杜邦线（母对母，用于连接ESP32和PX4）
- 1台电脑（Windows/Mac/Linux均可）
- 2块电池（确保电量充足）

**可选硬件**：
- WiFi天线（增强信号，推荐）
- USB转TTL模块（用于调试ESP32）
- 遥控器（用于手动控制主机）

### 1.2 软件安装

#### 步骤1：安装Arduino IDE
1. 访问 https://www.arduino.cc/en/software
2. 下载Arduino IDE 2.x
3. 安装并启动Arduino IDE

#### 步骤2：配置ESP32开发环境
1. 打开Arduino IDE
2. 点击 `文件` -> `首选项`
3. 在"附加开发板管理器网址"中添加：
   ```
   https://dl.espressif.com/dl/package_esp32_index.json
   ```
4. 点击 `工具` -> `开发板` -> `开发板管理器`
5. 搜索"esp32"
6. 点击"安装"（约需5分钟）

#### 步骤3：安装所需库
1. 点击 `工具` -> `管理库`
2. 搜索并安装以下库：
   - `ArduinoJson`（JSON解析库）
   - `AsyncUDP`（UDP通信库）

#### 步骤4：安装Python
1. 访问 https://www.python.org/downloads/
2. 下载Python 3.8或更高版本
3. 安装时勾选"Add Python to PATH"

#### 步骤5：安装Python依赖
打开命令行（Windows: cmd, Mac/Linux: Terminal），输入：
```bash
pip install pymavlink pyserial
```

#### 步骤6：安装QGroundControl
1. 访问 https://qgroundcontrol.com/
2. 下载适合你操作系统的版本
3. 安装并启动QGroundControl

## 第二部分：硬件连接（约20分钟）

### 2.1 ESP32与PX4连接

**连接图**：
```
ESP32              PX4
─────              ───
GPIO17 (TX)  ────► TELEM2 RX
GPIO16 (RX)  ◄──── TELEM2 TX
GND          ───── GND
3.3V         ───── (可选，用于供电)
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

### 2.2 电源连接
- ESP32可以通过USB供电（调试时）
- 也可以通过PX4的3.3V引脚供电（飞行时）
- 确保共地连接（GND连接在一起）

## 第三部分：软件配置（约30分钟）

### 3.1 上传ESP32代码

#### 主机ESP32配置
1. 打开Arduino IDE
2. 点击 `文件` -> `打开`
3. 选择 `esp32/master/master.ino`
4. 修改WiFi配置（如果需要）：
   ```cpp
   const char* ssid = "DroneFormation";  // WiFi名称
   const char* password = "12345678";    // WiFi密码
   ```
5. 选择开发板：
   - 点击 `工具` -> `开发板` -> `ESP32 Dev Module`
6. 选择端口：
   - 点击 `工具` -> `端口` -> 选择ESP32对应的端口（如COM3或/dev/ttyUSB0）
7. 点击上传按钮（→图标）
8. 等待上传完成（约1分钟）

**常见问题**：
- 如果上传失败，按住ESP32的BOOT按钮，然后点击上传
- 如果找不到端口，检查USB线是否支持数据传输（有些线只能充电）

#### 从机ESP32配置
1. 打开 `esp32/slave/slave.ino`
2. 修改WiFi配置（与主机相同）
3. 选择开发板和端口
4. 点击上传

### 3.2 配置PX4参数

#### 主机PX4配置
1. 连接PX4到电脑（通过USB）
2. 启动QGroundControl
3. 等待连接成功（右上角显示绿色连接图标）
4. 点击顶部菜单的齿轮图标（设置）
5. 点击"参数"
6. 点击右上角的"工具"图标
7. 选择"加载参数文件"
8. 选择 `px4/master_config/params.txt`
9. 点击"是"确认加载
10. 重启PX4（断开USB，等待5秒，重新连接）

#### 从机PX4配置
1. 连接从机PX4到电脑
2. 重复上述步骤，加载 `px4/slave_config/params.txt`
3. 重启PX4

**重要参数说明**：
- `MAV_1_CONFIG = 102`：配置TELEM2端口
- `SER_TEL2_BAUD = 115200`：设置波特率
- `MAV_SYS_ID = 1`：系统ID（主机为1，从机为2）

### 3.3 配置地面站

1. 打开 `ground_station/formation_control.py`
2. 修改IP地址（如果需要）：
   ```python
   MASTER_UDP_IP = "192.168.4.1"  # 主机ESP32 IP
   SLAVE_UDP_IP = "192.168.4.2"   # 从机ESP32 IP
   ```
3. 保存文件

## 第四部分：系统测试（约20分钟）

### 4.1 通信测试

#### 步骤1：启动ESP32
1. 给两个ESP32上电（通过USB或电池）
2. 打开串口监视器（Arduino IDE中点击右上角放大镜图标）
3. 设置波特率为115200
4. 观察输出，应该看到：
   ```
   === PX4编队飞行系统 - 主机ESP32 ===
   WiFi连接成功
   IP地址: 192.168.4.1
   系统初始化完成
   ```

#### 步骤2：运行通信测试
1. 打开命令行
2. 进入项目目录：
   ```bash
   cd path/to/drone_formation
   ```
3. 运行测试脚本：
   ```bash
   python tests/test_communication.py
   ```
4. 输入测试命令：
   - `basic` - 测试基本连接
   - `throughput` - 测试吞吐量
   - `latency` - 测试延迟

**预期结果**：
- 基本连接测试：显示"连接成功"
- 吞吐量测试：显示发送/接收包数
- 延迟测试：显示平均延迟（应<50ms）

### 4.2 地面站测试

#### 步骤1：启动地面站
```bash
python ground_station/formation_control.py
```

#### 步骤2：测试命令
- 输入 `status`：显示系统状态
- 输入 `config`：发送配置
- 输入 `offset -5 5 0`：设置编队偏移

**预期结果**：
- 显示主机和从机的连接状态
- 显示位置、速度、电池等信息

### 4.3 PX4连接测试

#### 步骤1：检查MAVLink连接
1. 连接主机PX4到QGroundControl
2. 观察是否能接收到位置、姿态数据
3. 连接从机PX4，重复检查

#### 步骤2：检查ESP32通信
1. 在串口监视器中观察数据传输
2. 应该能看到JSON格式的数据包

## 第五部分：飞行测试（约30分钟）

### 5.1 地面测试（推荐先做）

**目的**：验证通信和控制逻辑，不起飞

**步骤**：
1. 将两架无人机放在地面上（相距2-3米）
2. 启动地面站程序
3. 检查编队配置：
   - 输入 `status` 查看状态
   - 输入 `config` 发送配置
4. 观察数据传输是否正常

**检查清单**：
- [ ] 主机ESP32显示"WiFi连接成功"
- [ ] 从机ESP32显示"WiFi连接成功"
- [ ] 地面站显示"主机已连接"
- [ ] 地面站显示"从机已连接"
- [ ] 位置数据正常显示

### 5.2 低空悬停测试

**目的**：验证从机是否能跟随主机

**步骤**：
1. 在室外开阔场地进行测试
2. 确保GPS信号良好（HDOP < 1.5）
3. 先解锁主机：
   - 使用遥控器或QGroundControl
   - 切换到"Position"模式
   - 解锁并起飞到2-3米高度
4. 解锁从机：
   - 切换到"OFFBOARD"模式
   - 解锁
5. 观察从机是否跟随主机

**预期结果**：
- 从机自动起飞
- 从机保持在主机右后方5米处
- 从机高度与主机相同

**注意事项**：
- 保持遥控器在手，随时准备接管
- 观察从机是否稳定
- 如果从机不跟随，检查通信连接

### 5.3 编队飞行测试

**目的**：验证完整编队功能

**步骤**：
1. 手动控制主机飞行
2. 观察从机是否保持相对位置
3. 测试不同飞行方向：
   - 向前飞行
   - 向左/右转弯
   - 上升/下降
4. 验证安全保护功能

**检查清单**：
- [ ] 从机跟随主机移动
- [ ] 保持设定的相对位置
- [ ] 响应主机的方向变化
- [ ] 电池电量正常

## 第六部分：调试技巧

### 6.1 常见问题及解决方案

#### 问题1：ESP32无法连接WiFi
**症状**：串口显示"WiFi连接失败"

**解决方案**：
1. 检查SSID和密码是否正确
2. 检查WiFi是否为2.4GHz（ESP32不支持5GHz）
3. 尝试重启ESP32
4. 检查WiFi信号强度

#### 问题2：PX4无法连接MAVLink
**症状**：QGroundControl显示"未连接"

**解决方案**：
1. 检查UART接线是否正确
2. 检查波特率设置（应为115200）
3. 检查MAVLink参数配置
4. 尝试重启PX4

#### 问题3：编队控制不准确
**症状**：从机无法准确跟随主机

**解决方案**：
1. 检查GPS信号质量（HDOP应<1.5）
2. 调整PID控制参数：
   ```cpp
   #define KP_XY 1.5  // 增加比例增益
   #define KI_XY 0.2  // 增加积分增益
   #define KD_XY 0.8  // 增加微分增益
   ```
3. 检查通信延迟（应<50ms）
4. 检查编队偏移配置

#### 问题4：从机不响应
**症状**：从机不起飞或不跟随

**解决方案**：
1. 检查通信连接
2. 检查OFFBOARD模式是否激活
3. 检查安全保护是否触发
4. 检查PX4参数配置
5. 查看串口输出，检查错误信息

### 6.2 调试工具

#### 串口监视器
- 用于查看ESP32输出
- 设置波特率115200
- 观察错误信息和状态

#### QGroundControl
- 用于查看PX4状态
- 检查参数配置
- 查看飞行日志

#### Python测试脚本
- 用于测试通信
- 查看数据包内容
- 测量延迟和丢包率

### 6.3 日志分析

#### ESP32日志
在串口监视器中查看：
- WiFi连接状态
- 数据发送/接收状态
- 错误信息

#### PX4日志
在QGroundControl中查看：
- 飞行日志
- 参数配置
- 错误代码

## 第七部分：安全注意事项

### 7.1 测试环境要求
- 选择开阔的室外场地
- 远离人群和建筑物
- 确保GPS信号良好
- 准备紧急接管设备

### 7.2 飞行前检查清单
- [ ] 电池电量充足（> 80%）
- [ ] GPS信号良好（HDOP < 1.5）
- [ ] 通信连接正常
- [ ] 安全保护功能正常
- [ ] 地理围栏设置正确
- [ ] 紧急返航功能正常
- [ ] 遥控器电池充足
- [ ] 螺旋桨安装牢固

### 7.3 紧急情况处理
1. **通信丢失**：从机自动悬停或返航
2. **低电量**：自动返航
3. **失控**：切换到手动模式
4. **碰撞风险**：紧急降落

### 7.4 安全建议
- 首次测试建议在室内进行（不起飞）
- 保持遥控器在手，随时准备接管
- 不要在人群上方测试
- 不要在恶劣天气测试
- 保持安全距离（至少5米）

## 第八部分：性能优化

### 8.1 通信优化
- 使用5GHz WiFi频段（减少干扰）
- 优化数据包大小
- 调整发送频率

### 8.2 控制优化
- 调整PID参数
- 优化控制频率
- 使用前馈控制

### 8.3 安全优化
- 增加冗余通信链路
- 实现多传感器融合
- 优化故障检测算法

## 附录

### A. 完整代码示例

#### ESP32主机代码（简化版）
```cpp
#include <WiFi.h>
#include <AsyncUDP.h>
#include <ArduinoJson.h>

const char* ssid = "DroneFormation";
const char* password = "12345678";

void setup() {
  Serial.begin(115200);
  WiFi.begin(ssid, password);
  
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  
  Serial.println("WiFi连接成功");
  Serial.print("IP地址: ");
  Serial.println(WiFi.localIP());
}

void loop() {
  // 发送心跳包
  sendHeartbeat();
  delay(1000);
}
```

#### Python地面站代码（简化版）
```python
import socket
import json

# 配置
MASTER_IP = "192.168.4.1"
PORT = 14551

# 创建UDP socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# 发送数据
def send_command(command):
    data = json.dumps(command).encode('utf-8')
    sock.sendto(data, (MASTER_IP, PORT))

# 接收数据
def receive_data():
    data, addr = sock.recvfrom(4096)
    return json.loads(data.decode('utf-8'))

# 主循环
while True:
    # 发送心跳
    send_command({"type": "heartbeat"})
    
    # 接收响应
    response = receive_data()
    print(f"收到: {response}")
```

### B. 参数配置表

| 参数 | 默认值 | 说明 |
|------|--------|------|
| KP_XY | 1.0 | XY轴比例增益 |
| KI_XY | 0.1 | XY轴积分增益 |
| KD_XY | 0.5 | XY轴微分增益 |
| KP_Z | 1.0 | Z轴比例增益 |
| KI_Z | 0.1 | Z轴积分增益 |
| KD_Z | 0.5 | Z轴微分增益 |
| MAX_SPEED | 10.0 | 最大速度(m/s) |
| MAX_ALTITUDE | 100.0 | 最大高度(m) |

### C. 故障代码表

| 错误代码 | 说明 | 解决方案 |
|----------|------|----------|
| E001 | WiFi连接失败 | 检查SSID和密码 |
| E002 | MAVLink连接失败 | 检查UART接线 |
| E003 | GPS信号弱 | 等待GPS锁定 |
| E004 | 电池电量低 | 更换电池 |
| E005 | 通信丢失 | 检查WiFi连接 |

### D. 参考资源
- PX4官方文档：https://docs.px4.io/
- ESP32官方文档：https://docs.espressif.com/
- MAVLink协议：https://mavlink.io/
- Arduino IDE：https://www.arduino.cc/

## 总结
本指南提供了完整的步骤说明，从环境准备到飞行测试，每个步骤都有详细的说明和注意事项。按照本指南操作，你应该能够成功复现双机编队飞行系统。

如果在操作过程中遇到问题，请参考故障排除部分，或者查看项目文档获取更多帮助。
