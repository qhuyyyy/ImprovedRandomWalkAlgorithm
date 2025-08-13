"""
Ví dụ: Phòng hình chữ L
Demo thuật toán Hybrid Zigzag-Spiral trên phòng có vật cản hình chữ L
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from environment import Environment
from robot import Robot
from algorithms import ImprovedRandomWalk, compare_algorithms
from visualization import Visualizer

def create_l_shaped_room():
    """Tạo phòng với vật cản hình chữ L"""
    print("🏠 Tạo phòng với vật cản hình chữ L 20x15")
    
    # Tạo môi trường
    env = Environment(width=20, height=15)
    
    # Thêm vật cản hình chữ L
    env.add_l_shaped_obstacle(8, 5, 6, 8)  # Chữ L lớn
    
    # Thêm một số vật cản nhỏ
    env.add_obstacle_rectangle(3, 3, 5, 3)  # Vật cản ngang nhỏ
    env.add_obstacle_rectangle(15, 10, 17, 12)  # Vật cản góc
    
    print(f"📊 Kích thước phòng: {env.width} x {env.height}")
    print(f"🧱 Số ô vật cản: {env.width * env.height - env.get_free_cells_count() - env.get_cleaned_cells_count()}")
    
    return env

def demo_l_shaped_challenge():
    """Demo thử thách với phòng hình chữ L"""
    print("\n" + "="*60)
    print("🏗️ DEMO: Thử thách phòng hình chữ L")
    print("="*60)
    
    # Tạo môi trường
    env = create_l_shaped_room()
    
    # Tạo robot và thuật toán
    algorithm = ImprovedRandomWalk(env)
    
    # Chạy thuật toán
    stats = algorithm.run(max_steps=800)
    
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
    
    # Tạo thư mục lshaped
    import os
    os.makedirs('results/lshaped', exist_ok=True)
    
    # Vẽ trạng thái cuối
    visualizer.plot_environment(algorithm.robot.get_position(), algorithm.robot.path_history)
    
    # Vẽ đồ thị độ phủ theo thời gian
    visualizer.plot_coverage_over_time(algorithm.robot, 'results/lshaped/l_shaped_coverage.png')
    
    # Tạo heatmap
    visualizer.create_heatmap(algorithm.robot, 'results/lshaped/l_shaped_heatmap.png')
    
    # Lưu trạng thái cuối
    visualizer.save_final_state(algorithm.robot, 'results/lshaped/l_shaped_final.png')
    
    print("✅ Demo hoàn thành!")

def demo_complex_comparison():
    """Demo so sánh các thuật toán trên phòng phức tạp"""
    print("\n" + "="*60)
    print("🧪 DEMO: So sánh các thuật toán trên phòng phức tạp")
    print("="*60)
    
    # Tạo môi trường
    env = create_l_shaped_room()
    
    # So sánh các thuật toán
    results = compare_algorithms(env, max_steps=800)
    
    # Tạo biểu đồ so sánh
    print("\n📊 Tạo biểu đồ so sánh...")
    visualizer = Visualizer(env)
    visualizer.plot_coverage_comparison(results, 'results/lshaped/algorithm_comparison.png')
    
    # Vẽ trạng thái cuối của tất cả thuật toán
    print("\n🖼️ Tạo ảnh trạng thái cuối tất cả thuật toán...")
    visualizer.plot_all_algorithms_final_states(results, 'results/lshaped/all_algorithms_final_states.png')
    
    # Tạo heatmap cho tất cả thuật toán
    print("\n🔥 Tạo heatmap tất cả thuật toán...")
    visualizer.create_all_algorithms_heatmaps(results, 'results/lshaped/all_algorithms_heatmaps.png')
    
    # In bảng so sánh
    print("\n📋 BẢNG SO SÁNH CÁC THUẬT TOÁN (Phòng hình chữ L):")
    print("-" * 80)
    print(f"{'Thuật toán':<20} {'Bước':<8} {'Độ phủ (%)':<12} {'Ô đã quét':<12} {'Spiral':<8}")
    print("-" * 80)
    
    for name, stats in results.items():
        spiral_count = stats.get('spiral_activations', 0)
        print(f"{name:<20} {stats['steps']:<8} {stats['coverage_percentage']:<12.1f} "
              f"{stats['cleaned_cells']:<12} {spiral_count:<8}")
    
    print("-" * 80)
    
    # Phân tích hiệu suất
    print("\n📈 PHÂN TÍCH HIỆU SUẤT:")
    best_coverage = max(results.values(), key=lambda x: x['coverage_percentage'])
    best_efficiency = min(results.values(), key=lambda x: x['steps'])
    
    print(f"🏆 Thuật toán có độ phủ tốt nhất: {best_coverage['coverage_percentage']:.1f}%")
    print(f"⚡ Thuật toán hiệu quả nhất (ít bước nhất): {best_efficiency['steps']} bước")
    
    # So sánh Hybrid với các thuật toán khác
    hybrid_stats = results.get('Hybrid Zigzag-Spiral', {})
    if hybrid_stats:
        print(f"\n🎯 HYBRID ZIGZAG-SPIRAL vs BASELINE:")
        for name, stats in results.items():
            if name != 'Hybrid Zigzag-Spiral':
                coverage_improvement = hybrid_stats['coverage_percentage'] - stats['coverage_percentage']
                print(f"   vs {name}: +{coverage_improvement:+.1f}% độ phủ")
    
    print("✅ So sánh hoàn thành!")

def demo_spiral_activation_analysis():
    """Demo phân tích việc kích hoạt chế độ Spiral"""
    print("\n" + "="*60)
    print("🔄 DEMO: Phân tích kích hoạt chế độ Spiral")
    print("="*60)
    
    # Tạo môi trường
    env = create_l_shaped_room()
    
    # Chạy thuật toán Improved Random Walk
    algorithm = ImprovedRandomWalk(env)
    stats = algorithm.run(max_steps=800)
    
    print(f"\n📊 PHÂN TÍCH THUẬT TOÁN CỦA CHÚNG TA:")
    print(f"   - Tổng số bước: {stats['steps']}")
    print(f"   - Độ phủ: {stats['coverage_percentage']:.1f}%")
    print(f"   - Ô đã quét: {stats['cleaned_cells']}")
    
    print("✅ Phân tích hoàn thành!")

def main():
    """Hàm chính"""
    print("🤖 ZIGZAG-SPIRAL PATH PLANNING DEMO")
    print("📁 Ví dụ: Phòng hình chữ L")
    
    # Tạo thư mục results
    os.makedirs('results', exist_ok=True)
    
    # Demo 1: Thử thách phòng hình chữ L
    demo_l_shaped_challenge()
    
    # Demo 2: So sánh các thuật toán
    demo_complex_comparison()
    
    # Demo 3: Phân tích kích hoạt Spiral
    demo_spiral_activation_analysis()
    
    print("\n🎉 Tất cả demo đã hoàn thành!")
    print("📁 Kết quả được lưu trong thư mục 'results/'")

if __name__ == "__main__":
    main() 