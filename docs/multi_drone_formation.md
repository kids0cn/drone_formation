# 多机编队扩展指南

## 概述
本文档介绍如何将双机编队系统扩展到三机、五机甚至更多无人机的编队飞行。

## 多机编队架构

### 1. 通信拓扑结构

#### 1.1 集中式架构（星型拓扑）
```
        [主机]
       /  |  \
      /   |   \
   [从机1] [从机2] [从机3]
```

**优点**：
- 控制逻辑简单
- 易于实现和调试
- 决策统一

**缺点**：
- 主机负载大
- 单点故障风险
- 扩展性有限

**适用场景**：
- 小规模编队（3-5架）
- 简单任务
- 原型验证

#### 1.2 分布式架构（网状拓扑）
```
   [从机1] --- [从机2]
     |  \     /  |
     |   \   /   |
     |    \ /    |
   [从机3] --- [从机4]
```

**优点**：
- 无单点故障
- 扩展性好
- 负载均衡

**缺点**：
- 控制逻辑复杂
- 需要一致性算法
- 调试困难

**适用场景**：
- 大规模编队（>5架）
- 复杂任务
- 高可靠性要求

#### 1.3 分层架构（推荐）
```
        [主机]
       /      \
   [从机1]  [从机2]
   /    \    /    \
[从机3] [从机4] [从机5] [从机6]
```

**优点**：
- 兼顾集中式和分布式优点
- 易于扩展
- 负载分散

**缺点**：
- 需要设计分层策略
- 实现复杂度中等

**适用场景**：
- 中等规模编队（5-10架）
- 实际应用

### 2. 编队队形设计

#### 2.1 常见队形

**一字形（纵队）**
```
[主机] -> [从机1] -> [从机2] -> [从机3]
```
- 优点：简单，适合穿越狭窄空间
- 缺点：视野受限，机动性差

**V字形**
```
        [从机1]
       /
[主机]
       \
        [从机2]
```
- 优点：视野好，气动效率高
- 缺点：需要精确控制

**菱形**
```
        [从机1]
       /     \
[从机2] --- [主机] --- [从机3]
       \     /
        [从机4]
```
- 优点：全方位覆盖，稳定性好
- 缺点：需要更多无人机

**圆形**
```
      [从机1]
    /         \
[从机4]  [主机]  [从机2]
    \         /
      [从机3]
```
- 优点：全方位覆盖，美观
- 缺点：控制复杂

#### 2.2 动态队形变换
```python
# 队形变换示例
formation_types = {
    'line': [(0, 0), (-5, 0), (-10, 0), (-15, 0)],
    'v_shape': [(0, 0), (-5, 5), (-5, -5), (-10, 10), (-10, -10)],
    'diamond': [(0, 0), (-5, 5), (-5, -5), (-10, 0), (-15, 0)],
    'circle': [(0, 0), (5, 0), (0, 5), (-5, 0), (0, -5)]
}

# 平滑过渡
def interpolate_formation(current, target, alpha):
    """线性插值实现平滑过渡"""
    return [
        (c[0] + (t[0] - c[0]) * alpha, c[1] + (t[1] - c[1]) * alpha)
        for c, t in zip(current, target)
    ]
```

### 3. 通信架构设计

#### 3.1 系统ID分配
```python
# 系统ID分配方案
SYSTEM_IDS = {
    'master': 1,      # 主机
    'slave_1': 2,     # 从机1
    'slave_2': 3,     # 从机2
    'slave_3': 4,     # 从机3
    'slave_4': 5,     # 从机4
    'slave_5': 6,     # 从机5
}
```

#### 3.2 通信协议扩展
```json
{
  "type": "state",
  "system_id": 1,
  "timestamp": 1234567890.123,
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
  "formation": {
    "type": "v_shape",
    "index": 0,
    "neighbors": [2, 3]
  }
}
```

#### 3.3 通信方式选择

**方案1：WiFi UDP广播**
```python
# 主机广播给所有从机
import socket

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

# 广播到所有从机
for slave_ip in slave_ips:
    sock.sendto(data, (slave_ip, 14551))
```

**方案2：WiFi UDP组播**
```python
# 使用组播地址
MULTICAST_GROUP = '224.1.1.1'
MULTICAST_PORT = 5007

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)

# 发送到组播地址
sock.sendto(data, (MULTICAST_GROUP, MULTICAST_PORT))
```

