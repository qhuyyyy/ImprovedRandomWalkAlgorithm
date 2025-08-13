"""
Test cases cho các thuật toán path planning
"""

import sys
import os
import unittest
import numpy as np
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from environment import Environment, Direction, CellType
from robot import Robot, RobotState
from algorithms import (
    HybridZigzagSpiral, 
    RandomWalk, 
    WallFollowing, 
    PureZigzag, 
    PureSpiral
)

class TestEnvironment(unittest.TestCase):
    """Test cases cho Environment"""
    
    def setUp(self):
        """Thiết lập trước mỗi test"""
        self.env = Environment(width=10, height=8)
        
    def test_environment_creation(self):
        """Test tạo môi trường"""
        self.assertEqual(self.env.width, 10)
        self.assertEqual(self.env.height, 8)
        self.assertEqual(self.env.grid.shape, (8, 10))
        
    def test_walls_creation(self):
        """Test tạo tường xung quanh"""
        # Kiểm tra tường trên và dưới
        self.assertTrue(np.all(self.env.grid[0, :] == CellType.OBSTACLE.value))
        self.assertTrue(np.all(self.env.grid[-1, :] == CellType.OBSTACLE.value))
        
        # Kiểm tra tường trái và phải
        self.assertTrue(np.all(self.env.grid[:, 0] == CellType.OBSTACLE.value))
        self.assertTrue(np.all(self.env.grid[:, -1] == CellType.OBSTACLE.value))
        
    def test_obstacle_placement(self):
        """Test đặt vật cản"""
        self.env.add_obstacle(5, 4)
        self.assertEqual(self.env.grid[4, 5], CellType.OBSTACLE.value)
        
    def test_coverage_calculation(self):
        """Test tính độ phủ"""
        # Ban đầu chưa có ô nào được quét
        self.assertEqual(self.env.get_coverage_percentage(), 0.0)
        
        # Đánh dấu một số ô đã quét
        self.env.mark_cleaned(1, 1)
        self.env.mark_cleaned(2, 1)
        
        # Tính độ phủ
        coverage = self.env.get_coverage_percentage()
        self.assertGreater(coverage, 0.0)
        
    def test_sensor_readings(self):
        """Test cảm biến va chạm"""
        readings = self.env.get_sensor_readings(1, 1, Direction.EAST)
        
        # Kiểm tra cấu trúc của readings
        self.assertIn('front', readings)
        self.assertIn('right', readings)
        self.assertIn('back', readings)
        self.assertIn('left', readings)
        
        # Kiểm tra kiểu dữ liệu
        for value in readings.values():
            self.assertIsInstance(value, bool)

class TestRobot(unittest.TestCase):
    """Test cases cho Robot"""
    
    def setUp(self):
        """Thiết lập trước mỗi test"""
        self.env = Environment(width=10, height=8)
        self.robot = Robot(self.env)
        
    def test_robot_initialization(self):
        """Test khởi tạo robot"""
        self.assertEqual(self.robot.x, 1)
        self.assertEqual(self.robot.y, 1)
        self.assertEqual(self.robot.direction, Direction.EAST)
        self.assertEqual(self.robot.state, RobotState.ZIGZAG)
        
    def test_robot_movement(self):
        """Test di chuyển robot"""
        initial_pos = (self.robot.x, self.robot.y)
        
        # Di chuyển tiến
        success = self.robot.move_forward()
        self.assertTrue(success)
        
        # Vị trí mới
        new_pos = (self.robot.x, self.robot.y)
        self.assertNotEqual(initial_pos, new_pos)
        
    def test_robot_turning(self):
        """Test rẽ robot"""
        initial_direction = self.robot.direction
        
        # Rẽ phải
        self.robot.turn_right()
        self.assertNotEqual(initial_direction, self.robot.direction)
        
        # Rẽ trái
        self.robot.turn_left()
        self.assertEqual(initial_direction, self.robot.direction)
        
    def test_robot_sensors(self):
        """Test cảm biến robot"""
        readings = self.robot.get_sensor_readings()
        
        # Kiểm tra cấu trúc
        self.assertIn('front', readings)
        self.assertIn('right', readings)
        self.assertIn('back', readings)
        self.assertIn('left', readings)
        
    def test_robot_stuck_detection(self):
        """Test phát hiện robot bị kẹt"""
        # Tạo môi trường với robot ở góc
        self.env.add_obstacle(2, 1)  # Chặn phía trước
        self.env.add_obstacle(1, 2)  # Chặn bên phải
        
        # Kiểm tra xem robot có bị kẹt không
        is_stuck = self.robot.is_stuck()
        self.assertTrue(is_stuck)

