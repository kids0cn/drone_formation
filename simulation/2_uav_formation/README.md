# 2机编队仿真 (Phase 2)

## 目标
实现主机(Leader)和从机(Follower)的编队飞行，从机自动跟随主机保持相对位置。

## 实际代码位置
编队控制核心代码位于ROS包的 `ros/src/` 目录下：
- `ros/src/formation_controller.py` - 编队控制器
- `ros/src/formation_monitor.py` - 状态监控

## 系统架构
```
[主机 uav1] ←───WiFi/ESP32──────── [从机 uav2]
   (手动控制)   状态同步          (自动跟随)
```

## 快速开始

### 1. 启动仿真
```bash
# 终端1: 启动PX4双机仿真
roslaunch drone_formation dual_uav_simulation.launch

# 终端2: 启动编队控制器
roslaunch drone_formation formation_control.launch
```

### 2. 手动控制主机飞行
```bash
# 使用遥控器或QGroundControl手动控制uav1飞行

# 观察从机uav2是否自动跟随
rostopic echo /formation/error
```

## 控制原理

### 1. 相对位置计算
从机目标位置 = 主机位置 + 编队偏移(旋转后)

```python
# 根据主机航向旋转偏移量
rotated_x = offset_x * cos(yaw) - offset_y * sin(yaw)
rotated_y = offset_x * sin(yaw) + offset_y * cos(yaw)
target_x = master_x + rotated_x
target_y = master_y + rotated_y
```

### 2. PID控制
位置误差 → PID控制器 → 速度指令

```python
vx = kp * error_x + ki * integral_x + kd * derivative_x
```

## 参数配置

在launch文件中修改：
```xml
<arg name="offset_x" default="-5.0" />  <!-- 前后距离 -->
<arg name="offset_y" default="5.0" />   <!-- 左右距离 -->
<arg name="offset_z" default="0.0" />   <!-- 高度差 -->
```

## 学习内容
1. 编队控制算法（PID控制器）
2. 坐标转换（NED坐标系）
3. 通信协议设计
4. ROS话题与服务使用

## 下一步
完成2机编队后，进入 [多机编队](../multi_uav_formation/) 阶段。