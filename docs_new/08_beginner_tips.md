# 8. 新手调试技巧和常见问题解答

## 8.1 前言

本文档专门针对新手，提供详细的调试技巧和常见问题解答，帮助你快速上手本项目。

## 8.2 环境搭建常见问题

### 8.2.1 Arduino IDE配置问题

#### 问题1：无法找到ESP32开发板
**症状**：在开发板列表中找不到ESP32

**解决方案**：
1. 打开Arduino IDE
2. 点击 `文件` -> `首选项`
3. 在"附加开发板管理器网址"中添加：
   ```
   https://dl.espressif.com/dl/package_esp32_index.json
   ```
4. 点击 `工具` -> `开发板` -> `开发板管理器`
5. 搜索"esp32"并安装
6. 重启Arduino IDE

#### 问题2：上传代码失败
**症状**：点击上传后出现错误

**解决方案**：
1. 检查USB线是否支持数据传输（有些线只能充电）
2. 检查端口是否正确选择
3. 尝试按住ESP32的BOOT按钮，然后点击上传
4. 检查驱动是否安装正确

#### 问题3：串口监视器无输出
**症状**：打开串口监视器后看不到任何输出

**解决方案**：
1. 检查波特率是否设置为115200
2. 检查ESP32是否正确上电
3. 检查代码中是否有Serial.begin(115200)
4. 尝试重启ESP32

### 8.2.2 Python环境配置问题

#### 问题1：pip命令找不到
**症状**：输入pip后提示命令不存在

**解决方案**：
1. 检查Python是否正确安装
2. 检查是否勾选了"Add Python to PATH"
3. 尝试使用pip3命令
4. 重新安装Python

#### 问题2：pymavlink安装失败
**症状**：pip install pymavlink失败

**解决方案**：
1. 升级pip：`python -m pip install --upgrade pip`
2. 使用国内镜像源：`pip install pymavlink -i https://pypi.tuna.tsinghua.edu.cn/simple`
3. 检查网络连接

### 8.2.3 QGroundControl配置问题

#### 问题1：无法连接PX4
**症状**：QGroundControl显示"未连接"

**解决方案**：
1. 检查USB线是否正确连接
2. 检查PX4是否正确上电
3. 检查驱动是否安装正确
4. 尝试重启QGroundControl

#### 问题2：参数加载失败
**症状**：加载参数文件时出现错误

**解决方案**：
1. 检查参数文件格式是否正确
2. 检查PX4固件版本是否兼容
3. 尝试手动设置参数

## 8.3 硬件连接常见问题

### 8.3.1 ESP32与PX4连接问题

#### 问题1：通信不稳定
**症状**：数据传输时断时续

**解决方案**：
1. 检查接线是否牢固
2. 检查TX/RX是否接反
3. 检查GND是否共地
4. 使用屏蔽线减少干扰

#### 问题2：数据传输错误
**症状**：接收到的数据乱码

**解决方案**：
1. 检查波特率是否一致（115200）
2. 检查数据位、停止位、校验位设置
3. 检查电源是否稳定
4. 尝试降低波特率

### 8.3.2 WiFi连接问题

#### 问题1：ESP32无法连接WiFi
**症状**：串口显示"WiFi连接失败"

**解决方案**：
1. 检查SSID和密码是否正确
2. 检查WiFi是否为2.4GHz（ESP32不支持5GHz）
3. 检查WiFi信号强度
4. 尝试重启ESP32
5. 检查WiFi是否需要认证

#### 问题2：WiFi连接后断开
**症状**：连接成功后很快断开

**解决方案**：
1. 检查WiFi信号稳定性
2. 检查是否有IP地址冲突
3. 增加重连机制
4. 检查电源是否稳定

## 8.4 软件调试技巧

### 8.4.1 ESP32调试技巧

#### 技巧1：使用串口监视器调试
```cpp
// 在代码中添加调试输出
void setup() {
  Serial.begin(115200);
  Serial.println("系统启动");
}

void loop() {
  // 打印关键变量
  Serial.print("位置: ");
  Serial.print(latitude, 6);
  Serial.print(", ");
  Serial.println(longitude, 6);
  
  // 打印状态
  Serial.print("WiFi状态: ");
  Serial.println(WiFi.status());
  
  delay(1000);
}
```

