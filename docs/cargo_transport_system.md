# 多无人机协同吊运系统方案

## 项目概述

本方案设计一个多无人机协同吊运系统，使用3-5台无人机通过绳索共同悬挂重物，实现负载均衡运输，具备安全冗余能力。

## 系统架构

### 1. 整体架构图

```
┌─────────────────────────────────────────────────────────────┐
│                      遥控器（控制端）                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  受力数据   │  │  飞行状态   │  │  负载均衡   │         │
│  │  显示       │  │  监控       │  │  控制       │         │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘         │
│         │                │                │                 │
│         └────────────────┼────────────────┘                 │
│                          │                                  │
│                    ┌─────▼─────┐                           │
│                    │  主网     │                           │
│                    │  控制器   │                           │
│                    └─────┬─────┘                           │
└──────────────────────────┼──────────────────────────────────┘
                           │
         ┌─────────────────┼─────────────────┐
         │                 │                 │
    ┌────▼────┐       ┌────▼────┐       ┌────▼────┐
    │ 无人机1 │       │ 无人机2 │       │ 无人机3 │
    │  ┌───┐  │       │  ┌───┐  │       │  ┌───┐  │
    │  │PX4│  │       │  │PX4│  │       │  │PX4│  │
    │  └───┘  │       │  └───┘  │       │  └───┘  │
    │  ┌───┐  │       │  ┌───┐  │       │  ┌───┐  │
    │  │ESP│  │       │  │ESP│  │       │  │ESP│  │
    │  └───┘  │       │  └───┘  │       │  └───┘  │
    └────┬────┘       └────┬────┘       └────┬────┘
         │                 │                 │
         │                 │                 │
    ┌────▼────┐       ┌────▼────┐       ┌────▼────┐
    │ 受力    │       │ 受力    │       │ 受力    │
    │ 传感器1 │       │ 传感器2 │       │ 传感器3 │
    └────┬────┘       └────┬────┘       └────┬────┘
         │                 │                 │
         └─────────────────┼─────────────────┘
                           │
                      ┌────▼────┐
                      │  重物   │
                      └─────────┘
```

### 2. 硬件配置

#### 2.1 无人机端配置

**每台无人机配置**：
- PX4飞控无人机 × 1
- ESP32通信模块 × 1
- 受力传感器 × 1
- 绳索 × 1

**主网控制器配置**：
- ESP32主控制器 × 1
- 无线通信模块（WiFi/蓝牙）
- 电源管理模块

**重物配置**：
- 货物固定装置
- 绳索连接点
- 配重（可选）

#### 2.2 控制端配置

**遥控器配置**：
- 主控板（ESP32/树莓派）
- 显示屏（LCD/OLED）
- 操纵杆/按钮
- 无线通信模块

### 3. 通信架构

#### 3.1 通信拓扑

```
┌─────────────────────────────────────────────────────────────┐
│                      遥控器                                  │
│                         │                                   │
│                    WiFi/蓝牙                                │
│                         │                                   │
│                    ┌────▼────┐                             │
│                    │ 主网    │                             │
│                    │ 控制器  │                             │
│                    └────┬────┘                             │
│                         │                                   │
│              ┌──────────┼──────────┐                       │
│              │          │          │                       │
│         ┌────▼────┐ ┌────▼────┐ ┌────▼────┐               │
│         │ 无人机1 │ │ 无人机2 │ │ 无人机3 │               │
│         └─────────┘ └─────────┘ └─────────┘               │
└─────────────────────────────────────────────────────────────┘
```

#### 3.2 通信协议

**受力传感器数据包**：
```json
{
  "type": "force_sensor",
  "timestamp": 1234567890.123,
  "sensor_id": 1,
  "force": 15.5,
  "unit": "N",
  "status": "normal"
}
```

**无人机状态数据包**：
```json
{
  "type": "drone_state",
  "timestamp": 1234567890.123,
  "drone_id": 1,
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
  "battery": 85,
  "status": "armed"
}
```

**负载均衡控制包**：
```json
{
  "type": "load_balance",
  "timestamp": 1234567890.123,
  "drone_id": 1,
  "target_force": 15.0,
  "force_error": 0.5,
  "altitude_adjustment": -0.2,
  "status": "adjusting"
}
```

