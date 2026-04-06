# 多机编队仿真 - ROS + PX4 + Gazebo

## 项目简介

本项目实现3-5架无人机的编队飞行仿真，支持多种队形（V字形、菱形、一字形等）。通过本项目，你将掌握：

- 多机PX4 SITL仿真环境搭建
- 多机MAVROS配置
- 多机编队控制算法
- 队形设计与变换
- 碰撞避免算法
- 分布式/集中式控制

## 系统要求

- Ubuntu 20.04
- ROS Noetic
- Gazebo 11
- PX4固件 v1.14+

## 环境准备

### 1. 安装ROS Noetic

```bash
sudo sh -c 'echo "deb http://packages.ros.org/ros/ubuntu $(lsb_release -sc) main" > /etc/apt/sources.list.d/ros-latest.list'
sudo apt-key adv --keyserver 'hkp://keyserver.ubuntu.com:80' --recv-key C1CF6E31E6BADE8868B172B4F42ED6FBAB17C654
sudo apt update
sudo apt install ros-noetic-desktop-full
echo "source /opt/ros/noetic/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

### 2. 安装Gazebo和MAVROS

```bash
sudo apt install gazebo11 libgazebo11-dev
sudo apt install ros-noetic-mavros ros-noetic-mavros-extras

# 安装地理数据
wget https://raw.githubusercontent.com/mavlink/mavros/master/mavros/scripts/install_geographiclib_datasets.sh
chmod +x install_geographiclib_datasets.sh
sudo ./install_geographiclib_datasets.sh
```

### 3. 安装PX4 SITL

```bash
cd ~
git clone https://github.com/PX4/PX4-Autopilot.git --branch Release/v1.14 --depth 1
cd PX4-Autopilot

# 安装依赖
bash ./Tools/setup/ubuntu.sh --no-sim-tools

# 编译SITL + Gazebo
make px4_sitl_default gazebo

# 配置环境变量
echo "source ~/PX4-Autopilot/Tools/simulation/gazebo-classic/setup_gazebo.bash ~/PX4-Autopilot ~/PX4-Autopilot/build/px4_sitl_default" >> ~/.bashrc
echo "export ROS_PACKAGE_PATH=\$ROS_PACKAGE_PATH:~/PX4-Autopilot" >> ~/.bashrc
echo "export ROS_PACKAGE_PATH=\$ROS_PACKAGE_PATH:~/PX4-Autopilot/Tools/sitl_gazebo" >> ~/.bashrc
source ~/.bashrc
```

### 4. 编译本项目

```bash
mkdir -p ~/catkin_ws/src
cd ~/catkin_ws/src
# 将本文件夹复制到catkin_ws/src
# cp -r multi_uav_formation_simulation ~/catkin_ws/src/

cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

## 目录结构

```
multi_uav_formation_simulation/
├── README.md                         # 本文档
├── CMakeLists.txt                    # ROS编译配置
├── package.xml                       # ROS包配置
├── launch/
│   ├── multi_uav_simulation.launch   # 多机仿真启动文件
│   └── formation_control.launch      # 编队控制启动文件
├── scripts/
│   ├── multi_formation_controller.py # 多机编队控制器
│   ├── formation_manager.py          # 编队管理器
│   ├── collision_avoidance.py        # 碰撞避免
│   └── test_multi_formation.py       # 多机测试脚本
├── config/
│   └── formation_params.yaml         # 编队参数配置
└── rviz/
    └── multi_uav.rviz                # RViz配置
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

### 1. 启动多机仿真

```bash
# 终端1: 启动PX4多机SITL仿真（3架）
roslaunch multi_uav_formation_simulation multi_uav_simulation.launch num_drones:=3

# 终端2: 启动编队控制器
roslaunch multi_uav_formation_simulation formation_control.launch formation_type:=v_shape
```

### 2. 切换队形

```bash
# 切换到V字形
rosservice call /formation/set_formation "type: 'v_shape'"

# 切换到菱形
rosservice call /formation/set_formation "type: 'diamond'"

# 切换到一字形
rosservice call /formation/set_formation "type: 'line'"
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

## 参数配置

在config/formation_params.yaml中修改：

```yaml
formation:
  type: "v_shape"       # 队形类型
  num_drones: 3         # 无人机数量
  spacing: 5.0          # 间距（米）

pid:
  kp_xy: 1.0            # XY轴比例增益
  ki_xy: 0.1            # XY轴积分增益
  kd_xy: 0.5            # XY轴微分增益

safety:
  min_distance: 3.0     # 最小安全距离（米）
  max_distance: 50.0    # 最大编队距离（米）
```

## 常用调试命令

```bash
# 查看所有话题
rostopic list

# 查看所有无人机位置
rostopic echo /uav1/mavros/local_position/pose
rostopic echo /uav2/mavros/local_position/pose
rostopic echo /uav3/mavros/local_position/pose

# 查看编队误差
rostopic echo /formation/errors

# 查看编队状态
rostopic echo /formation/status

# 使用RQT绘制误差曲线
rqt_plot /formation/errors/x
rqt_plot /formation/errors/y
rqt_plot /formation/errors/z
```

## 常见问题

### Q: 多架无人机无法启动
A: 确保使用不同的实例ID和端口，检查端口是否冲突

### Q: 编队不稳定
A: 尝试调整PID参数，减小Kp减少振荡，增加Kd提高稳定性

### Q: 无人机碰撞
A: 检查碰撞避免算法是否启用，增加最小安全距离

## 下一步

完成多机编队测试后，进入真机部署阶段。
