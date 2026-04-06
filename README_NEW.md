# PX4无人机编队飞行系统

## 项目概述

本项目实现了一个基于PX4飞控和ESP32通信模块的无人机编队飞行系统。系统支持单机模拟、双机编队和多机编队三种实验模式，可以按照递进的方式进行学习和实验。

## 项目结构

```
drone_formation/
├── README_NEW.md              # 本文件
├── docs_new/                  # 新的文档目录（已编号去重）
│   ├── 01_quick_start.md     # 快速入门指南
│   ├── 02_ros_environment_explanation.md  # ROS环境说明
│   ├── 03_px4_sitl_gazebo_guide.md  # PX4 SITL Gazebo指南
│   ├── 04_ros_simulation_guide.md  # ROS仿真指南
│   ├── 05_architecture.md    # 系统架构
│   ├── 06_communication_protocol.md  # 通信协议
│   ├── 07_control_algorithm.md  # 控制算法
│   ├── 08_beginner_tips.md   # 新手调试技巧
│   ├── 09_multi_drone_formation.md  # 多机编队扩展
│   └── 10_cargo_transport_system.md  # 货物运输系统
├── single_uav/                # 单机模拟实验
│   ├── README.md             # 单机模拟说明
│   ├── CMakeLists.txt        # ROS包编译配置
│   ├── package.xml           # ROS包信息
│   ├── launch/               # 启动文件
│   ├── scripts/              # Python脚本
│   ├── src/                  # 源代码
│   └── config/               # 配置文件
├── dual_uav_formation/        # 双机编队实验
│   ├── README.md             # 双机编队说明
│   ├── CMakeLists.txt        # ROS包编译配置
│   ├── package.xml           # ROS包信息
│   ├── launch/               # 启动文件
│   ├── scripts/              # Python脚本
│   ├── src/                  # 源代码
│   ├── config/               # 配置文件
│   ├── rviz/                 # RViz配置
│   └── msg/                  # 消息定义
├── multi_uav_formation/       # 多机编队实验
│   ├── README.md             # 多机编队说明
│   ├── CMakeLists.txt        # ROS包编译配置
│   ├── package.xml           # ROS包信息
│   ├── launch/               # 启动文件
│   ├── scripts/              # Python脚本
│   ├── src/                  # 源代码
│   ├── config/               # 配置文件
│   ├── rviz/                 # RViz配置
│   └── msg/                  # 消息定义
├── hardware/                  # 硬件相关文件
│   ├── esp32/                # ESP32代码
│   │   ├── master/           # 主机代码
│   │   └── slave/            # 从机代码
│   └── sensors/              # 传感器相关
├── px4/                       # PX4配置文件
│   ├── master_config/        # 主机配置
│   └── slave_config/         # 从机配置
├── ground_station/            # 地面站程序
│   └── formation_control.py  # 编队控制程序
├── tests/                     # 测试代码
│   └── test_communication.py # 通信测试
└── docs/                      # 原始文档目录（保留）
```

## 实验顺序

按照以下顺序进行实验，循序渐进：

### 1. 单机模拟实验（single_uav/）

**目的**：验证单个无人机的基本飞行控制功能

**主要内容**：
- 基本飞行控制（起飞、降落、悬停）
- 位置控制
- 速度控制
- 圆形飞行测试

**快速开始**：
```bash
cd ~/catkin_ws
catkin_make
source devel/setup.bash

# 启动单机仿真
roslaunch single_uav single_uav_simulation.launch

# 启动控制程序
roslaunch single_uav single_uav.launch
```

**详细说明**：参见 [`single_uav/README.md`](single_uav/README.md)

### 2. 双机编队实验（dual_uav_formation/）

**目的**：验证两架无人机的编队飞行功能

**主要内容**：
- 主机位置跟踪
- 从机相对位置保持
- PID控制算法
- 编队误差监控

**快速开始**：
```bash
cd ~/catkin_ws
catkin_make
source devel/setup.bash

# 启动双机仿真
roslaunch dual_uav_formation dual_uav_simulation.launch

# 启动编队控制
roslaunch dual_uav_formation formation_control.launch
```

**详细说明**：参见 [`dual_uav_formation/README.md`](dual_uav_formation/README.md)

### 3. 多机编队实验（multi_uav_formation/）

**目的**：验证三架及以上无人机的编队飞行功能

**主要内容**：
- 多机编队控制
- 队形变换
- 避碰策略
- 分布式控制

**快速开始**：
```bash
cd ~/catkin_ws
catkin_make
source devel/setup.bash

# 启动多机仿真
roslaunch multi_uav_formation multi_uav_simulation.launch num_drones:=4

# 启动编队控制
roslaunch multi_uav_formation formation_control.launch
```

**详细说明**：参见 [`multi_uav_formation/README.md`](multi_uav_formation/README.md)

## 文档说明

### 新文档目录（docs_new/）

按照阅读顺序编号，去重合并：

1. **01_quick_start.md** - 快速入门指南（新手详细版）
2. **02_ros_environment_explanation.md** - ROS环境选择说明
3. **03_px4_sitl_gazebo_guide.md** - PX4 SITL Gazebo仿真工具入门指南
4. **04_ros_simulation_guide.md** - ROS仿真测试指南
5. **05_architecture.md** - 系统架构设计文档
6. **06_communication_protocol.md** - 通信协议文档
7. **07_control_algorithm.md** - 编队飞行控制算法说明
8. **08_beginner_tips.md** - 新手调试技巧和常见问题解答
9. **09_multi_drone_formation.md** - 多机编队扩展指南
10. **10_cargo_transport_system.md** - 多无人机协同吊运系统方案

