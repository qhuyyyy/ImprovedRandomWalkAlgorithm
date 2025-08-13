"""
Lớp Robot với các cảm biến và logic di chuyển
"""

import numpy as np
from typing import Tuple, List, Optional
from enum import Enum
from environment import Environment, Direction, CellType

class RobotState(Enum):
    """Trạng thái của robot"""
    ZIGZAG = "zigzag"
    SPIRAL = "spiral"
    BACKTRACK = "backtrack"
    FINISHED = "finished"

class Robot:
    """Lớp Robot với các cảm biến và thuật toán di chuyển"""
    
    def __init__(self, environment: Environment, start_pos: Tuple[int, int] = (1, 1)):
        """
        Khởi tạo robot
        
        Args:
            environment: Môi trường robot hoạt động
            start_pos: Vị trí bắt đầu (x, y)
        """
        self.env = environment
        self.x, self.y = start_pos
        self.direction = Direction.EAST
        self.state = RobotState.ZIGZAG
        
        # Thống kê
        self.steps = 0
        self.stuck_count = 0
        self.spiral_activations = 0
        self.backtrack_count = 0
        
        # Lịch sử di chuyển
        self.path_history = [(self.x, self.y)]
        
        # Memory cho backtracking
        self.visited_stack = []
        self.dead_ends = set()
        
        # Biến cho chế độ spiral
        self.spiral_step = 0
        self.spiral_direction = 1  # 1: clockwise, -1: counter-clockwise
        self.spiral_radius = 1
        
        # Biến cho zigzag cải tiến
        self.zigzag_direction = 1  # 1: right, -1: left
        self.consecutive_failures = 0
        
        # Đánh dấu vị trí bắt đầu đã quét
        self.env.mark_cleaned(self.x, self.y)
        
    def get_position(self) -> Tuple[int, int]:
        """Lấy vị trí hiện tại"""
        return (self.x, self.y)
        
    def get_next_position(self) -> Tuple[int, int]:
        """Lấy vị trí tiếp theo nếu di chuyển theo hướng hiện tại"""
        # Direction.value trả về số nguyên (0,1,2,3), cần chuyển thành vector
        direction_vectors = [(0, -1), (1, 0), (0, 1), (-1, 0)]  # NORTH, EAST, SOUTH, WEST
        dx, dy = direction_vectors[self.direction.value]
        return (self.x + dx, self.y + dy)
        
    def get_direction(self) -> Direction:
        """Lấy hướng hiện tại"""
        return self.direction
        
    def get_sensor_readings(self) -> dict:
        """Lấy thông tin cảm biến"""
        return self.env.get_sensor_readings(self.x, self.y, self.direction)
        
    def is_stuck(self) -> bool:
        """Kiểm tra robot có bị kẹt không"""
        return self.env.is_stuck(self.x, self.y, self.direction)
        
    def turn_right(self):
        """Rẽ phải 90 độ"""
        self.direction = Direction((self.direction.value + 1) % 4)
        
    def turn_left(self):
        """Rẽ trái 90 độ"""
        self.direction = Direction((self.direction.value + 3) % 4)
        
    def turn_around(self):
        """Quay 180 độ"""
        self.direction = Direction((self.direction.value + 2) % 4)
        
    def turn_to_direction(self, target_direction: Direction):
        """Quay về hướng mục tiêu"""
        while self.direction != target_direction:
            self.turn_right()
        
    def move_forward(self) -> bool:
        """
        Di chuyển tiến về phía trước
        
        Returns:
            bool: True nếu di chuyển thành công, False nếu gặp vật cản
        """
        new_x, new_y = self.env.get_position_in_direction(self.x, self.y, self.direction)
        
        if self.env.is_valid_position(new_x, new_y):
            # Lưu vị trí hiện tại vào stack cho backtracking
            if self.state == RobotState.ZIGZAG:
                self.visited_stack.append((self.x, self.y, self.direction))
            
            self.x, self.y = new_x, new_y
            self.env.mark_cleaned(self.x, self.y)
            self.path_history.append((self.x, self.y))
            self.steps += 1
            self.consecutive_failures = 0  # Reset failure counter
            return True
        return False
        
    def move_backward(self) -> bool:
        """
        Di chuyển lùi
        
        Returns:
            bool: True nếu di chuyển thành công, False nếu gặp vật cản
        """
        back_direction = Direction((self.direction.value + 2) % 4)
        new_x, new_y = self.env.get_position_in_direction(self.x, self.y, back_direction)
        
        if self.env.is_valid_position(new_x, new_y):
            self.x, self.y = new_x, new_y
            self.env.mark_cleaned(self.x, self.y)
            self.path_history.append((self.x, self.y))
            self.steps += 1
            return True
        return False
        
    def can_move_in_direction(self, direction: Direction) -> bool:
        """Kiểm tra có thể di chuyển theo hướng không"""
        new_x, new_y = self.env.get_position_in_direction(self.x, self.y, direction)
        return self.env.is_valid_position(new_x, new_y)
        
    def get_available_directions(self) -> List[Direction]:
        """Lấy danh sách các hướng có thể di chuyển"""
        available = []
        for direction in Direction:
            if self.can_move_in_direction(direction):
                available.append(direction)
        return available
        
    def switch_to_spiral_mode(self):
        """Chuyển sang chế độ spiral"""
        self.state = RobotState.SPIRAL
        self.spiral_step = 0
        self.spiral_radius = 1
        self.spiral_activations += 1
        print(f"🔄 Chuyển sang chế độ Spiral (lần {self.spiral_activations})")
        
    def switch_to_zigzag_mode(self):
        """Chuyển về chế độ zigzag"""
        self.state = RobotState.ZIGZAG
        self.consecutive_failures = 0
        print("📐 Chuyển về chế độ Zigzag")
        
    def switch_to_backtrack_mode(self):
        """Chuyển sang chế độ backtrack"""
        self.state = RobotState.BACKTRACK
        self.backtrack_count += 1
        print(f"🔙 Chuyển sang chế độ Backtrack (lần {self.backtrack_count})")
        
    def find_uncleaned_area(self) -> Optional[Tuple[int, int]]:
        """Tìm vùng chưa quét gần nhất"""
        # Tìm trong bán kính 5 ô
        for radius in range(1, 6):
            for dx in range(-radius, radius + 1):
                for dy in range(-radius, radius + 1):
                    check_x, check_y = self.x + dx, self.y + dy
                    if (self.env.is_valid_position(check_x, check_y) and 
                        not self.env.is_cleaned(check_x, check_y)):
                        return (check_x, check_y)
        return None
        
    def execute_improved_zigzag_step(self) -> bool:
        """
        Thực hiện một bước trong chế độ zigzag cải tiến
        
        Returns:
            bool: True nếu di chuyển thành công, False nếu bị kẹt
        """
        sensors = self.get_sensor_readings()
        
        # Kiểm tra xem có vùng chưa quét gần đó không
        uncleaned = self.find_uncleaned_area()
        if uncleaned:
            # Nếu có vùng chưa quét, ưu tiên di chuyển về đó
            target_x, target_y = uncleaned
            dx, dy = target_x - self.x, target_y - self.y
            
            # Xác định hướng ưu tiên
            if abs(dx) > abs(dy):
                # Ưu tiên di chuyển theo trục x
                if dx > 0 and not sensors['right']:
                    self.turn_right()
                    return self.move_forward()
                elif dx < 0 and not sensors['left']:
                    self.turn_left()
                    return self.move_forward()
            else:
                # Ưu tiên di chuyển theo trục y
                if dy > 0 and not sensors['front']:
                    return self.move_forward()
                elif dy < 0 and not sensors['back']:
                    self.turn_around()
                    return self.move_forward()
        
        # Logic zigzag cải tiến với ưu tiên thông minh
        available_moves = []
        
        # Kiểm tra các hướng có thể di chuyển
        if not sensors['front']:
            available_moves.append(('front', 0))
        if not sensors['right']:
            available_moves.append(('right', 1))
        if not sensors['left']:
            available_moves.append(('left', -1))
        if not sensors['back']:
            available_moves.append(('back', 2))
            
        if not available_moves:
            # Bị kẹt hoàn toàn
            self.consecutive_failures += 1
            if self.consecutive_failures >= 3:
                self.switch_to_spiral_mode()
            return False
            
        # Chọn hướng di chuyển thông minh
        if len(available_moves) == 1:
            # Chỉ có một hướng
            direction, turns = available_moves[0]
        else:
            # Có nhiều hướng, ưu tiên theo thứ tự
            if any(move[0] == 'front' for move in available_moves):
                direction, turns = 'front', 0
            elif any(move[0] == 'right' for move in available_moves):
                direction, turns = 'right', 1
            elif any(move[0] == 'left' for move in available_moves):
                direction, turns = 'left', -1
            else:
                direction, turns = 'back', 2
                
        # Thực hiện xoay và di chuyển
        if turns == 1:
            self.turn_right()
        elif turns == -1:
            self.turn_left()
        elif turns == 2:
            self.turn_around()
            
        return self.move_forward()
        
    def execute_improved_spiral_step(self) -> bool:
        """
        Thực hiện một bước trong chế độ spiral cải tiến
        
        Returns:
            bool: True nếu di chuyển thành công, False nếu cần chuyển mode
        """
        # Spiral cải tiến: tìm đường thoát thông minh
        sensors = self.get_sensor_readings()
        
        # Kiểm tra xem có thể thoát không
        if not sensors['front']:
            # Có thể tiến, thử thoát spiral
            if self.move_forward():
                # Kiểm tra xem có vùng chưa quét gần đó không
                if self.find_uncleaned_area():
                    self.switch_to_zigzag_mode()
                return True
                
        # Nếu không thể thoát, thực hiện spiral
        spiral_moves = [
            (Direction.EAST, 1),
            (Direction.SOUTH, 1),
            (Direction.WEST, 2),
            (Direction.NORTH, 2),
            (Direction.EAST, 3),
            (Direction.SOUTH, 3),
        ]
        
        if self.spiral_step >= len(spiral_moves):
            # Hoàn thành một chu kỳ spiral
            self.spiral_step = 0
            self.spiral_radius += 1
            
            # Nếu spiral quá lớn, thử backtrack
            if self.spiral_radius > 5:
                self.switch_to_backtrack_mode()
                return False
                
        direction, steps = spiral_moves[self.spiral_step]
        
        # Xoay về hướng cần thiết
        while self.direction != direction:
            self.turn_right()
            
        # Di chuyển theo số bước cần thiết
        moved = False
        for _ in range(steps):
            if self.move_forward():
                moved = True
            else:
                break
                
        self.spiral_step += 1
        
        # Kiểm tra xem có thể quay về zigzag không
        if moved and self.find_uncleaned_area():
            self.switch_to_zigzag_mode()
            
        return True
        
    def execute_backtrack_step(self) -> bool:
        """
        Thực hiện một bước trong chế độ backtrack
        
        Returns:
            bool: True nếu di chuyển thành công, False nếu cần chuyển mode
        """
        if not self.visited_stack:
            # Không còn đường để backtrack
            self.switch_to_spiral_mode()
            return False
            
        # Lấy vị trí trước đó từ stack
        prev_x, prev_y, prev_direction = self.visited_stack.pop()
        
        # Di chuyển về vị trí trước đó
        if self.x != prev_x or self.y != prev_y:
            # Xoay về hướng cần thiết
            while self.direction != prev_direction:
                self.turn_right()
                
            # Di chuyển về vị trí trước đó
            if self.move_forward():
                # Kiểm tra xem có vùng chưa quét gần đó không
                if self.find_uncleaned_area():
                    self.switch_to_zigzag_mode()
                return True
                
        # Nếu không thể backtrack, chuyển sang spiral
        self.switch_to_spiral_mode()
        return False
        
    def execute_step(self) -> bool:
        """
        Thực hiện một bước di chuyển
        
        Returns:
            bool: True nếu còn có thể di chuyển, False nếu hoàn thành
        """
        # Kiểm tra xem đã hoàn thành chưa
        if self.env.get_free_cells_count() == 0:
            self.state = RobotState.FINISHED
            return False
            
        # Thực hiện bước di chuyển theo trạng thái hiện tại
        if self.state == RobotState.ZIGZAG:
            return self.execute_improved_zigzag_step()
        elif self.state == RobotState.SPIRAL:
            return self.execute_improved_spiral_step()
        elif self.state == RobotState.BACKTRACK:
            return self.execute_backtrack_step()
        else:
            return False
            
    def get_statistics(self) -> dict:
        """Lấy thống kê hoạt động"""
        return {
            'steps': self.steps,
            'stuck_count': self.stuck_count,
            'spiral_activations': self.spiral_activations,
            'backtrack_count': self.backtrack_count,
            'coverage_percentage': self.env.get_coverage_percentage(),
            'cleaned_cells': self.env.get_cleaned_cells_count(),
            'free_cells': self.env.get_free_cells_count(),
            'path_length': len(self.path_history)
        }
        
    def print_status(self):
        """In trạng thái hiện tại"""
        stats = self.get_statistics()
        print(f"🤖 Robot tại ({self.x}, {self.y}) - Hướng: {self.direction.name}")
        print(f"📊 Bước: {stats['steps']} | Độ phủ: {stats['coverage_percentage']:.1f}%")
        print(f"🔄 Chế độ: {self.state.value} | Kẹt: {stats['stuck_count']} lần") 