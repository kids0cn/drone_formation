#!/bin/bash
# 批量测试脚本
# 用于自动运行多组不同参数的测试

echo "=========================================="
echo "PX4编队飞行系统 - 批量测试脚本"
echo "=========================================="

# 测试配置
TEST_CONFIGS=(
    "test1_default:1.0:0.1:0.5:-5.0:5.0:60"
    "test2_high_kp:2.0:0.1:0.5:-5.0:5.0:60"
    "test3_high_kd:1.0:0.1:1.0:-5.0:5.0:60"
    "test4_large_offset:1.0:0.1:0.5:-10.0:10.0:60"
    "test5_small_offset:1.0:0.1:0.5:-3.0:3.0:60"
)

# 创建结果目录
RESULTS_DIR="test_results_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$RESULTS_DIR"

echo "结果将保存到: $RESULTS_DIR"
echo ""

# 运行测试
for i in "${!TEST_CONFIGS[@]}"; do
    IFS=':' read -r name kp ki kd offset_x offset_y duration <<< "${TEST_CONFIGS[$i]}"
    
    echo "=========================================="
    echo "测试 $((i+1))/${#TEST_CONFIGS[@]}: $name"
    echo "=========================================="
    echo "  Kp_xy: $kp"
    echo "  Ki_xy: $ki"
    echo "  Kd_xy: $kd"
    echo "  Offset: ($offset_x, $offset_y)"
    echo "  Duration: ${duration}s"
    echo ""
    
    # 运行测试
    roslaunch drone_formation test_with_different_params.launch \
        kp_xy:=$kp \
        ki_xy:=$ki \
        kd_xy:=$kd \
        offset_x:=$offset_x \
        offset_y:=$offset_y \
        test_duration:=$duration \
        test_name:=$name \
        gui:=false \
        > "$RESULTS_DIR/${name}.log" 2>&1
    
    # 检查结果
    if [ $? -eq 0 ]; then
        echo "✓ 测试完成: $name"
    else
        echo "✗ 测试失败: $name"
    fi
    
    echo ""
    
    # 等待一段时间再进行下一组测试
    if [ $i -lt $((${#TEST_CONFIGS[@]}-1)) ]; then
        echo "等待10秒后进行下一组测试..."
        sleep 10
    fi
done

echo "=========================================="
echo "所有测试完成"
echo "=========================================="
echo "结果保存在: $RESULTS_DIR"
echo ""
echo "分析结果:"
echo "  python ros/scripts/analyze_formation_data.py $RESULTS_DIR/test1_default/formation_data_*.csv"
echo "  python ros/scripts/compare_formation_data.py $RESULTS_DIR/*/formation_data_*.csv"
