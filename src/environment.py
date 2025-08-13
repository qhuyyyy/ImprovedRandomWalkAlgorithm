"""
Môi trường phòng và vật cản cho robot hút bụi
"""

import numpy as np
from typing import Tuple, List, Optional
from enum import Enum

class CellType(Enum):
    """Các loại ô trong lưới"""
    EMPTY = 0      # Ô trống
    OBSTACLE = 1   # Vật cản
    CLEANED = 2    # Đã quét
    ROBOT = 3      # Vị trí robot

class Direction(Enum):
    """Các hướng di chuyển"""
    NORTH = 0
    EAST = 1
    SOUTH = 2
    WEST = 3

class Environment:
    """Lớp môi trường phòng"""
    
    def __init__(self, width: int, height: int, grid_size: float = 0.3):
        """
        Khởi tạo môi trường
        
        Args:
            width: Chiều rộng phòng (số ô)
            height: Chiều cao phòng (số ô)
            grid_size: Kích thước mỗi ô (m)
        """
        self.width = width
        self.height = height
        self.grid_size = grid_size
        
        # Khởi tạo lưới với tất cả ô trống
        self.grid = np.zeros((height, width), dtype=int)
        
        # Thêm tường xung quanh
        self.add_walls()
        
        # Theo dõi vị trí robot
        self.robot_pos = [1, 1]  # Bắt đầu từ góc (1,1)
        self.robot_direction = Direction.EAST
        
        # Lịch sử di chuyển
        self.movement_history = []
        
    def add_walls(self):
        """Thêm tường xung quanh phòng"""
        # Tường trên và dưới
        self.grid[0, :] = CellType.OBSTACLE.value
        self.grid[-1, :] = CellType.OBSTACLE.value
        
        # Tường trái và phải
        self.grid[:, 0] = CellType.OBSTACLE.value
        self.grid[:, -1] = CellType.OBSTACLE.value
        
    def add_obstacle(self, x: int, y: int):
        """Thêm vật cản tại vị trí (x, y)"""
        if 0 <= x < self.width and 0 <= y < self.height:
            self.grid[y, x] = CellType.OBSTACLE.value
            
    def add_obstacle_rectangle(self, x1: int, y1: int, x2: int, y2: int):
        """Thêm vật cản hình chữ nhật"""
        for x in range(x1, x2 + 1):
            for y in range(y1, y2 + 1):
                self.add_obstacle(x, y)
                
    def add_l_shaped_obstacle(self, x1: int, y1: int, width: int, height: int):
        """Thêm vật cản hình chữ L"""
        # Phần ngang
        self.add_obstacle_rectangle(x1, y1, x1 + width, y1)
        # Phần dọc
        self.add_obstacle_rectangle(x1, y1, x1, y1 + height)
        
    def is_valid_position(self, x: int, y: int) -> bool:
        """Kiểm tra vị trí có hợp lệ không"""
        return (0 <= x < self.width and 
                0 <= y < self.height and 
                self.grid[y, x] != CellType.OBSTACLE.value)
                
    def is_cleaned(self, x: int, y: int) -> bool:
        """Kiểm tra ô đã được quét chưa"""
        return self.grid[y, x] == CellType.CLEANED.value
        
    def mark_cleaned(self, x: int, y: int):
        """Đánh dấu ô đã được quét"""
        if self.is_valid_position(x, y):
            self.grid[y, x] = CellType.CLEANED.value
            
    def get_coverage_percentage(self) -> float:
        """Tính phần trăm diện tích đã quét"""
        total_free_cells = np.sum(self.grid == CellType.EMPTY.value)
        cleaned_cells = np.sum(self.grid == CellType.CLEANED.value)
        
        if total_free_cells + cleaned_cells == 0:
            return 0.0
            
        return (cleaned_cells / (total_free_cells + cleaned_cells)) * 100
        
    def get_free_cells_count(self) -> int:
        """Đếm số ô trống còn lại"""
        return np.sum(self.grid == CellType.EMPTY.value)
        
    def get_cleaned_cells_count(self) -> int:
        """Đếm số ô đã quét"""
        return np.sum(self.grid == CellType.CLEANED.value)
        
    def get_sensor_readings(self, x: int, y: int, direction: Direction) -> dict:
        """
        Mô phỏng cảm biến va chạm
        
        Returns:
            dict: Thông tin va chạm ở 4 hướng
        """
        readings = {
            'front': False,
            'right': False,
            'back': False,
            'left': False
        }
        
        # Kiểm tra va chạm phía trước
        front_x, front_y = self.get_position_in_direction(x, y, direction)
        readings['front'] = not self.is_valid_position(front_x, front_y)
        
        # Kiểm tra va chạm bên phải
        right_direction = Direction((direction.value + 1) % 4)
        right_x, right_y = self.get_position_in_direction(x, y, right_direction)
        readings['right'] = not self.is_valid_position(right_x, right_y)
        
        # Kiểm tra va chạm phía sau
        back_direction = Direction((direction.value + 2) % 4)
        back_x, back_y = self.get_position_in_direction(x, y, back_direction)
        readings['back'] = not self.is_valid_position(back_x, back_y)
        
        # Kiểm tra va chạm bên trái
        left_direction = Direction((direction.value + 3) % 4)
        left_x, left_y = self.get_position_in_direction(x, y, left_direction)
        readings['left'] = not self.is_valid_position(left_x, left_y)
        
        return readings
        
    def get_position_in_direction(self, x: int, y: int, direction: Direction) -> Tuple[int, int]:
        """Lấy vị trí theo hướng di chuyển"""
        if direction == Direction.NORTH:
            return x, y - 1
        elif direction == Direction.EAST:
            return x + 1, y
        elif direction == Direction.SOUTH:
            return x, y + 1
        elif direction == Direction.WEST:
            return x - 1, y
            
    def is_stuck(self, x: int, y: int, direction: Direction) -> bool:
        """Kiểm tra robot có bị kẹt không"""
        readings = self.get_sensor_readings(x, y, direction)
        # Kẹt khi có vật cản ở 3 hướng trở lên
        return sum(readings.values()) >= 3
        
    def get_grid_copy(self) -> np.ndarray:
        """Lấy bản sao của lưới hiện tại"""
        return self.grid.copy() 