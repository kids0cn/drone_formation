# 3. PX4 SITL Gazebo 仿真工具入门指南

## 3.1 什么是 PX4 SITL Gazebo？

**SITL (Software In The Loop)** = 软件在环仿真
- 在电脑上运行 PX4 飞控代码
- 不需要真实硬件
- 使用 Gazebo 模拟物理环境

**Gazebo** = 3D 物理仿真器
- 模拟无人机动力学
- 模拟传感器（IMU、GPS、摄像头等）
- 模拟环境（重力、风、碰撞等）

## 3.2 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                    你的电脑                              │
│                                                         │
│  ┌─────────────┐      ┌─────────────┐      ┌──────────┐ │
│  │  Gazebo     │  →   │  PX4 SITL   │  →   │  MAVROS  │ │
│  │  (物理仿真) │      │  (飞控代码) │      │  (ROS接口)│ │
│  └─────────────┘      └─────────────┘      └──────────┘ │
│       ↑                    ↑                    ↑        │
│       │                    │                    │        │
│  ┌─────────────┐      ┌─────────────┐      ┌──────────┐ │
│  │ 你的控制代码│  ←   │  编队控制   │  ←   │  ROS话题  │ │
│  │  (Python)   │      │  (算法)     │      │          │ │
│  └─────────────┘      └─────────────┘      └──────────┘ │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

**数据流**：
1. 你的代码发送控制指令
2. MAVROS 将 ROS 消息转换为 MAVLink 协议
3. PX4 SITL 接收指令，执行飞控制律
4. PX4 发送控制信号给 Gazebo
5. Gazebo 计算物理仿真
6. 传感器数据通过 MAVROS 返回给你的代码

## 3.3 现有代码说明

### 启动文件

**dual_uav_simulation.launch** - 双机仿真启动
- 启动 Gazebo 仿真环境
- 启动两台 PX4 SITL（主机 uav1，从机 uav2）
- 启动两个 MAVROS 实例（分别连接两台无人机）
- 启动编队控制节点

**formation_control.launch** - 编队控制启动
- 启动 formation_controller.py（编队控制算法）
- 启动 formation_monitor.py（状态监控）
- 配置 PID 参数和编队偏移

**complete_system.launch** - 完整系统启动
- 包含仿真、控制、可视化、数据记录

### Python 节点

**formation_controller.py** - 编队控制核心
- 订阅主机位置：/uav1/mavros/local_position/pose
- 订阅从机位置：/uav2/mavros/local_position/pose
- 计算编队误差
- PID 控制算法
- 发布从机控制指令：/uav2/mavros/setpoint_position/local

**formation_monitor.py** - 状态监控
- 监控编队误差
- 发布编队状态话题
- 显示实时信息

### 工具脚本

**test_formation_performance.py** - 性能测试
- 自动运行不同参数测试
- 记录性能指标

**record_formation_data.py** - 数据记录
- 记录位置、速度、误差数据
- 保存为 CSV 文件

**analyze_formation_data.py** - 数据分析
- 分析编队性能
- 生成统计报告

**visualize_formation.py** - 可视化
- 绘制编队轨迹
- 显示误差曲线

## 3.4 如何构建 PX4 仿真系统

### 步骤1：安装依赖

```bash
# 安装 ROS Noetic
sudo apt install ros-noetic-desktop-full

# 安装 Gazebo
sudo apt install gazebo11 libgazebo11-dev

# 安装 PX4 依赖
sudo apt install ninja-build exiftool ninja-build protobuf-xml
sudo apt install python3-argparse python3-empy python3-genfrompy
sudo apt install python3-kconfiglib python3-numpy python3-pip
sudo apt install python3-pygame python3-setuptools python3-toml
sudo apt install python3-wheel
```

### 步骤2：下载 PX4 固件

```bash
cd ~
git clone https://github.com/PX4/PX4-Autopilot.git
cd PX4-Autopilot
```

### 步骤3：编译 SITL

```bash
# 安装 Ubuntu 依赖
bash ./Tools/setup/ubuntu.sh --no-sim-tools

# 编译 SITL + Gazebo
make px4_sitl_default gazebo
```

### 步骤4：配置环境变量

