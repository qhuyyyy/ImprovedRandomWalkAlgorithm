"""
Các thuật toán path planning khác nhau để so sánh hiệu suất
"""

import numpy as np
import random
from typing import List, Tuple, Dict, Optional
from environment import Environment, Direction, CellType
from robot import Robot, RobotState

class PathPlanningAlgorithm:
    """Lớp cơ sở cho các thuật toán path planning"""
    
    def __init__(self, environment: Environment):
        self.env = environment
        self.robot = None
        self.stats = {}
        
    def run(self, max_steps: int = 1000) -> Dict:
        """Chạy thuật toán và trả về thống kê"""
        raise NotImplementedError
        
    def get_final_stats(self) -> Dict:
        """Lấy thống kê cuối cùng"""
        if self.robot:
            return self.robot.get_statistics()
        return {}

class ImprovedRandomWalk(PathPlanningAlgorithm):
    """Thuật toán Random Walk cải tiến với memory"""
    
    def __init__(self, environment: Environment):
        super().__init__(environment)
        self.robot = Robot(environment)
        self.visited_count = {}  # Đếm số lần thăm mỗi ô
        self.last_positions = []  # Lịch sử vị trí gần đây
        
    def run(self, max_steps: int = 1000) -> Dict:
        """Chạy thuật toán Random Walk cải tiến"""
        print("🎲 Bắt đầu thuật toán Random Walk cải tiến")
        
        step_count = 0
        while step_count < max_steps:
            # Kiểm tra xem đã hoàn thành chưa
            if self.env.get_free_cells_count() == 0:
                print("✅ Hoàn thành quét phòng!")
                break
                
            # Lấy vị trí hiện tại
            current_pos = self.robot.get_position()
            
            # Cập nhật visited count
            if current_pos not in self.visited_count:
                self.visited_count[current_pos] = 0
            self.visited_count[current_pos] += 1
            
            # Thêm vào lịch sử
            self.last_positions.append(current_pos)
            if len(self.last_positions) > 10:
                self.last_positions.pop(0)
                
            # Chọn hướng thông minh
            chosen_direction = self._choose_smart_direction()
            
            if chosen_direction:
                # Xoay về hướng đã chọn
                while self.robot.direction != chosen_direction:
                    self.robot.turn_right()
                    
                # Di chuyển
                if not self.robot.move_forward():
                    print("⚠️ Không thể di chuyển theo hướng đã chọn")
            else:
                # Nếu không có hướng tốt, chọn ngẫu nhiên
                available_directions = self.robot.get_available_directions()
                if not available_directions:
                    # Nếu không có hướng nào, thử lùi
                    if not self.robot.move_backward():
                        print("⚠️ Robot bị kẹt hoàn toàn")
                        break
                else:
                    # Chọn hướng ngẫu nhiên
                    chosen_direction = random.choice(available_directions)
                    
                    # Xoay về hướng đã chọn
                    while self.robot.direction != chosen_direction:
                        self.robot.turn_right()
                        
                    # Di chuyển
                    if not self.robot.move_forward():
                        print("⚠️ Không thể di chuyển theo hướng đã chọn")
                        
            step_count += 1
            
            # In trạng thái mỗi 50 bước
            if step_count % 50 == 0:
                self.robot.print_status()
                
        print(f"🏁 Kết thúc sau {step_count} bước")
        return self.get_final_stats()
        
    def _choose_smart_direction(self) -> Optional[Direction]:
        """Chọn hướng thông minh dựa trên memory"""
        available_directions = self.robot.get_available_directions()
        if not available_directions:
            return None
            
        # Tính điểm cho mỗi hướng
        direction_scores = {}
        
        for direction in available_directions:
            new_x, new_y = self.env.get_position_in_direction(
                self.robot.x, self.robot.y, direction
            )
            new_pos = (new_x, new_y)
            
            score = 0
            
            # Ưu tiên ô chưa thăm
            if new_pos not in self.visited_count:
                score += 100
            else:
                # Ưu tiên ô ít thăm
                visit_count = self.visited_count[new_pos]
                score += max(0, 50 - visit_count * 10)
                
            # Tránh quay lại vị trí gần đây
            if new_pos in self.last_positions:
                score -= 30
                
            # Ưu tiên hướng về vùng chưa quét
            if not self.env.is_cleaned(new_x, new_y):
                score += 50
                
            direction_scores[direction] = score
            
        # Chọn hướng có điểm cao nhất
        if direction_scores:
            best_direction = max(direction_scores, key=direction_scores.get)
            if direction_scores[best_direction] > 0:
                return best_direction
                
        return None

