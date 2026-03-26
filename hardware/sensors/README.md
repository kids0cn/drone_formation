# 传感器模块 (硬件扩展)

## 目标
为无人机编队系统增加各类传感器，实现更精确的吊运控制和环境感知。

## 目录结构
```
sensors/
├── docs/
│   ├── force_sensor.md         # 受力传感器
│   ├── distance_sensor.md      # 距离传感器
│   └── sensor_fusion.md        # 传感器融合
├── src/
│   ├── hx711_driver.cpp        # HX711称重传感器驱动
│   ├── ultrasonic.cpp          # 超声波传感器
│   └── sensor_node.cpp         # 传感器ROS节点
└── config/
    └── calibration.yaml        # 传感器校准参数
```

## 支持的传感器

### 1. 受力传感器 (HX711)
用于吊运系统中测量绳索拉力
- 量程: 0-10kg (约0-100N)
- 精度: 0.1g (0.001N)
- 接口: I2C

```
    HX711           ESP32
    ─────           ─────
    VCC      ────►  3.3V
    GND      ────►  GND
    DT       ────►  GPIO21 (SDA)
    SCK      ────►  GPIO22 (SCL)
```

### 2. 超声波传感器 (HC-SR04)
用于测量无人机间距离（避障）
- 测距范围: 2cm-400cm
- 精度: 0.3cm
- 接口: GPIO

```
    HC-SR04         ESP32
    ───────         ─────
    VCC      ────►  5V
    GND      ────►  GND
    Trig     ────►  GPIO5
    Echo     ────►  GPIO18
```

### 3. GPS模块 (NEO-M8N)
用于高精度定位
- 精度: 2.5m (GPS), 0.01m/s (速度)
- 接口: UART (NMEA 0183)

## ROS节点

### 受力传感器节点
```bash
# 启动传感器节点
roslaunch sensors force_sensor.launch

# 查看话题
rostopic echo /force_sensor/reading
```

### 传感器校准
```bash
# 校准受力传感器
rosservice call /force_sensor/calibrate "{offset: 0.0, scale: 1.0}"
```

## 学习内容
1. 传感器驱动开发
2. I2C/SPI通信协议
3. 传感器校准方法
4. 传感器数据融合