**方案3：ESP-NOW（推荐）**
```cpp
// ESP32 ESP-NOW通信
#include <esp_now.h>
#include <WiFi.h>

// 注册所有从机的MAC地址
uint8_t slave1_mac[] = {0xXX, 0xXX, 0xXX, 0xXX, 0xXX, 0xXX};
uint8_t slave2_mac[] = {0xXX, 0xXX, 0xXX, 0xXX, 0xXX, 0xXX};

// 添加从机到配对列表
esp_now_peer_info_t peerInfo;
memcpy(peerInfo.peer_addr, slave1_mac, 6);
esp_now_add_peer(&peerInfo);

// 广播发送
esp_now_send(NULL, (uint8_t *)&data, sizeof(data));
```

### 4. 控制架构设计

#### 4.1 集中式控制
```python
class CentralizedFormationController:
    """集中式编队控制器"""
    
    def __init__(self, num_drones):
        self.num_drones = num_drones
        self.drones = [DroneState() for _ in range(num_drones)]
        self.formation_offsets = self.calculate_formation_offsets()
    
    def calculate_formation_offsets(self):
        """计算编队偏移"""
        # V字形编队
        offsets = [(0, 0, 0)]  # 主机
        for i in range(1, self.num_drones):
            angle = (i - 1) * 30 * math.pi / 180
            distance = i * 5
            x = -distance * math.cos(angle)
            y = distance * math.sin(angle)
            offsets.append((x, y, 0))
        return offsets
    
    def calculate_target_positions(self, master_pos, master_heading):
        """计算所有无人机的目标位置"""
        targets = []
        for i, offset in enumerate(self.formation_offsets):
            # 旋转偏移量
            rotated_x = offset[0] * math.cos(master_heading) - offset[1] * math.sin(master_heading)
            rotated_y = offset[0] * math.sin(master_heading) + offset[1] * math.cos(master_heading)
            
            # 计算目标位置
            target_x = master_pos[0] + rotated_x
            target_y = master_pos[1] + rotated_y
            target_z = master_pos[2] + offset[2]
            
            targets.append((target_x, target_y, target_z))
        return targets
    
    def calculate_control_commands(self, targets, current_positions):
        """计算所有无人机的控制指令"""
        commands = []
        for i, (target, current) in enumerate(zip(targets, current_positions)):
            # PID控制
            error_x = target[0] - current[0]
            error_y = target[1] - current[1]
            error_z = target[2] - current[2]
            
            vx = self.pid_x.compute(error_x)
            vy = self.pid_y.compute(error_y)
            vz = self.pid_z.compute(error_z)
            
            commands.append((vx, vy, vz))
        return commands
```

#### 4.2 分布式控制
```python
class DistributedFormationController:
    """分布式编队控制器"""
    
    def __init__(self, drone_id, neighbors):
        self.drone_id = drone_id
        self.neighbors = neighbors  # 邻居无人机ID列表
        self.formation_offset = self.get_formation_offset()
    
    def get_formation_offset(self):
        """获取本机在编队中的偏移"""
        # 根据无人机ID确定偏移
        offsets = {
            1: (0, 0, 0),      # 主机
            2: (-5, 5, 0),     # 从机1
            3: (-5, -5, 0),    # 从机2
            4: (-10, 10, 0),   # 从机3
            5: (-10, -10, 0),  # 从机4
        }
        return offsets.get(self.drone_id, (0, 0, 0))
    
    def calculate_target_position(self, master_pos, master_heading):
        """计算本机目标位置"""
        # 旋转偏移量
        rotated_x = self.formation_offset[0] * math.cos(master_heading) - self.formation_offset[1] * math.sin(master_heading)
        rotated_y = self.formation_offset[0] * math.sin(master_heading) + self.formation_offset[1] * math.cos(master_heading)
        
        # 计算目标位置
        target_x = master_pos[0] + rotated_x
        target_y = master_pos[1] + rotated_y
        target_z = master_pos[2] + self.formation_offset[2]
        
        return (target_x, target_y, target_z)
    
    def consensus_algorithm(self, neighbor_positions, target_position):
        """一致性算法（用于分布式控制）"""
        # 计算邻居的平均位置
        avg_x = sum(pos[0] for pos in neighbor_positions) / len(neighbor_positions)
        avg_y = sum(pos[1] for pos in neighbor_positions) / len(neighbor_positions)
        avg_z = sum(pos[2] for pos in neighbor_positions) / len(neighbor_positions)
        
        # 一致性更新
        alpha = 0.1  # 一致性增益
        target_x = target_position[0] + alpha * (avg_x - target_position[0])
        target_y = target_position[1] + alpha * (avg_y - target_position[1])
        target_z = target_position[2] + alpha * (avg_z - target_position[2])
        
        return (target_x, target_y, target_z)
```

### 5. 避碰策略

