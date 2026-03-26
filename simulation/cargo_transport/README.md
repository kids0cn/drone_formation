# 吊运仿真 (Phase 4)

## 目标
实现多无人机协同吊运运输，包含负载均衡控制、受力传感器数据融合。

## 目录结构
```
cargo_transport/
├── docs/
│   ├── load_balance.md         # 负载均衡算法
│   ├── force_sensors.md        # 受力传感器融合
│   ├── safety_protocol.md      # 安全协议
│   └── emergency_handling.md   # 应急处理
├── src/
│   ├── load_balancer.py        # 负载均衡控制器
│   ├── cargo_simulator.py      # 吊运仿真
│   └── safety_monitor.py       # 安全监控
├── config/
│   ├── cargo_params.yaml       # 吊运参数
│   └── safety_thresholds.yaml  # 安全阈值
└── scripts/
    └── test_cargo.sh           # 吊运测试
```

## 系统架构
```
         [遥控器]
            │
            ▼
    ┌──────────────────┐
    │   主网控制器      │  ← 负载均衡计算
    └────────┬─────────┘
              │
    ┌────────┼────────┐
    │        │        │
┌───▼──┐  ┌──▼──┐  ┌──▼──┐
│受力传感器│  │    │  │    │
└──┬──┘  └──┬──┘  └──┬──┘
   │        │        │
  [UAV1]   [UAV2]   [UAV3]
            │
       ┌────▼────┐
       │  重物   │
       └─────────┘
```

## 核心算法

### 1. 负载均衡
```python
def calculate_altitude_adjustment(drone_id, force_error):
    target_force = total_weight / num_drones
    adjustment = kp * force_error + ki * integral + kd * derivative
    return adjustment  # 调整高度改变受力
```

### 2. 故障重分配
```python
def redistribute_on_failure(failed_drone_id):
    remaining = num_drones - 1
    new_target_force = total_weight / remaining
    # 发送新目标受力给剩余无人机
```

## 快速开始

### 1. 启动仿真
```bash
roslaunch drone_formation cargo_transport.launch num_drones:=3
```

### 2. 测试负载均衡
```bash
# 模拟受力不均
rosservice call /simulation/imbalance "drone_id: 1 offset: 5.0"
```

### 3. 测试故障处理
```bash
# 模拟无人机故障
rosservice call /simulation/failure "drone_id: 2"
```

## 安全阈值

| 参数 | 阈值 | 说明 |
|------|------|------|
| 最大受力 | 50N | 超此值报警 |
| 最大高度 | 100m | 地理围栏 |
| 最低电量 | 20% | 自动返航 |
| 安全距离 | 3m | 碰撞避免 |

## 学习内容
1. 多机协同控制
2. 传感器数据融合
3. 安全冗余设计
4. 应急处理流程

## 硬件需求
- 受力传感器（HX711模块）
- 绳索连接装置
- ESP32通信模块