# PX4无人机编队飞行系统

## 项目概述
本项目实现了一个基于PX4飞控和ESP32通信模块的双机编队飞行系统。主机由手动操控，从机自动保持相对位置进行伴飞。

## 系统架构

### 硬件组成
- **主机**: PX4飞控无人机（手动操控）
- **从机**: PX4飞控无人机（自动伴飞）
- **通信模块**: ESP32（WiFi/蓝牙通信）
- **地面站**: QGroundControl或自定义控制台

### 通信架构
```
[地面站/遥控器] <---> [主机PX4] <---> [ESP32主机] <--WiFi--> [ESP32从机] <---> [从机PX4]
```

## 目录结构
```
drone_formation/
├── README.md                    # 项目说明文档
├── esp32/                       # ESP32通信模块代码
│   ├── master/                  # 主机ESP32代码
│   │   └── master.ino
│   └── slave/                   # 从机ESP32代码
│       └── slave.ino
├── px4/                         # PX4相关配置
│   ├── master_config/           # 主机配置
│   └── slave_config/            # 从机配置
├── ground_station/              # 地面站控制程序
│   └── formation_control.py
├── ros/                         # ROS集成模块
│   ├── src/                     # ROS节点代码
│   │   └── formation_controller.py
│   ├── launch/                  # 启动文件
│   │   ├── formation_control.launch
│   │   └── dual_uav_simulation.launch
│   ├── package.xml
│   └── CMakeLists.txt
├── docs/                        # 文档
│   ├── architecture.md          # 架构设计文档
│   ├── communication_protocol.md # 通信协议文档
│   ├── setup_guide.md           # 安装配置指南
│   ├── integration_guide.md     # 系统集成指南
│   ├── quick_start.md           # 快速入门指南
│   └── ros_simulation_guide.md  # ROS仿真测试指南
└── tests/                       # 测试代码
    └── test_communication.py
```

## 功能特性
1. **实时位置共享**: 主机将位置、速度、姿态信息实时发送给从机
2. **相对位置保持**: 从机根据设定的相对位置偏移自动调整飞行
3. **安全保护**: 包含通信丢失保护、高度限制、地理围栏等安全机制
4. **灵活配置**: 可配置编队队形、相对位置偏移量等参数
5. **ROS集成**: 支持ROS仿真测试，无需使用实机

## 快速开始

### 方式1：ROS仿真测试（推荐）
```bash
# 1. 安装依赖
sudo apt install ros-noetic-mavros ros-noetic-mavros-extras

# 2. 启动双机仿真
roslaunch drone_formation dual_uav_simulation.launch

# 3. 启动编队控制
roslaunch drone_formation formation_control.launch
```

详见 [ROS仿真测试指南](docs/ros_simulation_guide.md)

### 方式2：实机测试
详见 [快速入门指南](docs/quick_start.md)

## 文档
- [架构设计文档](docs/architecture.md) - 系统架构和设计原理
- [通信协议文档](docs/communication_protocol.md) - 数据格式和通信协议
- [控制算法说明](docs/control_algorithm.md) - PID控制算法原理和应用
- [多机编队扩展指南](docs/multi_drone_formation.md) - 扩展到三机、五机编队
- [多无人机协同吊运系统方案](docs/cargo_transport_system.md) - 负载均衡运输系统设计
- [安装配置指南](docs/setup_guide.md) - 硬件连接和软件配置
- [系统集成指南](docs/integration_guide.md) - 系统集成和测试流程
- [快速入门指南](docs/quick_start.md) - 快速上手指南
- [ROS仿真测试指南](docs/ros_simulation_guide.md) - ROS仿真环境搭建和测试
- [ROS环境选择说明](docs/ros_environment_explanation.md) - ROS版本选择和环境说明

## 技术特点
- **通信方式**: ESP32通过WiFi UDP通信，延迟<50ms
- **控制频率**: 50Hz实时控制
- **编队精度**: 稳态误差<1米
- **最大跟随速度**: 10 m/s
- **支持扩展**: 可扩展到多机编队

## 安全注意事项
- 在开阔的室外场地进行测试
- 确保GPS信号良好（HDOP < 1.5）
- 电池电量充足（> 80%）
- 设置正确的地理围栏和高度限制
- 准备紧急接管设备
