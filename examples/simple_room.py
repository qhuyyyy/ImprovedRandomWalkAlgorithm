"""
Ví dụ: Phòng đơn giản
Demo thuật toán Hybrid Zigzag-Spiral trên phòng hình chữ nhật đơn giản
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from environment import Environment
from robot import Robot
from algorithms import ImprovedRandomWalk, compare_algorithms
from visualization import Visualizer

def create_simple_room():
    """Tạo phòng đơn giản hình chữ nhật"""
    print("🏠 Tạo phòng đơn giản 15x10")
    
    # Tạo môi trường
    env = Environment(width=15, height=10)
    
    # Thêm một vài vật cản đơn giản
    env.add_obstacle_rectangle(5, 3, 7, 3)  # Vật cản ngang
    env.add_obstacle_rectangle(10, 6, 10, 8)  # Vật cản dọc
    
    print(f"📊 Kích thước phòng: {env.width} x {env.height}")
    print(f"🧱 Số ô vật cản: {env.width * env.height - env.get_free_cells_count() - env.get_cleaned_cells_count()}")
    
    return env

def demo_single_algorithm():
    """Demo một thuật toán duy nhất"""
    print("\n" + "="*60)
    print("🚀 DEMO: Improved Random Walk Algorithm")
    print("="*60)
    
    # Tạo môi trường
    env = create_simple_room()
    
    # Tạo robot và thuật toán
    algorithm = ImprovedRandomWalk(env)
    
    # Chạy thuật toán
    stats = algorithm.run(max_steps=500)
    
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
    
    # Tạo thư mục simple
    import os
    os.makedirs('results/simple', exist_ok=True)
    
    # Vẽ trạng thái cuối
    visualizer.plot_environment(algorithm.robot.get_position(), algorithm.robot.path_history)
    
    # Vẽ đồ thị độ phủ theo thời gian
    visualizer.plot_coverage_over_time(algorithm.robot, 'results/simple/simple_room_coverage.png')
    
    # Tạo heatmap
    visualizer.create_heatmap(algorithm.robot, 'results/simple/simple_room_heatmap.png')
    
    # Lưu trạng thái cuối
    visualizer.save_final_state(algorithm.robot, 'results/simple/simple_room_final.png')
    
    print("✅ Demo hoàn thành!")

def demo_algorithm_comparison():
    """Demo so sánh các thuật toán"""
    print("\n" + "="*60)
    print("🧪 DEMO: So sánh các thuật toán")
    print("="*60)
    
    # Tạo môi trường
    env = create_simple_room()
    
    # So sánh các thuật toán
    results = compare_algorithms(env, max_steps=500)
    
    # Tạo biểu đồ so sánh
    print("\n📊 Tạo biểu đồ so sánh...")
    visualizer = Visualizer(env)
    visualizer.plot_coverage_comparison(results, 'results/simple/algorithm_comparison.png')
    
    # Vẽ trạng thái cuối của tất cả thuật toán
    print("\n🖼️ Tạo ảnh trạng thái cuối tất cả thuật toán...")
    visualizer.plot_all_algorithms_final_states(results, 'results/simple/all_algorithms_final_states.png')
    
    # Tạo heatmap cho tất cả thuật toán
    print("\n🔥 Tạo heatmap tất cả thuật toán...")
    visualizer.create_all_algorithms_heatmaps(results, 'results/simple/all_algorithms_heatmaps.png')
    
    # In bảng so sánh
    print("\n📋 BẢNG SO SÁNH CÁC THUẬT TOÁN:")
    print("-" * 80)
    print(f"{'Thuật toán':<20} {'Bước':<8} {'Độ phủ (%)':<12} {'Ô đã quét':<12} {'Spiral':<8}")
    print("-" * 80)
    
    for name, stats in results.items():
        spiral_count = stats.get('spiral_activations', 0)
        print(f"{name:<20} {stats['steps']:<8} {stats['coverage_percentage']:<12.1f} "
              f"{stats['cleaned_cells']:<12} {spiral_count:<8}")
    
    print("-" * 80)
    print("✅ So sánh hoàn thành!")

def main():
    """Hàm chính"""
    print("🤖 ZIGZAG-SPIRAL PATH PLANNING DEMO")
    print("📁 Ví dụ: Phòng đơn giản")
    
    # Tạo thư mục results
    os.makedirs('results', exist_ok=True)
    
    # Demo 1: Thuật toán đơn lẻ
    demo_single_algorithm()
    
    # Demo 2: So sánh các thuật toán
    demo_algorithm_comparison()
    
    print("\n🎉 Tất cả demo đã hoàn thành!")
    print("📁 Kết quả được lưu trong thư mục 'results/'")

if __name__ == "__main__":
    main() 