class RandomWalk(PathPlanningAlgorithm):
    """Thuật toán Random Walk (baseline)"""
    
    def __init__(self, environment: Environment):
        super().__init__(environment)
        self.robot = Robot(environment)
        
    def run(self, max_steps: int = 1000) -> Dict:
        """Chạy thuật toán Random Walk"""
        print("🎲 Bắt đầu thuật toán Random Walk")
        
        step_count = 0
        while step_count < max_steps:
            # Kiểm tra xem đã hoàn thành chưa
            if self.env.get_free_cells_count() == 0:
                print("✅ Hoàn thành quét phòng!")
                break
                
            # Chọn hướng ngẫu nhiên
            available_directions = self.robot.get_available_directions()
            if not available_directions:
                # Nếu không có hướng nào, thử lùi
                if not self.robot.move_backward():
                    print("⚠️ Robot bị kẹt hoàn toàn")
                    break
            else:
                # Chọn hướng ngẫu nhiên
                chosen_direction = random.choice(available_directions)
                
                # Xoay về hướng đã chọn
                while self.robot.direction != chosen_direction:
                    self.robot.turn_right()
                    
                # Di chuyển
                if not self.robot.move_forward():
                    print("⚠️ Không thể di chuyển theo hướng đã chọn")
                    
            step_count += 1
            
            # In trạng thái mỗi 50 bước
            if step_count % 50 == 0:
                self.robot.print_status()
                
        print(f"🏁 Kết thúc sau {step_count} bước")
        return self.get_final_stats()

class WallFollowing(PathPlanningAlgorithm):
    """Thuật toán Wall Following (baseline)"""
    
    def __init__(self, environment: Environment):
        super().__init__(environment)
        self.robot = Robot(environment)
        
    def run(self, max_steps: int = 1000) -> Dict:
        """Chạy thuật toán Wall Following"""
        print("🧱 Bắt đầu thuật toán Wall Following")
        
        step_count = 0
        stuck_count = 0
        last_position = None
        
        while step_count < max_steps:
            # Kiểm tra xem đã hoàn thành chưa
            if self.env.get_free_cells_count() == 0:
                print("✅ Hoàn thành quét phòng!")
                break
                
            current_position = self.robot.get_position()
            
            # Kiểm tra bị kẹt
            if last_position == current_position:
                stuck_count += 1
                if stuck_count > 5:  # Giảm ngưỡng kẹt
                    print("🔄 Robot bị kẹt, thử escape...")
                    # Thử các hướng khác nhau
                    for direction in Direction:
                        if self.robot.can_move_in_direction(direction):
                            self.robot.turn_to_direction(direction)
                            if self.robot.move_forward():
                                break
                    stuck_count = 0
            else:
                stuck_count = 0
                
            last_position = current_position
            
            sensors = self.robot.get_sensor_readings()
            
            # Logic wall following cải tiến
            if not sensors['front']:
                # Có thể tiến, ưu tiên giữ tường bên phải
                if sensors['right']:
                    self.robot.move_forward()
                else:
                    # Không có tường bên phải, rẽ phải để tìm tường
                    self.robot.turn_right()
                    if not sensors['front']:
                        self.robot.move_forward()
            else:
                # Bị chặn phía trước
                if not sensors['right']:
                    # Không có tường bên phải, rẽ phải
                    self.robot.turn_right()
                else:
                    # Có tường bên phải, rẽ trái
                    self.robot.turn_left()
                    
            step_count += 1
            
            # In trạng thái mỗi 50 bước
            if step_count % 50 == 0:
                self.robot.print_status()
                
        print(f"🏁 Kết thúc sau {step_count} bước")
        return self.get_final_stats()

class PureZigzag(PathPlanningAlgorithm):
    """Thuật toán Pure Zigzag (baseline)"""
    
    def __init__(self, environment: Environment):
        super().__init__(environment)
        self.robot = Robot(environment)
        
    def run(self, max_steps: int = 1000) -> Dict:
        """Chạy thuật toán Pure Zigzag"""
        print("📐 Bắt đầu thuật toán Pure Zigzag")
        
        step_count = 0
        while step_count < max_steps:
            # Kiểm tra xem đã hoàn thành chưa
            if self.env.get_free_cells_count() == 0:
                print("✅ Hoàn thành quét phòng!")
                break
                
            sensors = self.robot.get_sensor_readings()
            
            # Logic zigzag đơn giản: tiến cho đến khi gặp vật cản, sau đó rẽ
            if not sensors['front']:
                # Có thể tiến
                self.robot.move_forward()
            else:
                # Bị chặn, rẽ phải
                self.robot.turn_right()
                if not sensors['front']:
                    self.robot.move_forward()
                    
            step_count += 1
            
            # In trạng thái mỗi 50 bước
            if step_count % 50 == 0:
                self.robot.print_status()
                
        print(f"🏁 Kết thúc sau {step_count} bước")
        return self.get_final_stats()

