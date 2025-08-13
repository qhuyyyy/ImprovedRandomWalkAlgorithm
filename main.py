#!/usr/bin/env python3
"""
Script chính cho dự án Zigzag-Spiral Path Planning
Chạy tất cả các demo và tests
"""

import sys
import os
import argparse
from pathlib import Path

def setup_environment():
    """Thiết lập môi trường"""
    print("🔧 Thiết lập môi trường...")
    
    # Tạo thư mục results nếu chưa có
    os.makedirs('results', exist_ok=True)
    
    # Kiểm tra các thư viện cần thiết
    try:
        import numpy
        import matplotlib
        import seaborn
        print("✅ Tất cả thư viện đã được cài đặt")
    except ImportError as e:
        print(f"❌ Thiếu thư viện: {e}")
        print("💡 Chạy: pip install -r requirements.txt")
        return False
    
    return True

def run_tests():
    """Chạy tests"""
    print("\n" + "="*60)
    print("🧪 CHẠY TESTS")
    print("="*60)
    
    try:
        from tests.test_algorithms import run_tests
        success = run_tests()
        return success
    except Exception as e:
        print(f"❌ Lỗi khi chạy tests: {e}")
        return False

def run_simple_room_demo():
    """Chạy demo phòng đơn giản"""
    print("\n" + "="*60)
    print("🏠 DEMO: Phòng đơn giản")
    print("="*60)
    
    try:
        from examples.simple_room import main
        main()
        return True
    except Exception as e:
        print(f"❌ Lỗi khi chạy demo phòng đơn giản: {e}")
        return False

def run_l_shaped_room_demo():
    """Chạy demo phòng hình chữ L"""
    print("\n" + "="*60)
    print("🏗️ DEMO: Phòng hình chữ L")
    print("="*60)
    
    try:
        from examples.l_shaped_room import main
        main()
        return True
    except Exception as e:
        print(f"❌ Lỗi khi chạy demo phòng hình chữ L: {e}")
        return False

def run_complex_room_demo():
    """Chạy demo phòng phức tạp"""
    print("\n" + "="*60)
    print("🏗️ DEMO: Phòng phức tạp")
    print("="*60)
    
    try:
        from examples.complex_room import main
        main()
        return True
    except Exception as e:
        print(f"❌ Lỗi khi chạy demo phòng phức tạp: {e}")
        return False

def run_quick_demo():
    """Chạy demo nhanh cho demo"""
    print("\n" + "="*60)
    print("⚡ DEMO NHANH")
    print("="*60)
    
    try:
        import sys
        import os
        sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
        
        from environment import Environment
        from algorithms import ImprovedRandomWalk
        from visualization import Visualizer
        
        # Tạo môi trường đơn giản
        print("🏠 Tạo phòng đơn giản 10x8")
        env = Environment(width=10, height=8)
        
        # Thêm một vật cản
        env.add_obstacle_rectangle(3, 3, 5, 3)
        
        # Chạy thuật toán
        print("🚀 Chạy thuật toán Improved Random Walk")
        algorithm = ImprovedRandomWalk(env)
        stats = algorithm.run(max_steps=200)
        
        # In kết quả
        print(f"\n📊 KẾT QUẢ:")
        print(f"   - Bước: {stats['steps']}")
        print(f"   - Độ phủ: {stats['coverage_percentage']:.1f}%")
        print(f"   - Ô đã quét: {stats['cleaned_cells']}")
        
        # Tạo visualization
        print("\n🎨 Tạo visualization...")
        visualizer = Visualizer(env)
        
        # Vẽ trạng thái cuối
        visualizer.plot_environment(algorithm.robot.get_position(), algorithm.robot.path_history)
        
        # Tạo thư mục quick
        os.makedirs('results/quick', exist_ok=True)
        
        # Vẽ đồ thị độ phủ theo thời gian
        visualizer.plot_coverage_over_time(algorithm.robot, 'results/quick/quick_demo_coverage.png')
        
        # Tạo heatmap
        visualizer.create_heatmap(algorithm.robot, 'results/quick/quick_demo_heatmap.png')
        
        # Lưu trạng thái cuối
        visualizer.save_final_state(algorithm.robot, 'results/quick/quick_demo_final.png')
        
        print("✅ Demo nhanh hoàn thành!")
        return True
        
    except Exception as e:
        print(f"❌ Lỗi khi chạy demo nhanh: {e}")
        return False