#### 技巧2：使用LED指示状态
```cpp
#define LED_PIN 2

void setup() {
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  // WiFi连接成功，LED常亮
  if (WiFi.status() == WL_CONNECTED) {
    digitalWrite(LED_PIN, HIGH);
  } else {
    // WiFi未连接，LED闪烁
    digitalWrite(LED_PIN, !digitalRead(LED_PIN));
    delay(500);
  }
}
```

#### 技巧3：使用看门狗防止死机
```cpp
#include <esp_task_wdt.h>

void setup() {
  // 设置看门狗超时时间（秒）
  esp_task_wdt_init(10, true);
  esp_task_wdt_add(NULL);
}

void loop() {
  // 喂狗
  esp_task_wdt_reset();
  
  // 你的代码
  delay(100);
}
```

### 8.4.2 Python调试技巧

#### 技巧1：使用print调试
```python
def process_data(data):
    print(f"接收到数据: {data}")
    
    # 处理数据
    result = data * 2
    
    print(f"处理结果: {result}")
    return result
```

#### 技巧2：使用logging模块
```python
import logging

# 配置日志
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def main():
    logging.debug("调试信息")
    logging.info("普通信息")
    logging.warning("警告信息")
    logging.error("错误信息")
```

#### 技巧3：使用try-except捕获异常
```python
try:
    # 可能出错的代码
    result = 10 / 0
except Exception as e:
    print(f"发生错误: {e}")
    # 记录错误日志
    logging.error(f"错误详情: {e}")
```

### 8.4.3 PX4调试技巧

#### 技巧1：使用QGroundControl查看日志
1. 打开QGroundControl
2. 点击"日志"选项卡
3. 查看飞行日志
4. 分析错误信息

#### 技巧2：使用MAVLink Inspector
1. 打开QGroundControl
2. 点击"分析"选项卡
3. 选择"MAVLink Inspector"
4. 查看MAVLink消息

#### 技巧3：使用NSH Shell
```bash
# 连接到PX4
mavproxy.py --master=/dev/ttyACM0

# 在MAVProxy中
nsh

# 在NSH中
commander status
sensors status
```

## 8.5 编队控制调试

### 8.5.1 位置控制调试

#### 问题1：从机不跟随主机
**症状**：从机悬停不动，不跟随主机

**调试步骤**：
1. 检查通信是否正常
   ```bash
   python tests/test_communication.py
   ```
2. 检查主机位置数据是否正确
   ```python
   # 在地面站中查看
   status
   ```
3. 检查从机是否切换到OFFBOARD模式
4. 检查PID参数是否正确

#### 问题2：从机跟随不准确
**症状**：从机跟随主机，但位置偏差较大

**调试步骤**：
1. 检查GPS信号质量
   ```bash
   # 在QGroundControl中查看
   GPS HDOP < 1.5
   ```
2. 调整PID参数
   ```python
   # 增加比例增益
   kp_xy = 1.5
   ```
3. 检查通信延迟
   ```bash
   rostopic delay /uav1/mavros/local_position/pose
   ```

#### 问题3：从机振荡
**症状**：从机来回振荡，无法稳定

**调试步骤**：
1. 减小比例增益
   ```python
   kp_xy = 0.5
   ```
2. 增加微分增益
   ```python
   kd_xy = 1.0
   ```
3. 检查是否有外部干扰

### 8.5.2 通信调试

#### 问题1：通信延迟过高
**症状**：控制响应慢，延迟超过100ms

**调试步骤**：
1. 检查WiFi信号强度
2. 减少数据包大小
3. 降低发送频率
4. 使用5GHz WiFi频段

#### 问题2：丢包率过高
**症状**：数据传输不稳定，丢包率超过1%

**调试步骤**：
1. 检查WiFi信号质量
2. 减少干扰源
3. 增加重传机制
4. 使用更可靠的通信方式

## 8.6 性能优化技巧

### 8.6.1 通信优化

#### 优化1：减少数据包大小
```python
# 只发送必要的数据
data = {
    'lat': latitude,
    'lon': longitude,
    'alt': altitude,
    'vx': velocity_x,
    'vy': velocity_y,
    'vz': velocity_z
}
```