```bash
# 添加到 .bashrc
echo "source ~/PX4-Autopilot/Tools/simulation/gazebo-classic/setup_gazebo.bash ~/PX4-Autopilot ~/PX4-Autopilot/build/px4_sitl_default" >> ~/.bashrc
echo "export ROS_PACKAGE_PATH=\$ROS_PACKAGE_PATH:~/PX4-Autopilot" >> ~/.bashrc
echo "export ROS_PACKAGE_PATH=\$ROS_PACKAGE_PATH:~/PX4-Autopilot/Tools/sitl_gazebo" >> ~/.bashrc

# 重新加载
source ~/.bashrc
```

### 步骤5：安装 MAVROS

```bash
sudo apt install ros-noetic-mavros ros-noetic-mavros-extras

# 安装地理数据
wget https://raw.githubusercontent.com/mavlink/mavros/master/mavros/scripts/install_geographiclib_datasets.sh
chmod +x install_geographiclib_datasets.sh
sudo ./install_geographiclib_datasets.sh
```

### 步骤6：编译你的项目

```bash
cd ~/catkin_ws/src
# 复制你的项目到 src 目录
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

## 3.5 快速启动仿真

### 方法1：使用项目启动文件

```bash
# 终端1：启动双机仿真
source /opt/ros/noetic/setup.bash
source ~/catkin_ws/devel/setup.bash
roslaunch dual_uav_formation dual_uav_simulation.launch

# 终端2：启动编队控制（如果没自动启动）
roslaunch dual_uav_formation formation_control.launch
```

### 方法2：手动启动

```bash
# 终端1：启动 PX4 SITL
cd ~/PX4-Autopilot
make px4_sitl_default gazebo_iris

# 终端2：启动 MAVROS
roslaunch mavros px4.launch fcu_url:="udp://:14540@127.0.0.1:14557"

# 终端3：启动你的控制代码
python3 your_control_script.py
```

## 3.6 常用命令

### 查看话题

```bash
# 列出所有话题
rostopic list

# 查看话题信息
rostopic info /uav1/mavros/local_position/pose

# 查看话题数据
rostopic echo /uav1/mavros/local_position/pose

# 查看话题频率
rostopic hz /uav1/mavros/local_position/pose
```

### 控制无人机

```bash
# 解锁
rosservice call /uav1/mavros/cmd/arming "value: true"

# 切换到 OFFBOARD 模式
rosservice call /uav1/mavros/set_mode "base_mode: 0, custom_mode: 'OFFBOARD'"

# 发送位置指令
rostopic pub /uav1/mavros/setpoint_position/local geometry_msgs/PoseStamped "{header: {frame_id: 'map'}, pose: {position: {x: 0, y: 0, z: 5}, orientation: {w: 1}}}"
```

### 调试工具

```bash
# 启动 RViz
rviz

# 启动 RQT
rqt

# 记录数据
rosbag record -a -o test.bag

# 回放数据
rosbag play test.bag
```

## 3.7 参数调优

### 编队偏移

在 formation_control.launch 中修改：

```xml
<arg name="offset_x" default="-5.0" />
<arg name="offset_y" default="5.0" />
<arg name="offset_z" default="0.0" />
```

### PID 参数

```xml
<arg name="kp_xy" default="1.0" />
<arg name="ki_xy" default="0.1" />
<arg name="kd_xy" default="0.5" />
```

调优步骤：
1. 先设置 Ki=0, Kd=0
2. 增加 Kp 直到响应快速但不过冲
3. 增加 Kd 减少超调
4. 增加 Ki 消除稳态误差

## 3.8 常见问题

### 编译失败

```bash
# 清理并重新编译
cd ~/PX4-Autopilot
make clean
make px4_sitl_default gazebo
```

### MAVROS 连接失败

```bash
# 检查端口
netstat -ulnp | grep 14557

# 检查防火墙
sudo ufw status
```

### 仿真卡顿

```bash
# 降低仿真速度
export GAZEBO_SIM_SPEED_FACTOR=0.5

# 关闭 GUI
roslaunch dual_uav_formation dual_uav_simulation.launch gui:=false
```

## 3.9 下一步

1. 阅读 [04_ros_simulation_guide.md](04_ros_simulation_guide.md) 了解详细测试流程
2. 阅读 [07_control_algorithm.md](07_control_algorithm.md) 了解控制算法
3. 运行 test_formation_performance.py 进行性能测试