**应急控制包**：
```json
{
  "type": "emergency",
  "timestamp": 1234567890.123,
  "failed_drone_id": 2,
  "remaining_drones": [1, 3, 4, 5],
  "new_force_distribution": [20.0, 20.0, 20.0, 20.0],
  "action": "redistribute"
}
```

### 4. 软件架构

#### 4.1 系统模块划分

```
┌─────────────────────────────────────────────────────────────┐
│                      遥控器软件                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  数据采集   │  │  负载均衡   │  │  安全监控   │         │
│  │  模块       │  │  控制模块   │  │  模块       │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  通信管理   │  │  用户界面   │  │  应急处理   │         │
│  │  模块       │  │  模块       │  │  模块       │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                      主网控制器软件                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  传感器     │  │  网络管理   │  │  数据转发   │         │
│  │  数据采集   │  │  模块       │  │  模块       │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                      无人机软件                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  飞行控制   │  │  高度调整   │  │  状态上报   │         │
│  │  模块       │  │  模块       │  │  模块       │         │
│  └─────────────┘  └─────────────┘  └─────────────┘         │
└─────────────────────────────────────────────────────────────┘
```

#### 4.2 核心算法

**负载均衡算法**：
```python
class LoadBalancer:
    """负载均衡控制器"""
    
    def __init__(self, num_drones, total_weight):
        self.num_drones = num_drones
        self.total_weight = total_weight
        self.target_force = total_weight / num_drones  # 目标受力
        self.force_sensors = [0.0] * num_drones
        self.force_history = [[] for _ in range(num_drones)]
        
        # PID参数
        self.kp = 0.5
        self.ki = 0.1
        self.kd = 0.2
        
        # 积分项
        self.integral = [0.0] * num_drones
        self.last_error = [0.0] * num_drones
    
    def update_force_data(self, sensor_id, force):
        """更新受力数据"""
        self.force_sensors[sensor_id] = force
        self.force_history[sensor_id].append(force)
        
        # 保持历史数据长度
        if len(self.force_history[sensor_id]) > 100:
            self.force_history[sensor_id].pop(0)
    
    def calculate_force_error(self):
        """计算受力误差"""
        errors = []
        for i in range(self.num_drones):
            error = self.target_force - self.force_sensors[i]
            errors.append(error)
        return errors
    
    def calculate_altitude_adjustment(self, drone_id, error, dt):
        """计算高度调整量"""
        # PID控制
        self.integral[drone_id] += error * dt
        derivative = (error - self.last_error[drone_id]) / dt if dt > 0 else 0
        
        # 计算调整量
        adjustment = (self.kp * error + 
                     self.ki * self.integral[drone_id] + 
                     self.kd * derivative)
        
        # 限制调整范围
        adjustment = max(-1.0, min(1.0, adjustment))
        
        self.last_error[drone_id] = error
        return adjustment
    
    def check_balance(self):
        """检查负载均衡状态"""
        errors = self.calculate_force_error()
        max_error = max(abs(e) for e in errors)
        
        if max_error < 1.0:
            return "balanced"
        elif max_error < 3.0:
            return "adjusting"
        else:
            return "unbalanced"
    
    def redistribute_load(self, failed_drone_id):
        """重新分配负载（无人机故障时）"""
        # 计算剩余无人机数量
        remaining_drones = self.num_drones - 1
        
        # 计算新的目标受力
        new_target_force = self.total_weight / remaining_drones
        
        # 更新目标受力
        self.target_force = new_target_force
        
        # 清除故障无人机的数据
        self.force_sensors[failed_drone_id] = 0.0
        self.force_history[failed_drone_id] = []
        
        return new_target_force
```

