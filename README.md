# PX4无人机编队飞行与运输系统

## 项目目标

循序渐进实现多无人机编队运输系统：
1. **Phase 1**: 单机PX4仿真 → 2. **Phase 2**: 2机编队 → 3. **Phase 3**: 3-5机编队 → 4. **Phase 4**: 吊运运输

## 目录结构

```
drone_formation/
├── simulation/               # ROS仿真（核心代码）
│   ├── single_uav/          # Phase 1: 单机仿真
│   ├── 2_uav_formation/     # Phase 2: 2机编队
│   ├── multi_uav_formation/ # Phase 3: 多机编队
│   └── cargo_transport/     # Phase 4: 吊运仿真
│
├── hardware/                # 硬件相关
│   ├── esp32/              # ESP32通信模块
│   └── sensors/            # 传感器模块
│
├── docs/                    # 参考文档（合并整理中）
└── tests/                   # 测试代码
```

## 学习路线

### Phase 1: 单机仿真
```
simulation/single_uav/
```
- PX4 SITL环境搭建
- Gazebo仿真使用
- MAVROS基础

### Phase 2: 2机编队
```
simulation/2_uav_formation/
```
- 主机(手动) + 从机(自动跟随)
- PID控制算法
- ESP32通信

### Phase 3: 多机编队
```
simulation/multi_uav_formation/
```
- 3-5机编队支持
- 队形设计(V字形/菱形)
- 避障算法

### Phase 4: 吊运
```
simulation/cargo_transport/
```
- 负载均衡控制
- 受力传感器
- 应急处理

### 硬件
```
hardware/esp32/        # ESP32代码+硬件连接
hardware/sensors/      # 传感器模块
```

## 快速开始

### 环境依赖

```bash
# Ubuntu 20.04+
# ROS Noetic
sudo apt install ros-noetic-desktop-full

# Gazebo
sudo apt install gazebo11 libgazebo11-dev

# MAVROS
sudo apt install ros-noetic-mavros ros-noetic-mavros-extras
wget https://raw.githubusercontent.com/mavlink/mavros/master/mavros/scripts/install_geographiclib_datasets.sh
sudo ./install_geographiclib_datasets.sh

# PX4固件
git clone https://github.com/PX4/PX4-Autopilot.git ~/PX4-Autopilot
cd ~/PX4-Autopilot
make px4_sitl_default gazebo
```

### 从这里开始

1. **先学单机仿真**: [simulation/single_uav/](simulation/single_uav/README.md)
2. **再学2机编队**: [simulation/2_uav_formation/](simulation/2_uav_formation/README.md)
3. **扩展到多机**: [simulation/multi_uav_formation/](simulation/multi_uav_formation/README.md)
4. **学习吊运**: [simulation/cargo_transport/](simulation/cargo_transport/README.md)
5. **硬件ESP32**: [hardware/esp32/](hardware/esp32/README.md)

## 项目特点

- **模块化设计**: 每个阶段独立，可单独测试
- **渐进式学习**: 从简单到复杂，循序渐进
- **仿真优先**: 先在仿真中验证，再进行实机测试
- **文档完整**: 每个阶段都有详细的学习指南

## 技术栈

- PX4飞控
- Gazebo仿真
- ROS/MavROS
- ESP32 (WiFi通信)
- Python/C++

## 支持

更多文档见 [docs/](docs/) 目录（有部分内容重复，正在整理中）