class TestAlgorithms(unittest.TestCase):
    """Test cases cho các thuật toán"""
    
    def setUp(self):
        """Thiết lập trước mỗi test"""
        self.env = Environment(width=8, height=6)
        
    def test_hybrid_zigzag_spiral(self):
        """Test thuật toán Hybrid Zigzag-Spiral"""
        algorithm = HybridZigzagSpiral(self.env)
        stats = algorithm.run(max_steps=100)
        
        # Kiểm tra cấu trúc stats
        self.assertIn('steps', stats)
        self.assertIn('coverage_percentage', stats)
        self.assertIn('cleaned_cells', stats)
        self.assertIn('free_cells', stats)
        self.assertIn('spiral_activations', stats)
        
        # Kiểm tra giá trị hợp lệ
        self.assertGreaterEqual(stats['steps'], 0)
        self.assertGreaterEqual(stats['coverage_percentage'], 0.0)
        self.assertLessEqual(stats['coverage_percentage'], 100.0)
        
    def test_random_walk(self):
        """Test thuật toán Random Walk"""
        algorithm = RandomWalk(self.env)
        stats = algorithm.run(max_steps=100)
        
        # Kiểm tra cấu trúc stats
        self.assertIn('steps', stats)
        self.assertIn('coverage_percentage', stats)
        self.assertIn('cleaned_cells', stats)
        self.assertIn('free_cells', stats)
        
    def test_wall_following(self):
        """Test thuật toán Wall Following"""
        algorithm = WallFollowing(self.env)
        stats = algorithm.run(max_steps=100)
        
        # Kiểm tra cấu trúc stats
        self.assertIn('steps', stats)
        self.assertIn('coverage_percentage', stats)
        self.assertIn('cleaned_cells', stats)
        self.assertIn('free_cells', stats)
        
    def test_pure_zigzag(self):
        """Test thuật toán Pure Zigzag"""
        algorithm = PureZigzag(self.env)
        stats = algorithm.run(max_steps=100)
        
        # Kiểm tra cấu trúc stats
        self.assertIn('steps', stats)
        self.assertIn('coverage_percentage', stats)
        self.assertIn('cleaned_cells', stats)
        self.assertIn('free_cells', stats)
        
    def test_pure_spiral(self):
        """Test thuật toán Pure Spiral"""
        algorithm = PureSpiral(self.env)
        stats = algorithm.run(max_steps=100)
        
        # Kiểm tra cấu trúc stats
        self.assertIn('steps', stats)
        self.assertIn('coverage_percentage', stats)
        self.assertIn('cleaned_cells', stats)
        self.assertIn('free_cells', stats)

class TestAlgorithmComparison(unittest.TestCase):
    """Test cases cho việc so sánh thuật toán"""
    
    def setUp(self):
        """Thiết lập trước mỗi test"""
        self.env = Environment(width=8, height=6)
        
    def test_algorithm_comparison(self):
        """Test so sánh các thuật toán"""
        from algorithms import compare_algorithms
        
        results = compare_algorithms(self.env, max_steps=50)
        
        # Kiểm tra cấu trúc results
        expected_algorithms = [
            'Hybrid Zigzag-Spiral',
            'Random Walk', 
            'Wall Following',
            'Pure Zigzag',
            'Pure Spiral'
        ]
        
        for alg_name in expected_algorithms:
            self.assertIn(alg_name, results)
            
        # Kiểm tra cấu trúc stats cho mỗi thuật toán
        for alg_name, stats in results.items():
            self.assertIn('steps', stats)
            self.assertIn('coverage_percentage', stats)
            self.assertIn('cleaned_cells', stats)
            self.assertIn('free_cells', stats)

class TestEdgeCases(unittest.TestCase):
    """Test cases cho các trường hợp đặc biệt"""
    
    def test_empty_room(self):
        """Test phòng trống"""
        env = Environment(width=5, height=5)
        algorithm = HybridZigzagSpiral(env)
        stats = algorithm.run(max_steps=50)
        
        # Trong phòng trống, độ phủ nên cao
        self.assertGreater(stats['coverage_percentage'], 50.0)
        
    def test_fully_blocked_room(self):
        """Test phòng bị chặn hoàn toàn"""
        env = Environment(width=5, height=5)
        
        # Chặn tất cả ô trống
        for x in range(1, 4):
            for y in range(1, 4):
                env.add_obstacle(x, y)
                
        algorithm = HybridZigzagSpiral(env)
        stats = algorithm.run(max_steps=50)
        
        # Độ phủ nên thấp
        self.assertLess(stats['coverage_percentage'], 50.0)
        
    def test_single_path_room(self):
        """Test phòng chỉ có một đường đi"""
        env = Environment(width=5, height=5)
        
        # Tạo một đường đi hẹp
        for y in range(1, 4):
            if y != 2:  # Để lại một đường đi ở giữa
                env.add_obstacle(1, y)
                env.add_obstacle(3, y)
                
        algorithm = HybridZigzagSpiral(env)
        stats = algorithm.run(max_steps=100)
        
        # Robot nên có thể di chuyển
        self.assertGreater(stats['steps'], 0)

def run_tests():
    """Chạy tất cả tests"""
    print("🧪 Bắt đầu chạy tests...")
    
    # Tạo test suite
    test_suite = unittest.TestSuite()
    
    # Thêm các test cases
    test_classes = [
        TestEnvironment,
        TestRobot,
        TestAlgorithms,
        TestAlgorithmComparison,
        TestEdgeCases
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Chạy tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # In kết quả
    print(f"\n📊 KẾT QUẢ TESTS:")
    print(f"   - Tests chạy: {result.testsRun}")
    print(f"   - Tests thành công: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"   - Tests thất bại: {len(result.failures)}")
    print(f"   - Tests có lỗi: {len(result.errors)}")
    
    if result.failures:
        print(f"\n❌ TESTS THẤT BẠI:")
        for test, traceback in result.failures:
            print(f"   - {test}: {traceback}")
            
    if result.errors:
        print(f"\n🚨 TESTS CÓ LỖI:")
        for test, traceback in result.errors:
            print(f"   - {test}: {traceback}")
    
    return result.wasSuccessful()

if __name__ == "__main__":
    success = run_tests()
    if success:
        print("\n✅ Tất cả tests đã pass!")
    else:
        print("\n❌ Có tests thất bại!")
        exit(1) 