**安全监控算法**：
```python
class SafetyMonitor:
    """安全监控器"""
    
    def __init__(self, num_drones):
        self.num_drones = num_drones
        self.drone_status = ["normal"] * num_drones
        self.force_sensors = [0.0] * num_drones
        self.battery_levels = [100] * num_drones
        
        # 安全阈值
        self.force_threshold = 50.0  # 最大受力（N）
        self.battery_threshold = 20.0  # 最低电量（%）
        self.altitude_threshold = 100.0  # 最大高度（m）
    
    def check_drone_health(self, drone_id):
        """检查无人机健康状态"""
        issues = []
        
        # 检查受力
        if self.force_sensors[drone_id] > self.force_threshold:
            issues.append(f"受力过大: {self.force_sensors[drone_id]}N")
        
        # 检查电量
        if self.battery_levels[drone_id] < self.battery_threshold:
            issues.append(f"电量过低: {self.battery_levels[drone_id]}%")
        
        # 检查状态
        if self.drone_status[drone_id] != "normal":
            issues.append(f"状态异常: {self.drone_status[drone_id]}")
        
        return issues
    
    def detect_failure(self):
        """检测无人机故障"""
        failed_drones = []
        
        for i in range(self.num_drones):
            issues = self.check_drone_health(i)
            if issues:
                failed_drones.append({
                    'drone_id': i,
                    'issues': issues
                })
        
        return failed_drones
    
    def calculate_remaining_capacity(self, failed_drone_id):
        """计算剩余承载能力"""
        # 假设每台无人机最大承载能力相同
        max_capacity_per_drone = 30.0  # N
        
        # 计算剩余无人机数量
        remaining_drones = self.num_drones - 1
        
        # 计算剩余总承载能力
        remaining_capacity = remaining_drones * max_capacity_per_drone
        
        return remaining_capacity
    
    def check_feasibility(self, total_weight, failed_drone_id):
        """检查是否可行继续运输"""
        remaining_capacity = self.calculate_remaining_capacity(failed_drone_id)
        
        if remaining_capacity >= total_weight:
            return True, "可行"
        else:
            return False, f"剩余承载能力不足: {remaining_capacity}N < {total_weight}N"
```

### 5. ROS仿真测试方案

#### 5.1 仿真环境搭建

**创建ROS包**：
```bash
# 创建工作空间
mkdir -p ~/catkin_ws/src
cd ~/catkin_ws/src

# 复制项目文件
cp -r /path/to/drone_formation/ros ~/catkin_ws/src/cargo_transport

# 编译
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

**启动仿真**：
```bash
# 终端1：启动多机仿真
roslaunch cargo_transport multi_drone_simulation.launch num_drones:=4

# 终端2：启动负载均衡控制
roslaunch cargo_transport load_balance_control.launch

# 终端3：启动安全监控
roslaunch cargo_transport safety_monitor.launch
```

#### 5.2 测试场景

**场景1：正常运输测试**
```bash
# 启动4机编队运输
roslaunch cargo_transport normal_transport.launch num_drones:=4

# 观察负载均衡
rqt_plot /load_balance/force_error

# 观察编队状态
rqt_plot /formation/status
```

**场景2：负载不均衡测试**
```bash
# 模拟负载不均衡
rosservice call /simulate_imbalance "drone_id: 1 force_offset: 5.0"

# 观察调整过程
rqt_plot /load_balance/altitude_adjustment
```

**场景3：无人机故障测试**
```bash
# 模拟无人机故障
rosservice call /simulate_failure "drone_id: 2"

# 观察应急响应
rqt_plot /emergency/status