def show_results():
    """Hiển thị kết quả đã tạo"""
    print("\n" + "="*60)
    print("📁 KẾT QUẢ ĐÃ TẠO")
    print("="*60)
    
    results_dir = Path('results')
    if not results_dir.exists():
        print("❌ Thư mục results chưa được tạo")
        return
    
    files = list(results_dir.glob('*'))
    if not files:
        print("❌ Chưa có file kết quả nào")
        return
    
    print("📄 Danh sách file kết quả:")
    for file in sorted(files):
        size = file.stat().st_size
        print(f"   - {file.name} ({size} bytes)")
    
    print(f"\n📊 Tổng cộng: {len(files)} file")

def main():
    """Hàm chính"""
    parser = argparse.ArgumentParser(
        description='Zigzag-Spiral Path Planning cho Robot Hút Bụi',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ví dụ sử dụng:
  python main.py --quick          # Demo nhanh
  python main.py --tests          # Chỉ chạy tests
  python main.py --simple         # Demo phòng đơn giản
  python main.py --all            # Chạy tất cả
        """
    )
    
    parser.add_argument('--quick', action='store_true', 
                       help='Chạy demo nhanh')
    parser.add_argument('--tests', action='store_true', 
                       help='Chỉ chạy tests')
    parser.add_argument('--simple', action='store_true', 
                       help='Demo phòng đơn giản')
    parser.add_argument('--l-shaped', action='store_true', 
                       help='Demo phòng hình chữ L')
    parser.add_argument('--complex', action='store_true', 
                       help='Demo phòng phức tạp')
    parser.add_argument('--all', action='store_true', 
                       help='Chạy tất cả demo và tests')
    parser.add_argument('--results', action='store_true', 
                       help='Hiển thị kết quả đã tạo')
    
    args = parser.parse_args()
    
    # Banner
    print("🤖 ZIGZAG-SPIRAL PATH PLANNING")
    print("📋 Robot Hút Bụi - Thuật toán lai Zigzag-Spiral")
    print("="*60)
    
    # Thiết lập môi trường
    if not setup_environment():
        return 1
    
    # Xử lý các tùy chọn
    if args.quick:
        success = run_quick_demo()
    elif args.tests:
        success = run_tests()
    elif args.simple:
        success = run_simple_room_demo()
    elif args.l_shaped:
        success = run_l_shaped_room_demo()
    elif args.complex:
        success = run_complex_room_demo()
    elif args.all:
        print("🚀 Chạy tất cả demo và tests...")
        
        # Chạy tests trước
        test_success = run_tests()
        
        # Chạy các demo
        demo1_success = run_simple_room_demo()
        demo2_success = run_l_shaped_room_demo()
        demo3_success = run_complex_room_demo()
        
        success = test_success and demo1_success and demo2_success and demo3_success
    else:
        # Mặc định chạy demo nhanh
        print("⚡ Chạy demo nhanh (mặc định)")
        print("💡 Sử dụng --help để xem các tùy chọn khác")
        success = run_quick_demo()
    
    # Hiển thị kết quả
    if args.results or args.all:
        show_results()
    
    # Kết luận
    print("\n" + "="*60)
    if success:
        print("🎉 HOÀN THÀNH THÀNH CÔNG!")
        print("📁 Kết quả được lưu trong thư mục 'results/'")
        print("📖 Xem README.md để biết thêm chi tiết")
        return 0
    else:
        print("❌ CÓ LỖI XẢY RA!")
        print("🔧 Kiểm tra lại cài đặt và thử lại")
        return 1

if __name__ == "__main__":
    exit(main()) 