#### 优化2：降低发送频率
```python
# 从50Hz降到20Hz
SEND_RATE = 20  # Hz
SEND_INTERVAL = 1.0 / SEND_RATE  # 秒
```

#### 优化3：使用数据压缩
```python
import zlib

# 压缩数据
compressed = zlib.compress(data.encode())

# 解压数据
decompressed = zlib.decompress(compressed)
```

### 8.6.2 控制优化

#### 优化1：使用前馈控制
```python
def feedforward_control(self, master_velocity, master_acceleration):
    """前馈控制"""
    # 预测目标位置
    predicted_x = self.current_x + master_velocity[0] * self.dt
    predicted_y = self.current_y + master_velocity[1] * self.dt
    predicted_z = self.current_z + master_velocity[2] * self.dt
    
    return (predicted_x, predicted_y, predicted_z)
```

#### 优化2：使用自适应PID
```python
class AdaptivePID:
    """自适应PID控制器"""
    
    def __init__(self, kp, ki, kd):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.integral = 0
        self.last_error = 0
    
    def compute(self, error, dt):
        """计算控制输出"""
        # 自适应调整增益
        if abs(error) > 1.0:
            # 大误差时增加比例增益
            self.kp = 1.5
        else:
            # 小误差时减少比例增益
            self.kp = 1.0
        
        # PID计算
        self.integral += error * dt
        derivative = (error - self.last_error) / dt if dt > 0 else 0
        
        output = self.kp * error + self.ki * self.integral + self.kd * derivative
        
        self.last_error = error
        return output
```

## 8.7 安全调试技巧

### 8.7.1 地理围栏调试

#### 调试1：设置合理的地理围栏
```python
# 设置地理围栏
GEOFENCE_RADIUS = 100.0  # 米
MAX_ALTITUDE = 50.0  # 米

def check_geofence(self, position):
    """检查地理围栏"""
    distance = math.sqrt(position[0]**2 + position[1]**2)
    
    if distance > GEOFENCE_RADIUS:
        print("警告：超出地理围栏")
        return False
    
    if position[2] > MAX_ALTITUDE:
        print("警告：超出最大高度")
        return False
    
    return True
```

#### 调试2：测试地理围栏功能
```bash
# 在仿真中测试
roslaunch dual_uav_formation dual_uav_simulation.launch

# 发送超出地理围栏的位置指令
rostopic pub /uav2/mavros/setpoint_position/local geometry_msgs/PoseStamped "
header:
  stamp: now
  frame_id: 'map'
pose:
  position:
    x: 200.0
    y: 0.0
    z: 5.0
  orientation:
    x: 0.0
    y: 0.0
    z: 0.0
    w: 1.0"
```

### 8.7.2 通信丢失调试

#### 调试1：模拟通信丢失
```python
def simulate_communication_loss(self):
    """模拟通信丢失"""
    # 停止发送数据
    self.send_enabled = False
    
    # 等待超时
    time.sleep(3.0)
    
    # 检查是否触发保护
    if self.check_communication_timeout():
        print("通信丢失保护已触发")
        self.execute_emergency_procedure()
```

#### 调试2：测试通信丢失保护
```bash
# 在仿真中测试
roslaunch dual_uav_formation dual_uav_simulation.launch

# 停止编队控制节点
rosnode kill /formation_controller

# 观察从机是否执行悬停或返航
rostopic echo /uav2/mavros/state
```

## 8.8 日志分析技巧

### 8.8.1 ESP32日志分析

#### 日志格式
```
[时间戳] [级别] [模块] 消息内容
[1234567890.123] [INFO] [WiFi] WiFi连接成功
[1234567890.456] [ERROR] [通信] 数据发送失败
```

#### 分析技巧
1. 查看错误日志
   ```bash
   grep "ERROR" log.txt
   ```
2. 统计错误次数
   ```bash
   grep -c "ERROR" log.txt
   ```
3. 查看特定模块日志
   ```bash
   grep "\[WiFi\]" log.txt
   ```

### 8.8.2 PX4日志分析

#### 日志格式
```
[时间戳] [级别] [模块] 消息内容
[1234567890.123] [INFO] [commander] 解锁成功
[1234567890.456] [WARN] [navigator] GPS信号弱
```

