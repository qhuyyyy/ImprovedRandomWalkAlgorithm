"""
Ví dụ: Phòng phức tạp
Demo thuật toán Hybrid Zigzag-Spiral trên phòng có nhiều góc hẹp và vật cản
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from environment import Environment
from robot import Robot
from algorithms import ImprovedRandomWalk, compare_algorithms
from visualization import Visualizer

def create_complex_room():
    """Tạo phòng phức tạp với nhiều góc hẹp"""
    print("🏠 Tạo phòng phức tạp 25x20 với nhiều góc hẹp")
    
    # Tạo môi trường
    env = Environment(width=25, height=20)
    
    # Thêm các vật cản phức tạp
    # Hình chữ L lớn
    env.add_l_shaped_obstacle(10, 8, 8, 10)
    
    # Hình chữ T
    env.add_obstacle_rectangle(5, 5, 15, 5)  # Thanh ngang
    env.add_obstacle_rectangle(9, 5, 11, 12)  # Thanh dọc
    
    # Các góc hẹp
    env.add_obstacle_rectangle(2, 2, 4, 2)
    env.add_obstacle_rectangle(2, 2, 2, 4)
    
    env.add_obstacle_rectangle(20, 15, 22, 15)
    env.add_obstacle_rectangle(22, 15, 22, 17)
    
    # Các vật cản nhỏ tạo góc hẹp
    env.add_obstacle_rectangle(18, 3, 20, 3)
    env.add_obstacle_rectangle(18, 3, 18, 5)
    
    env.add_obstacle_rectangle(3, 16, 5, 16)
    env.add_obstacle_rectangle(3, 16, 3, 18)
    
    # Vật cản ở giữa
    env.add_obstacle_rectangle(12, 12, 14, 14)
    
    print(f"📊 Kích thước phòng: {env.width} x {env.height}")
    print(f"🧱 Số ô vật cản: {env.width * env.height - env.get_free_cells_count() - env.get_cleaned_cells_count()}")
    
    return env

def demo_complex_challenge():
    """Demo thử thách với phòng phức tạp"""
    print("\n" + "="*60)
    print("🏗️ DEMO: Thử thách phòng phức tạp")
    print("="*60)
    
    # Tạo môi trường
    env = create_complex_room()
    
    # Tạo robot và thuật toán
    algorithm = ImprovedRandomWalk(env)
    
    # Chạy thuật toán
    stats = algorithm.run(max_steps=1200)
    
    # In kết quả
    print("\n📊 KẾT QUẢ CUỐI CÙNG:")
    print(f"   - Tổng số bước: {stats['steps']}")
    print(f"   - Độ phủ: {stats['coverage_percentage']:.1f}%")
    print(f"   - Ô đã quét: {stats['cleaned_cells']}")
    print(f"   - Ô còn lại: {stats['free_cells']}")
    print(f"   - Ô đã quét: {stats['cleaned_cells']}")
    
    # Tạo visualization
    print("\n🎨 Tạo visualization...")
    visualizer = Visualizer(env)
    
    # Tạo thư mục complex
    import os
    os.makedirs('results/complex', exist_ok=True)
    
    # Vẽ trạng thái cuối
    visualizer.plot_environment(algorithm.robot.get_position(), algorithm.robot.path_history)
    
    # Vẽ đồ thị độ phủ theo thời gian
    visualizer.plot_coverage_over_time(algorithm.robot, 'results/complex/complex_room_coverage.png')
    
    # Tạo heatmap
    visualizer.create_heatmap(algorithm.robot, 'results/complex/complex_room_heatmap.png')
    
    # Lưu trạng thái cuối
    visualizer.save_final_state(algorithm.robot, 'results/complex/complex_room_final.png')
    
    print("✅ Demo hoàn thành!")

def demo_algorithm_robustness():
    """Demo tính robust của các thuật toán"""
    print("\n" + "="*60)
    print("🛡️ DEMO: Kiểm tra tính robust của các thuật toán")
    print("="*60)
    
    # Tạo môi trường
    env = create_complex_room()
    
    # So sánh các thuật toán
    results = compare_algorithms(env, max_steps=1200)
    
    # Tạo biểu đồ so sánh
    print("\n📊 Tạo biểu đồ so sánh...")
    visualizer = Visualizer(env)
    visualizer.plot_coverage_comparison(results, 'results/complex/algorithm_comparison.png')
    
    # Vẽ trạng thái cuối của tất cả thuật toán
    print("\n🖼️ Tạo ảnh trạng thái cuối tất cả thuật toán...")
    visualizer.plot_all_algorithms_final_states(results, 'results/complex/all_algorithms_final_states.png')
    
    # Tạo heatmap cho tất cả thuật toán
    print("\n🔥 Tạo heatmap tất cả thuật toán...")
    visualizer.create_all_algorithms_heatmaps(results, 'results/complex/all_algorithms_heatmaps.png')
    
    # In bảng so sánh
    print("\n📋 BẢNG SO SÁNH CÁC THUẬT TOÁN (Phòng phức tạp):")
    print("-" * 80)
    print(f"{'Thuật toán':<20} {'Bước':<8} {'Độ phủ (%)':<12} {'Ô đã quét':<12} {'Spiral':<8}")
    print("-" * 80)
    
    for name, stats in results.items():
        spiral_count = stats.get('spiral_activations', 0)
        print(f"{name:<20} {stats['steps']:<8} {stats['coverage_percentage']:<12.1f} "
              f"{stats['cleaned_cells']:<12} {spiral_count:<8}")
    
    print("-" * 80)
    
    # Phân tích robust
    print("\n🛡️ PHÂN TÍCH TÍNH ROBUST:")
    
    # Thuật toán có độ phủ cao nhất
    best_coverage = max(results.values(), key=lambda x: x['coverage_percentage'])
    best_coverage_name = [k for k, v in results.items() if v == best_coverage][0]
    
    # Thuật toán có ít bước nhất
    most_efficient = min(results.values(), key=lambda x: x['steps'])
    most_efficient_name = [k for k, v in results.items() if v == most_efficient][0]
    
    print(f"🏆 Thuật toán robust nhất (độ phủ cao): {best_coverage_name}")
    print(f"⚡ Thuật toán hiệu quả nhất: {most_efficient_name}")
    
    # So sánh với baseline
    hybrid_stats = results.get('Hybrid Zigzag-Spiral', {})
    if hybrid_stats:
        print(f"\n🎯 HYBRID ZIGZAG-SPIRAL vs BASELINE:")
        for name, stats in results.items():
            if name != 'Hybrid Zigzag-Spiral':
                coverage_improvement = hybrid_stats['coverage_percentage'] - stats['coverage_percentage']
                efficiency_improvement = stats['steps'] - hybrid_stats['steps']
                print(f"   vs {name}: +{coverage_improvement:+.1f}% độ phủ, {efficiency_improvement:+d} bước")
    
    print("✅ Phân tích robust hoàn thành!")

def demo_performance_analysis():
    """Demo phân tích hiệu suất chi tiết"""
    print("\n" + "="*60)
    print("📈 DEMO: Phân tích hiệu suất chi tiết")
    print("="*60)
    
    # Tạo môi trường
    env = create_complex_room()
    
    # Chạy thuật toán Improved Random Walk
    algorithm = ImprovedRandomWalk(env)
    stats = algorithm.run(max_steps=1200)
    
    print(f"\n📊 PHÂN TÍCH HIỆU SUẤT CHI TIẾT:")
    print(f"   - Tổng số bước: {stats['steps']}")
    print(f"   - Độ phủ cuối cùng: {stats['coverage_percentage']:.1f}%")
    print(f"   - Số ô đã quét: {stats['cleaned_cells']}")
    print(f"   - Số ô còn lại: {stats['free_cells']}")
    print(f"   - Lần kích hoạt Spiral: {stats['spiral_activations']}")
    
    # Tính hiệu suất
    total_cells = stats['cleaned_cells'] + stats['free_cells']
    if total_cells > 0:
        efficiency = stats['cleaned_cells'] / stats['steps']
        print(f"   - Hiệu suất (ô/bước): {efficiency:.3f}")
    
    # Phân tích chế độ Spiral
    if stats['spiral_activations'] > 0:
        spiral_ratio = stats['spiral_activations'] / stats['steps'] * 100
        print(f"   - Tỷ lệ sử dụng Spiral: {spiral_ratio:.1f}%")
        
        # Ước tính thời gian tiết kiệm
        estimated_time_saved = stats['spiral_activations'] * 10  # Giả sử mỗi lần spiral tiết kiệm 10 bước
        print(f"   - Ước tính thời gian tiết kiệm: {estimated_time_saved} bước")
    
    print("✅ Phân tích hiệu suất hoàn thành!")

def demo_visualization_advanced():
    """Demo visualization nâng cao"""
    print("\n" + "="*60)
    print("🎨 DEMO: Visualization nâng cao")
    print("="*60)
    
    # Tạo môi trường
    env = create_complex_room()
    
    # Chạy thuật toán
    algorithm = ImprovedRandomWalk(env)
    stats = algorithm.run(max_steps=1200)
    
    # Tạo visualization
    visualizer = Visualizer(env)
    
    # Tạo animation (nếu có thể)
    try:
        print("🎬 Tạo animation...")
        visualizer.create_animation(algorithm.robot, 'results/complex_room_animation.gif')
    except Exception as e:
        print(f"⚠️ Không thể tạo animation: {e}")
    
    # Tạo heatmap chi tiết
    print("🔥 Tạo heatmap chi tiết...")
    visualizer.create_heatmap(algorithm.robot, 'results/complex_room_heatmap_detailed.png')
    
    # Vẽ đồ thị độ phủ
    print("📈 Vẽ đồ thị độ phủ...")
    visualizer.plot_coverage_over_time(algorithm.robot, 'results/complex_room_coverage_detailed.png')
    
    print("✅ Visualization nâng cao hoàn thành!")

def main():
    """Hàm chính"""
    print("🤖 ZIGZAG-SPIRAL PATH PLANNING DEMO")
    print("📁 Ví dụ: Phòng phức tạp")
    
    # Tạo thư mục results
    os.makedirs('results', exist_ok=True)
    
    # Demo 1: Thử thách phòng phức tạp
    demo_complex_challenge()
    
    # Demo 2: Kiểm tra tính robust
    demo_algorithm_robustness()
    
    # Demo 3: Phân tích hiệu suất chi tiết
    demo_performance_analysis()
    
    # Demo 4: Visualization nâng cao
    demo_visualization_advanced()
    
    print("\n🎉 Tất cả demo đã hoàn thành!")
    print("📁 Kết quả được lưu trong thư mục 'results/'")

if __name__ == "__main__":
    main() 