#### 5.1 安全距离
```python
# 安全距离配置
SAFETY_DISTANCE = 3.0  # 最小安全距离（米）
WARNING_DISTANCE = 5.0  # 警告距离（米）

def check_collision_avoidance(self, drone_positions):
    """避碰检查"""
    for i, pos1 in enumerate(drone_positions):
        for j, pos2 in enumerate(drone_positions):
            if i >= j:
                continue
            
            # 计算距离
            distance = math.sqrt(
                (pos1[0] - pos2[0])**2 +
                (pos1[1] - pos2[1])**2 +
                (pos1[2] - pos2[2])**2
            )
            
            # 检查是否需要避碰
            if distance < SAFETY_DISTANCE:
                # 执行避碰
                self.execute_collision_avoidance(i, j, pos1, pos2)
            elif distance < WARNING_DISTANCE:
                # 发出警告
                self.warning_collision(i, j, distance)
```

#### 5.2 避碰算法
```python
def execute_collision_avoidance(self, drone1_id, drone2_id, pos1, pos2):
    """执行避碰"""
    # 计算避碰方向
    dx = pos2[0] - pos1[0]
    dy = pos2[1] - pos1[1]
    dz = pos2[2] - pos1[2]
    
    # 归一化
    distance = math.sqrt(dx**2 + dy**2 + dz**2)
    if distance > 0:
        dx /= distance
        dy /= distance
        dz /= distance
    
    # 计算避碰速度
    avoidance_speed = 2.0  # m/s
    
    # 无人机1向相反方向移动
    self.send_velocity_command(drone1_id, -dx * avoidance_speed, -dy * avoidance_speed, -dz * avoidance_speed)
    
    # 无人机2向相反方向移动
    self.send_velocity_command(drone2_id, dx * avoidance_speed, dy * avoidance_speed, dz * avoidance_speed)
```

### 6. 代码扩展

#### 6.1 ESP32代码扩展
```cpp
// 多机编队ESP32代码
#define NUM_DRONES 5
#define SYSTEM_ID_MASTER 1
#define SYSTEM_ID_SLAVE_1 2
#define SYSTEM_ID_SLAVE_2 3
#define SYSTEM_ID_SLAVE_3 4
#define SYSTEM_ID_SLAVE_4 5

// 从机IP地址
const char* slave_ips[NUM_DRONES - 1] = {
    "192.168.4.2",
    "192.168.4.3",
    "192.168.4.4",
    "192.168.4.5"
};

// 广播发送给所有从机
void broadcastToSlaves(const char* data) {
    for (int i = 0; i < NUM_DRONES - 1; i++) {
        sendUDP(slave_ips[i], UDP_PORT, data);
    }
}
```

#### 6.2 ROS代码扩展
```python
# 多机编队ROS节点
class MultiDroneFormationController:
    """多机编队控制器"""
    
    def __init__(self, num_drones):
        self.num_drones = num_drones
        
        # 创建所有无人机的状态订阅者
        self.drone_states = {}
        for i in range(1, num_drones + 1):
            rospy.Subscriber(f'/uav{i}/mavros/local_position/pose',
                           PoseStamped,
                           lambda msg, id=i: self.pose_callback(msg, id))
        
        # 创建所有无人机的控制发布者
        self.setpoint_pubs = {}
        for i in range(2, num_drones + 1):  # 从机需要控制
            self.setpoint_pubs[i] = rospy.Publisher(
                f'/uav{i}/mavros/setpoint_velocity/cmd_vel',
                TwistStamped,
                queue_size=10
            )
    
    def pose_callback(self, msg, drone_id):
        """位置回调"""
        self.drone_states[drone_id] = msg
    
    def calculate_formation_offsets(self):
        """计算编队偏移"""
        # V字形编队
        offsets = {}
        offsets[1] = (0, 0, 0)  # 主机
        
        for i in range(2, self.num_drones + 1):
            angle = (i - 2) * 30 * math.pi / 180
            distance = (i - 1) * 5
            x = -distance * math.cos(angle)
            y = distance * math.sin(angle)
            offsets[i] = (x, y, 0)
        
        return offsets
    
    def execute_control(self):
        """执行控制"""
        if 1 not in self.drone_states:
            return
        
        master_pose = self.drone_states[1]
        master_pos = (master_pose.pose.position.x,
                     master_pose.pose.position.y,
                     master_pose.pose.position.z)
        
        # 获取主机航向
        orientation = master_pose.pose.orientation
        quaternion = [orientation.x, orientation.y, orientation.z, orientation.w]
        _, _, master_yaw = euler_from_quaternion(quaternion)
        
        # 计算所有从机的目标位置
        offsets = self.calculate_formation_offsets()
        
        for drone_id in range(2, self.num_drones + 1):
            if drone_id not in self.drone_states:
                continue
            
            # 计算目标位置
            offset = offsets[drone_id]
            rotated_x = offset[0] * math.cos(master_yaw) - offset[1] * math.sin(master_yaw)
            rotated_y = offset[0] * math.sin(master_yaw) + offset[1] * math.cos(master_yaw)
            
            target_x = master_pos[0] + rotated_x
            target_y = master_pos[1] + rotated_y
            target_z = master_pos[2] + offset[2]
            
            # 计算控制指令
            current_pos = self.drone_states[drone_id]
            error_x = target_x - current_pos.pose.position.x
            error_y = target_y - current_pos.pose.position.y
            error_z = target_z - current_pos.pose.position.z
            
            # PID控制
            vx = self.pid_x.compute(error_x)
            vy = self.pid_y.compute(error_y)
            vz = self.pid_z.compute(error_z)
            
            # 发布控制指令
            velocity_cmd = TwistStamped()
            velocity_cmd.twist.linear.x = vx
            velocity_cmd.twist.linear.y = vy
            velocity_cmd.twist.linear.z = vz
            
            self.setpoint_pubs[drone_id].publish(velocity_cmd)
```