# 观察负载重新分配
rqt_plot /load_balance/target_force
```

#### 5.3 性能评估指标

**负载均衡指标**：
- 受力误差标准差 < 2N
- 最大受力误差 < 5N
- 调整响应时间 < 2s

**安全性能指标**：
- 故障检测时间 < 1s
- 应急响应时间 < 3s
- 负载重新分配时间 < 5s

**运输性能指标**：
- 位置跟踪误差 < 1m
- 高度控制误差 < 0.5m
- 运输速度 > 2m/s

### 6. 实施步骤

#### 6.1 第一阶段：基础功能实现（2周）

**任务1：硬件搭建**
- 搭建4台PX4无人机
- 安装受力传感器
- 安装ESP32通信模块
- 搭建主网控制器

**任务2：通信系统实现**
- 实现传感器数据采集
- 实现无人机状态上报
- 实现遥控器数据接收

**任务3：基础控制实现**
- 实现负载均衡算法
- 实现高度调整控制
- 实现状态监控

#### 6.2 第二阶段：ROS仿真测试（2周）

**任务1：仿真环境搭建**
- 搭建多机仿真环境
- 实现虚拟受力传感器
- 实现负载均衡控制节点

**任务2：功能测试**
- 测试正常运输
- 测试负载均衡
- 测试应急响应

**任务3：性能优化**
- 优化控制参数
- 优化通信效率
- 优化安全策略

#### 6.3 第三阶段：实机测试（2周）

**任务1：地面测试**
- 测试传感器精度
- 测试通信可靠性
- 测试控制响应

**任务2：低空测试**
- 测试悬停稳定性
- 测试负载均衡
- 测试应急响应

**任务3：运输测试**
- 测试短距离运输
- 测试长距离运输
- 测试复杂环境

### 7. 安全冗余设计

#### 7.1 故障检测机制

**传感器故障检测**：
```python
def check_sensor_health(self, sensor_id):
    """检查传感器健康状态"""
    # 检查数据连续性
    if len(self.force_history[sensor_id]) < 10:
        return False, "数据不足"
    
    # 检查数据异常
    recent_data = self.force_history[sensor_id][-10:]
    std_dev = np.std(recent_data)
    
    if std_dev > 5.0:
        return False, f"数据波动过大: {std_dev}"
    
    # 检查数据范围
    current_force = self.force_sensors[sensor_id]
    if current_force < 0 or current_force > 100:
        return False, f"数据超出范围: {current_force}"
    
    return True, "正常"
```

**无人机故障检测**：
```python
def check_drone_health(self, drone_id):
    """检查无人机健康状态"""
    issues = []
    
    # 检查通信状态
    if not self.check_communication(drone_id):
        issues.append("通信丢失")
    
    # 检查电量
    if self.battery_levels[drone_id] < 20:
        issues.append(f"电量过低: {self.battery_levels[drone_id]}%")
    
    # 检查位置
    if not self.check_position(drone_id):
        issues.append("位置异常")
    
    # 检查受力
    if self.force_sensors[drone_id] > 50:
        issues.append(f"受力过大: {self.force_sensors[drone_id]}N")
    
    return issues
```

#### 7.2 应急处理流程

**故障处理流程**：
```
1. 检测故障
   ├─ 传感器故障检测
   ├─ 无人机故障检测
   └─ 通信故障检测

2. 评估影响
   ├─ 计算剩余承载能力
   ├─ 评估运输可行性
   └─ 确定应急等级

3. 执行应急
   ├─ 通知所有无人机
   ├─ 重新分配负载
   ├─ 调整飞行参数
   └─ 继续运输或返航

4. 恢复处理
   ├─ 尝试恢复故障
   ├─ 重新校准传感器
   └─ 验证系统状态
```

**负载重新分配算法**：
```python
def redistribute_load_after_failure(self, failed_drone_id, total_weight):
    """故障后重新分配负载"""
    # 计算剩余无人机数量
    remaining_drones = self.num_drones - 1
    
    # 计算新的目标受力
    new_target_force = total_weight / remaining_drones
    
    # 更新所有无人机的目标受力
    for i in range(self.num_drones):
        if i != failed_drone_id:
            self.target_forces[i] = new_target_force
    
    # 计算高度调整量
    adjustments = []
    for i in range(self.num_drones):
        if i != failed_drone_id:
            error = new_target_force - self.force_sensors[i]
            adjustment = self.calculate_altitude_adjustment(i, error, 0.02)
            adjustments.append(adjustment)
        else:
            adjustments.append(0.0)
    
    return adjustments
```

#### 7.3 安全保护机制

**地理围栏**：
```python
def check_geofence(self, drone_positions):
    """检查地理围栏"""
    violations = []
    
    for i, pos in enumerate(drone_positions):
        # 检查高度限制
        if pos[2] > self.max_altitude:
            violations.append({
                'drone_id': i,
                'type': 'altitude',
                'value': pos[2],
                'limit': self.max_altitude
            })
        
        # 检查水平范围
        distance = math.sqrt(pos[0]**2 + pos[1]**2)
        if distance > self.max_distance:
            violations.append({
                'drone_id': i,
                'type': 'distance',
                'value': distance,
                'limit': self.max_distance
            })
    
    return violations