### 阅读建议

- **新手**：按顺序阅读 01-08
- **有经验者**：直接阅读感兴趣的章节
- **多机编队**：重点阅读 09-10

## 系统要求

### 硬件要求

**必需硬件**：
- PX4飞控无人机（推荐Holybro X500或DJI F450套装）
- ESP32开发板（推荐ESP32-WROOM-32）
- USB数据线
- 杜邦线（母对母）
- 电脑（Windows/Mac/Linux均可）
- 电池

**可选硬件**：
- WiFi天线（增强信号）
- USB转TTL模块（用于调试）
- 遥控器（用于手动控制）

### 软件要求

**必需软件**：
- Arduino IDE 2.x（用于上传ESP32代码）
- QGroundControl 4.x（用于配置PX4）
- Python 3.8+（用于运行地面站程序）
- pymavlink库（用于MAVLink通信）

**可选软件**：
- VS Code（用于编辑代码）
- Git（用于版本控制）
- ROS Noetic（用于仿真测试）

## 快速开始

### 1. 环境搭建

#### 安装Arduino IDE
1. 访问 https://www.arduino.cc/en/software
2. 下载Arduino IDE 2.x
3. 安装并启动

#### 配置ESP32开发环境
1. 打开Arduino IDE
2. 点击 `文件` -> `首选项`
3. 在"附加开发板管理器网址"中添加：
   ```
   https://dl.espressif.com/dl/package_esp32_index.json
   ```
4. 点击 `工具` -> `开发板` -> `开发板管理器`
5. 搜索"esp32"并安装

#### 安装Python依赖
```bash
pip install pymavlink pyserial
```

#### 安装QGroundControl
1. 访问 https://qgroundcontrol.com/
2. 下载适合你操作系统的版本
3. 安装并启动

### 2. 硬件连接

#### 连接ESP32与PX4
```
ESP32              PX4
─────              ───
GPIO17 (TX)  ────► TELEM2 RX
GPIO16 (RX)  ◄──── TELEM2 TX
GND          ───── GND
```

### 3. 软件配置

#### 上传ESP32代码
1. 打开Arduino IDE
2. 打开 `hardware/esp32/master/master.ino`
3. 修改WiFi配置
4. 选择开发板和端口
5. 点击上传

#### 配置PX4参数
1. 连接PX4到电脑
2. 启动QGroundControl
3. 加载参数文件 `px4/master_config/params.txt`

### 4. 测试

#### 通信测试
```bash
python tests/test_communication.py
```

#### 单机测试
```bash
roslaunch single_uav single_uav_simulation.launch
```

#### 双机测试
```bash
roslaunch dual_uav_formation dual_uav_simulation.launch
```

## 常用命令

### ROS命令

```bash
# 启动仿真
roslaunch <package> <launch_file>

# 查看话题
rostopic list
rostopic echo /<topic>
rostopic hz /<topic>

# 查看服务
rosservice list
rosservice call /<service>

# 记录数据
rosbag record -a -o <filename>.bag

# 回放数据
rosbag play <filename>.bag
```

### PX4命令

```bash
# 解锁
rosservice call /uav1/mavros/cmd/arming "value: true"

# 切换模式
rosservice call /uav1/mavros/set_mode "base_mode: 0, custom_mode: 'OFFBOARD'"

# 发送位置指令
rostopic pub /uav1/mavros/setpoint_position/local geometry_msgs/PoseStamped "..."
```

## 调试技巧

### 1. 使用日志
```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logging.debug("调试信息")
logging.info("普通信息")
logging.warning("警告信息")
logging.error("错误信息")
```

### 2. 使用断点
```python
import pdb

def my_function():
    pdb.set_trace()
    # 你的代码
```

### 3. 使用监控
```python
def monitor():
    while True:
        # 计算性能指标
        print(f"性能指标: {value}")
        time.sleep(0.1)
```

## 常见问题

### 1. ESP32无法连接WiFi
- 检查SSID和密码
- 检查WiFi信号强度
- 尝试重启ESP32

### 2. PX4无法连接MAVLink
- 检查UART接线
- 检查波特率设置
- 检查MAVLink参数配置

### 3. 编队控制不准确
- 调整PID参数
- 检查GPS信号质量
- 检查通信延迟

### 4. 仿真卡顿
- 降低仿真速度
- 减少传感器频率
- 关闭GUI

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

## 扩展功能

### 1. 多机编队
- 支持扩展到N架无人机编队
- 采用星型或网状拓扑结构
- 分布式或集中式控制策略

### 2. 队形变换
- 支持动态队形变换
- 预设队形：一字形、V字形、圆形等
- 平滑过渡算法

### 3. 任务规划
- 支持航点任务
- 支持区域搜索
- 支持协同作业

### 4. 货物运输
- 多无人机协同吊运
- 负载均衡控制
- 安全冗余设计

## 参考资料

- [PX4官方文档](https://docs.px4.io/)
- [MAVROS文档](http://wiki.ros.org/mavros)
- [ROS教程](http://wiki.ros.org/ROS/Tutorials)
- [Gazebo文档](http://gazebosim.org/tutorials)
- [Arduino ESP32文档](https://docs.espressif.com/projects/arduino-esp32/en/latest/)

## 联系方式

如有问题，请参考项目文档或提交Issue。

## 许可证

本项目采用MIT许可证。