### 7. 测试流程

#### 7.1 逐步扩展测试
```
阶段1：双机编队（已完成）
  - 验证基本编队功能
  - 验证通信可靠性
  - 验证控制精度

阶段2：三机编队
  - 添加第三架无人机
  - 测试V字形编队
  - 验证避碰功能

阶段3：五机编队
  - 添加第四、五架无人机
  - 测试菱形编队
  - 验证队形变换

阶段4：多机编队
  - 扩展到更多无人机
  - 测试复杂队形
  - 验证分布式控制
```

#### 7.2 测试检查清单
- [ ] 通信连接正常
- [ ] 位置数据准确
- [ ] 编队队形正确
- [ ] 避碰功能正常
- [ ] 队形变换平滑
- [ ] 安全保护有效

### 8. 性能优化

#### 8.1 通信优化
```python
# 使用组播减少网络负载
MULTICAST_GROUP = '224.1.1.1'
MULTICAST_PORT = 5007

# 压缩数据
import zlib
compressed_data = zlib.compress(data)

# 减少发送频率
SEND_RATE = 20  # Hz（从50Hz降到20Hz）
```

#### 8.2 控制优化
```python
# 使用前馈控制
def feedforward_control(self, master_velocity, master_acceleration):
    """前馈控制"""
    # 根据主机速度和加速度预测从机目标
    predicted_x = self.current_x + master_velocity[0] * self.dt + 0.5 * master_acceleration[0] * self.dt**2
    predicted_y = self.current_y + master_velocity[1] * self.dt + 0.5 * master_acceleration[1] * self.dt**2
    predicted_z = self.current_z + master_velocity[2] * self.dt + 0.5 * master_acceleration[2] * self.dt**2
    
    return (predicted_x, predicted_y, predicted_z)

# 使用自适应PID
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

### 9. 安全考虑

#### 9.1 故障处理
```python
def handle_drone_failure(self, failed_drone_id):
    """处理无人机故障"""
    # 1. 检测故障
    if not self.check_drone_health(failed_drone_id):
        # 2. 通知其他无人机
        self.broadcast_failure_alert(failed_drone_id)
        
        # 3. 重新规划编队
        self.replan_formation(failed_drone_id)
        
        # 4. 执行应急程序
        self.execute_emergency_procedure(failed_drone_id)
```

#### 9.2 通信丢失处理
```python
def handle_communication_loss(self, lost_drone_id):
    """处理通信丢失"""
    # 1. 检测通信丢失
    if self.check_communication_loss(lost_drone_id):
        # 2. 最后已知位置
        last_known_pos = self.get_last_known_position(lost_drone_id)
        
        # 3. 避开该区域
        self.avoid_area(last_known_pos)
        
        # 4. 等待恢复或执行应急程序
        if not self.wait_for_recovery(lost_drone_id, timeout=5.0):
            self.execute_emergency_procedure(lost_drone_id)
```

### 10. 总结

#### 10.1 关键要点
1. **通信拓扑**：选择合适的拓扑结构（星型、网状、分层）
2. **队形设计**：设计合理的编队队形和变换策略
3. **控制架构**：选择集中式或分布式控制
4. **避碰策略**：实现有效的避碰算法
5. **安全保护**：处理故障和通信丢失

#### 10.2 推荐方案
- **3-5架**：使用集中式控制，星型拓扑
- **5-10架**：使用分层架构，混合拓扑
- **>10架**：使用分布式控制，网状拓扑

#### 10.3 扩展步骤
1. 先实现双机编队（已完成）
2. 扩展到三机编队
3. 测试V字形编队
4. 扩展到五机编队
5. 测试复杂队形
6. 实现队形变换
7. 优化性能和安全性

详见 [`docs/control_algorithm.md`](docs/control_algorithm.md) 了解控制算法原理。
