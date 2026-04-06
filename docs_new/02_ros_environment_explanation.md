# 2. ROS环境选择说明

## 2.1 为什么使用Ubuntu 20.04 + ROS1？

### 版本选择原因

#### Ubuntu 20.04 (LTS)
- **稳定性**：LTS版本，长期支持，稳定性好
- **兼容性**：PX4和MAVROS对20.04支持最成熟
- **社区支持**：文档丰富，问题容易找到解决方案
- **硬件驱动**：各种硬件驱动支持完善

#### ROS1 (Noetic)
- **成熟度**：ROS1发展多年，非常稳定
- **文档丰富**：教程、示例、社区支持完善
- **PX4支持**：MAVROS对ROS1支持最稳定
- **学习曲线**：相对简单，容易上手

## 2.2 ROS环境的作用

**重要说明**：ROS环境主要用于**仿真测试**，不是必须的！

```
┌─────────────────────────────────────────────────────────────┐
│                      开发测试阶段                            │
│                                                             │
│  ┌─────────────┐      ┌─────────────┐      ┌─────────────┐ │
│  │   ROS仿真   │  →   │  算法验证   │  →   │  参数调优   │ │
│  │   (Gazebo)  │      │  (无风险)   │      │  (快速迭代) │ │
│  └─────────────┘      └─────────────┘      └─────────────┘ │
│                                                             │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                      实际飞行阶段                            │
│                                                             │
│  ┌─────────────┐      ┌─────────────┐      ┌─────────────┐ │
│  │  ESP32通信  │  →   │  PX4控制   │  →   │  无人机飞行 │ │
│  │  (直接通信) │      │  (OFFBOARD) │      │  (无需ROS)  │ │
│  └─────────────┘      └─────────────┘      └─────────────┘ │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

**关键点**：
- **仿真阶段**：使用ROS + Gazebo进行算法验证
- **实机阶段**：ESP32直接与PX4通信，**不需要ROS**
- **ROS只是开发工具**：用于仿真、调试、可视化

## 2.3 推荐方案

### 本项目采用的方案
- **系统**：Ubuntu 20.04
- **ROS**：ROS1 Noetic
- **Gazebo**：Gazebo 11 (Classic)
- **优点**：稳定、文档丰富、容易上手
- **适用**：学习、原型开发、小规模应用

## 2.4 不使用ROS的方案

如果你不想使用ROS，也可以直接使用Python进行仿真：

```python
# 简单的Python仿真（无需ROS）
import numpy as np
import matplotlib.pyplot as plt

class SimpleSimulator:
    """简单的无人机仿真器"""
    
    def __init__(self):
        self.master_pos = np.array([0.0, 0.0, 0.0])
        self.slave_pos = np.array([-5.0, 5.0, 0.0])
        self.formation_offset = np.array([-5.0, 5.0, 0.0])
    
    def update(self, dt):
        # 更新主机位置
        self.master_pos += np.array([1.0, 0.0, 0.0]) * dt
        
        # 计算目标位置
        target_pos = self.master_pos + self.formation_offset
        
        # 简单的P控制
        error = target_pos - self.slave_pos
        velocity = error * 1.0  # Kp = 1.0
        
        # 更新从机位置
        self.slave_pos += velocity * dt
        
        return self.master_pos, self.slave_pos

# 运行仿真
sim = SimpleSimulator()
for i in range(100):
    master, slave = sim.update(0.1)
    print(f"Step {i}: Master={master}, Slave={slave}")
```

**优点**：
- 无需安装ROS
- 简单易懂
- 快速验证算法

**缺点**：
- 功能有限
- 无法模拟真实物理环境
- 可视化能力弱

## 2.5 总结

**本项目采用的方案**：
- **系统**：Ubuntu 20.04
- **ROS**：ROS1 Noetic
- **Gazebo**：Gazebo 11 (Classic)
- **优点**：稳定、易用、文档丰富
- **适用**：学习、原型开发、小规模应用

**建议**：
- **新手**：使用本项目推荐的方案（Ubuntu 20.04 + ROS1 Noetic + Gazebo 11）
- **快速验证**：使用Python仿真（无需ROS）

## 2.6 参考资料

- [PX4 ROS1文档](https://docs.px4.io/master/en/ros/)
- [MAVROS文档](http://wiki.ros.org/mavros)
