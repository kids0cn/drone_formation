# 多机编队仿真 (Phase 3)

## 目标
扩展到3-5架无人机的编队飞行，支持不同队形（V字形、菱形、一字形等）。

## 目录结构
```
multi_uav_formation/
├── docs/
│   ├── formation_design.md     # 队形设计指南
│   ├── collision_avoidance.md  # 避障算法
│   └── consensus_control.md   # 分布式控制
├── src/
│   ├── multi_controller.py     # 多机控制器
│   └── formation_manager.py    # 编队管理
├── config/
│   └── formations.yaml         # 队形配置
└── scripts/
    └── test_multi.sh           # 多机测试
```

## 支持的队形

### V字形
```
         [uav3]
        /
[uav1] ─── [uav2] (主机)
        \
         [uav4]
```

### 菱形
```
         [uav3]
        /     \
[uav4] ── [uav1] ── [uav2] (主机)
        \     /
         [uav5]
```

### 一字形
```
[uav1] ── [uav2] ── [uav3] ── [uav4] ── [uav5]
      (主机) →
```

## 快速开始

### 1. 启动3机仿真
```bash
roslaunch drone_formation multi_uav_simulation.launch num_drones:=3
```

### 2. 切换队形
```bash
rosservice call /formation/set_formation "type: 'v_shape'"
```

## 通信架构

### 集中式（星型）- 推荐3-5架
```
      [主机]
     / | | \
   [1] [2] [3]
```

### 分层架构 - 推荐5-10架
```
       [主机]
      /      \
  [从机1]  [从机2]
    |        |
 [从机3]  [从机4]
```

## 关键算法

### 1. 位置计算
```python
def calculate_target_position(master_pos, master_yaw, offset):
    rotated_x = offset.x * cos(master_yaw) - offset.y * sin(master_yaw)
    rotated_y = offset.x * sin(master_yaw) + offset.y * cos(master_yaw)
    return master_pos + (rotated_x, rotated_y, offset.z)
```

### 2. 避障检测
```python
def check_collision(drone1_pos, drone2_pos):
    distance = sqrt((x1-x2)² + (y1-y2)² + (z1-z2)²)
    return distance < SAFETY_DISTANCE  # 3m
```

## 学习内容
1. 队形设计与变换
2. 通信拓扑选择
3. 分布式/集中式控制
4. 碰撞避免算法

## 下一步
完成多机编队后，进入 [吊运仿真](../cargo_transport/) 阶段。