```

**碰撞避免**：
```python
def check_collision_avoidance(self, drone_positions):
    """检查碰撞避免"""
    warnings = []
    
    for i in range(len(drone_positions)):
        for j in range(i+1, len(drone_positions)):
            # 计算距离
            distance = self.calculate_distance(
                drone_positions[i],
                drone_positions[j]
            )
            
            # 检查安全距离
            if distance < self.min_safe_distance:
                warnings.append({
                    'drone1': i,
                    'drone2': j,
                    'distance': distance,
                    'min_distance': self.min_safe_distance
                })
    
    return warnings
```

### 8. 性能优化

#### 8.1 通信优化

**数据压缩**：
```python
import zlib

def compress_data(self, data):
    """压缩数据"""
    json_data = json.dumps(data).encode('utf-8')
    compressed = zlib.compress(json_data)
    return compressed

def decompress_data(self, compressed):
    """解压数据"""
    decompressed = zlib.decompress(compressed)
    data = json.loads(decompressed.decode('utf-8'))
    return data
```

**批量发送**：
```python
def batch_send(self, messages):
    """批量发送消息"""
    # 合并消息
    batch = {
        'type': 'batch',
        'timestamp': time.time(),
        'messages': messages
    }
    
    # 压缩发送
    compressed = self.compress_data(batch)
    self.send(compressed)
```

#### 8.2 控制优化

**前馈控制**：
```python
def feedforward_control(self, master_velocity, master_acceleration):
    """前馈控制"""
    # 预测目标位置
    predicted_x = self.current_x + master_velocity[0] * self.dt + 0.5 * master_acceleration[0] * self.dt**2
    predicted_y = self.current_y + master_velocity[1] * self.dt + 0.5 * master_acceleration[1] * self.dt**2
    predicted_z = self.current_z + master_velocity[2] * self.dt + 0.5 * master_acceleration[2] * self.dt**2
    
    return (predicted_x, predicted_y, predicted_z)
```

**自适应PID**：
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
            self.kp = 1.5
        else:
            self.kp = 1.0
        
        # PID计算
        self.integral += error * dt
        derivative = (error - self.last_error) / dt if dt > 0 else 0
        
        output = self.kp * error + self.ki * self.integral + self.kd * derivative
        
        self.last_error = error
        return output
```

### 9. 测试检查清单

#### 9.1 硬件检查
- [ ] 无人机组装完成
- [ ] 受力传感器安装正确
- [ ] ESP32通信模块安装正确
- [ ] 主网控制器连接正常
- [ ] 绳索连接牢固
- [ ] 电池电量充足

#### 9.2 软件检查
- [ ] 传感器数据采集正常
- [ ] 通信连接正常
- [ ] 负载均衡算法正确
- [ ] 安全监控功能正常
- [ ] 应急处理程序正常

#### 9.3 功能检查
- [ ] 负载均衡控制正常
- [ ] 高度调整响应正常
- [ ] 故障检测准确
- [ ] 应急响应及时
- [ ] 运输过程稳定

#### 9.4 安全检查
- [ ] 地理围栏设置正确
- [ ] 碰撞避免功能正常
- [ ] 低电量保护正常
- [ ] 通信丢失保护正常
- [ ] 紧急降落功能正常

### 10. 总结

#### 10.1 关键要点

1. **系统架构**：采用分层架构，遥控器-主网控制器-无人机三层结构
2. **通信设计**：使用WiFi/蓝牙混合通信，保证实时性和可靠性
3. **负载均衡**：基于PID控制的高度调整算法，实现精确负载分配
4. **安全冗余**：多级故障检测和应急处理机制，保证运输安全
5. **ROS仿真**：先在仿真环境中验证算法，再进行实机测试

#### 10.2 推荐方案

- **3-4台无人机**：使用集中式控制，星型拓扑
- **5台以上无人机**：使用分层架构，混合拓扑

#### 10.3 实施建议

1. **先仿真后实机**：在ROS仿真环境中充分测试
2. **逐步扩展**：从3台开始，逐步扩展到5台
3. **重点测试**：重点测试负载均衡和应急响应
4. **安全第一**：始终把安全放在第一位

详见 [`docs/multi_drone_formation.md`](docs/multi_drone_formation.md) 了解多机编队扩展细节。