class PureSpiral(PathPlanningAlgorithm):
    """Thuật toán Pure Spiral (baseline)"""
    
    def __init__(self, environment: Environment):
        super().__init__(environment)
        self.robot = Robot(environment)
        
    def run(self, max_steps: int = 1000) -> Dict:
        """Chạy thuật toán Pure Spiral"""
        print("🌀 Bắt đầu thuật toán Pure Spiral")
        
        step_count = 0
        spiral_step = 0
        spiral_length = 1
        direction_count = 0
        stuck_count = 0
        last_position = None
        
        while step_count < max_steps:
            # Kiểm tra xem đã hoàn thành chưa
            if self.env.get_free_cells_count() == 0:
                print("✅ Hoàn thành quét phòng!")
                break
                
            current_position = self.robot.get_position()
            
            # Kiểm tra bị kẹt đơn giản
            if last_position == current_position:
                stuck_count += 1
                if stuck_count > 8:  # Tăng ngưỡng kẹt một chút
                    print("🔄 Robot bị kẹt, thử escape...")
                    # Thử di chuyển random để thoát
                    available_directions = self.robot.get_available_directions()
                    if available_directions:
                        import random
                        direction = random.choice(available_directions)
                        self.robot.turn_to_direction(direction)
                        self.robot.move_forward()
                    stuck_count = 0
            else:
                stuck_count = 0
                
            last_position = current_position
                
            # Logic spiral thuần: di chuyển theo hình vuông đồng tâm
            if spiral_step < spiral_length:
                # Di chuyển theo hướng hiện tại
                if self.robot.move_forward():
                    spiral_step += 1
                else:
                    # Gặp vật cản, thay đổi hướng
                    self.robot.turn_right()
                    spiral_step = 0
                    direction_count += 1
            else:
                # Hoàn thành một cạnh của spiral
                self.robot.turn_right()
                spiral_step = 0
                direction_count += 1
                
                # Tăng độ dài spiral sau mỗi 2 cạnh
                if direction_count % 2 == 0:
                    spiral_length += 1
                    
            step_count += 1
            
            # In trạng thái mỗi 50 bước
            if step_count % 50 == 0:
                self.robot.print_status()
                
        print(f"🏁 Kết thúc sau {step_count} bước")
        return self.get_final_stats()

def compare_algorithms(environment: Environment, max_steps: int = 1000) -> Dict:
    """
    So sánh hiệu suất các thuật toán khác nhau
    
    Returns:
        Dict: Thống kê so sánh các thuật toán
    """
    algorithms = {
        'IRandomWalk': ImprovedRandomWalk,
        'Random Walk': RandomWalk,
        'Wall Following': WallFollowing,
        'Zigzag': PureZigzag,
        'Spiral': PureSpiral
    }
    
    results = {}
    
    for name, algorithm_class in algorithms.items():
        print(f"\n{'='*50}")
        print(f"🧪 Testing: {name}")
        print(f"{'='*50}")
        
        # Tạo môi trường mới cho mỗi thuật toán
        env_copy = Environment(environment.width, environment.height)
        env_copy.grid = environment.grid.copy()
        
        # Chạy thuật toán
        algorithm = algorithm_class(env_copy)
        stats = algorithm.run(max_steps)
        
        # Lưu kết quả với path history
        results[name] = {
            'steps': stats['steps'],
            'coverage_percentage': stats['coverage_percentage'],
            'cleaned_cells': stats['cleaned_cells'],
            'remaining_cells': stats['free_cells'],
            'spiral_activations': stats.get('spiral_activations', 0),
            'backtrack_count': stats.get('backtrack_count', 0),
            'path_history': algorithm.robot.path_history  # Lưu path history
        }
        
        print(f"📊 Kết quả {name}:")
        print(f"   - Bước: {stats['steps']}")
        print(f"   - Độ phủ: {stats['coverage_percentage']:.1f}%")
        print(f"   - Ô đã quét: {stats['cleaned_cells']}")
        print(f"   - Ô còn lại: {stats['free_cells']}")
        if 'spiral_activations' in stats:
            print(f"   - Lần kích hoạt Spiral: {stats['spiral_activations']}")
        if 'backtrack_count' in stats:
            print(f"   - Lần Backtrack: {stats['backtrack_count']}")
            
    return results 