#### 分析技巧
1. 使用QGroundControl查看日志
2. 使用MAVProxy分析日志
3. 使用Flight Review分析飞行数据

## 8.9 测试技巧

### 8.9.1 单元测试

#### 测试1：测试通信模块
```python
def test_communication():
    """测试通信模块"""
    # 创建测试数据
    test_data = {
        'type': 'state',
        'position': {'lat': 31.230416, 'lon': 121.473701, 'alt': 50.0}
    }
    
    # 发送数据
    send_data(test_data)
    
    # 接收数据
    received_data = receive_data()
    
    # 验证数据
    assert received_data['type'] == 'state'
    assert received_data['position']['lat'] == 31.230416
    
    print("通信测试通过")
```

#### 测试2：测试PID控制器
```python
def test_pid_controller():
    """测试PID控制器"""
    # 创建PID控制器
    pid = PIDController(kp=1.0, ki=0.1, kd=0.5)
    
    # 测试响应
    error = 1.0
    output = pid.compute(error, dt=0.02)
    
    # 验证输出
    assert output > 0
    assert output < 2.0
    
    print("PID控制器测试通过")
```

### 8.9.2 集成测试

#### 测试1：测试完整编队流程
```python
def test_formation_control():
    """测试完整编队流程"""
    # 启动系统
    start_system()
    
    # 等待连接
    wait_for_connection()
    
    # 发送编队指令
    send_formation_command()
    
    # 验证编队效果
    verify_formation()
    
    print("编队控制测试通过")
```

## 8.10 性能监控

### 8.10.1 实时监控

#### 监控1：通信性能
```python
def monitor_communication():
    """监控通信性能"""
    while True:
        # 计算延迟
        latency = calculate_latency()
        
        # 计算丢包率
        packet_loss = calculate_packet_loss()
        
        # 打印性能指标
        print(f"延迟: {latency:.2f}ms")
        print(f"丢包率: {packet_loss:.2f}%")
        
        time.sleep(1.0)
```

#### 监控2：控制性能
```python
def monitor_control():
    """监控控制性能"""
    while True:
        # 计算位置误差
        position_error = calculate_position_error()
        
        # 计算速度误差
        velocity_error = calculate_velocity_error()
        
        # 打印性能指标
        print(f"位置误差: {position_error:.2f}m")
        print(f"速度误差: {velocity_error:.2f}m/s")
        
        time.sleep(0.1)
```

### 8.10.2 性能分析

#### 分析1：分析通信延迟
```python
def analyze_communication_latency():
    """分析通信延迟"""
    latencies = []
    
    for i in range(100):
        start_time = time.time()
        send_data(data)
        receive_data()
        end_time = time.time()
        
        latency = (end_time - start_time) * 1000  # ms
        latencies.append(latency)
    
    # 计算统计信息
    avg_latency = sum(latencies) / len(latencies)
    max_latency = max(latencies)
    min_latency = min(latencies)
    
    print(f"平均延迟: {avg_latency:.2f}ms")
    print(f"最大延迟: {max_latency:.2f}ms")
    print(f"最小延迟: {min_latency:.2f}ms")
```

## 8.11 总结

### 8.11.1 调试流程总结
1. **环境搭建**：确保所有软件正确安装
2. **硬件连接**：检查所有接线是否正确
3. **通信测试**：验证通信是否正常
4. **功能测试**：测试各个功能模块
5. **集成测试**：测试完整系统
6. **性能优化**：优化系统性能
7. **安全测试**：测试安全保护功能

### 8.11.2 常见问题总结
1. **环境问题**：软件安装、驱动问题
2. **硬件问题**：接线、电源问题
3. **通信问题**：WiFi连接、数据传输问题
4. **控制问题**：PID参数、位置控制问题
5. **安全问题**：地理围栏、通信丢失问题

### 8.11.3 调试技巧总结
1. **使用日志**：记录关键信息
2. **使用断点**：逐步调试代码
3. **使用测试**：验证功能正确性
4. **使用监控**：实时监控系统状态
5. **使用分析**：分析性能瓶颈

希望这些调试技巧和常见问题解答能帮助你快速上手本项目！
