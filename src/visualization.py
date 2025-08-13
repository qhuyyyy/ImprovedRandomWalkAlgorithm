"""
Module visualization để hiển thị kết quả và tạo animation
"""

import numpy as np
import matplotlib
# Thử các backend khác nhau để hiển thị
try:
    matplotlib.use('TkAgg')
except:
    try:
        matplotlib.use('Qt5Agg')
    except:
        matplotlib.use('Agg')  # Fallback nếu không có GUI
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.colors import ListedColormap
import seaborn as sns
from typing import List, Tuple, Dict
import os
from environment import Environment, CellType, Direction
from robot import Robot

class Visualizer:
    """Lớp hiển thị kết quả và tạo animation"""
    
    def __init__(self, environment: Environment):
        self.env = environment
        self.fig, self.ax = None, None
        self.colors = {
            CellType.EMPTY.value: 'white',
            CellType.OBSTACLE.value: 'black',
            CellType.CLEANED.value: 'lightgreen',
            CellType.ROBOT.value: 'red'
        }
        
    def setup_plot(self, title: str = "Robot Path Planning"):
        """Thiết lập đồ thị"""
        plt.style.use('default')
        self.fig, self.ax = plt.subplots(figsize=(10, 8))
        self.ax.set_title(title, fontsize=16, fontweight='bold')
        self.ax.set_xlabel('X Position', fontsize=12)
        self.ax.set_ylabel('Y Position', fontsize=12)
        
    def plot_environment(self, robot_pos: Tuple[int, int] = None, 
                        path_history: List[Tuple[int, int]] = None):
        """Vẽ môi trường và đường đi của robot"""
        # Tạo figure và axis mới
        plt.figure(figsize=(12, 8))
        
        # Tạo ma trận màu
        grid = self.env.get_grid_copy()
        
        # Đánh dấu vị trí robot
        if robot_pos:
            x, y = robot_pos
            grid[y, x] = CellType.ROBOT.value
            
        # Vẽ lưới với colormap tùy chỉnh
        colors = ['white', 'black', 'lightblue', 'red']  # EMPTY, OBSTACLE, CLEANED, ROBOT
        cmap = ListedColormap(colors)
        
        plt.imshow(grid, cmap=cmap, origin='upper', vmin=0, vmax=3)
        plt.grid(True, which='both', color='gray', linestyle='-', linewidth=0.5)
        plt.xticks(np.arange(0.5, self.env.width, 1), [])
        plt.yticks(np.arange(0.5, self.env.height, 1), [])
        plt.tick_params(axis='both', which='both', length=0)
        
        # Thêm đường đi nếu có
        if path_history and len(path_history) > 1:
            path_x = [pos[0] for pos in path_history]
            path_y = [pos[1] for pos in path_history]
            plt.plot(path_x, path_y, 'g-', linewidth=2, alpha=0.7, label='Robot Path')
            
            # Đánh dấu điểm bắt đầu và kết thúc
            plt.plot(path_x[0], path_y[0], 'go', markersize=10, label='Start')
            plt.plot(path_x[-1], path_y[-1], 'ro', markersize=10, label='Current')
            
        # Thêm legend
        plt.legend()
        
        # Thêm text thông tin
        coverage = self.env.get_coverage_percentage()
        plt.text(0.02, 0.98, f'Coverage: {coverage:.1f}%', 
                transform=plt.gca().transAxes, fontsize=12,
                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
                
        plt.title("Robot Path Planning - Final State", fontsize=16, fontweight='bold')
        plt.tight_layout()
        
    def create_animation(self, robot: Robot, save_path: str = None, 
                        interval: int = 200, max_frames: int = 500):
        """Tạo animation quá trình di chuyển của robot"""
        print("🎬 Đang tạo animation...")
        
        # Lấy lịch sử di chuyển
        path_history = robot.path_history
        
        if len(path_history) == 0:
            print("⚠️ Không có dữ liệu di chuyển để tạo animation")
            return
            
        # Giới hạn số frame nếu cần
        if len(path_history) > max_frames:
            step = len(path_history) // max_frames
            path_history = path_history[::step]
            
        self.setup_plot("Robot Path Planning Animation")
        
        def animate(frame):
            self.ax.clear()
            
            # Vẽ môi trường
            grid = self.env.get_grid_copy()
            
            # Đánh dấu vị trí robot tại frame hiện tại
            if frame < len(path_history):
                x, y = path_history[frame]
                grid[y, x] = CellType.ROBOT.value
                
            # Vẽ lưới
            im = self.ax.imshow(grid, cmap='RdYlGn', aspect='equal')
            
            # Vẽ đường đi từ đầu đến frame hiện tại
            if frame > 0:
                path_x = [pos[0] for pos in path_history[:frame+1]]
                path_y = [pos[1] for pos in path_history[:frame+1]]
                self.ax.plot(path_x, path_y, 'b-', linewidth=2, alpha=0.7)
                
                # Đánh dấu điểm bắt đầu và hiện tại
                self.ax.plot(path_x[0], path_y[0], 'go', markersize=10)
                self.ax.plot(path_x[-1], path_y[-1], 'ro', markersize=10)
                
            # Thêm thông tin
            coverage = self.env.get_coverage_percentage()
            self.ax.set_title(f"Robot Path Planning - Frame {frame}/{len(path_history)}", 
                            fontsize=14, fontweight='bold')
            self.ax.text(0.02, 0.98, f'Coverage: {coverage:.1f}%', 
                        transform=self.ax.transAxes, fontsize=10,
                        verticalalignment='top', 
                        bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
                        
            return [im]
            
        # Tạo animation
        anim = animation.FuncAnimation(self.fig, animate, frames=len(path_history),
                                     interval=interval, blit=True, repeat=True)
                                     
        if save_path:
            # Tạo thư mục nếu chưa có
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            
            # Lưu animation
            print(f"💾 Đang lưu animation tại: {save_path}")
            anim.save(save_path, writer='pillow', fps=5)
            print("✅ Đã lưu animation thành công!")
        else:
            plt.show()
            
        return anim
        
    def plot_coverage_comparison(self, results: Dict[str, Dict], save_path: str = None):
        """Vẽ biểu đồ so sánh độ phủ giữa các thuật toán"""
        algorithms = list(results.keys())
        coverages = [results[alg]['coverage_percentage'] for alg in algorithms]
        steps = [results[alg]['steps'] for alg in algorithms]
        
        # Tính thời gian thực hiện (giả định mỗi bước mất 0.1 giây)
        execution_times = [step * 0.1 for step in steps]
        
        # Tạo subplot 1x3
        fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(20, 6))
        
        # Biểu đồ độ phủ
        bars1 = ax1.bar(algorithms, coverages, color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7'])
        ax1.set_title('Coverage Percentage Comparison', fontsize=14, fontweight='bold')
        ax1.set_ylabel('Coverage (%)', fontsize=12)
        ax1.set_ylim(0, 100)
        
        # Thêm giá trị trên cột
        for bar, coverage in zip(bars1, coverages):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height + 1,
                    f'{coverage:.1f}%', ha='center', va='bottom', fontweight='bold')
                    
        # Biểu đồ số bước
        bars2 = ax2.bar(algorithms, steps, color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7'])
        ax2.set_title('Steps Comparison', fontsize=14, fontweight='bold')
        ax2.set_ylabel('Number of Steps', fontsize=12)
        
        # Thêm giá trị trên cột
        for bar, step in zip(bars2, steps):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + max(steps)*0.01,
                    f'{step}', ha='center', va='bottom', fontweight='bold')
        
        # Biểu đồ thời gian thực hiện
        bars3 = ax3.bar(algorithms, execution_times, color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7'])
        ax3.set_title('Execution Time Comparison', fontsize=14, fontweight='bold')
        ax3.set_ylabel('Time (seconds)', fontsize=12)
        
        # Thêm giá trị trên cột
        for bar, time in zip(bars3, execution_times):
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height + max(execution_times)*0.01,
                    f'{time:.1f}s', ha='center', va='bottom', fontweight='bold')
                    
        plt.tight_layout()
        
        # Lưu biểu đồ
        if save_path is None:
            save_path = 'results/algorithm_comparison.png'
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"📊 Đã lưu biểu đồ so sánh tại: {save_path}")
        
        # Không hiển thị hình ảnh trực tiếp
        plt.close()  # Đóng figure để giải phóng bộ nhớ
        
    def plot_coverage_over_time(self, robot: Robot, save_path: str = None):
        """Vẽ đồ thị độ phủ theo thời gian"""
        path_history = robot.path_history
        
        if len(path_history) == 0:
            print("⚠️ Không có dữ liệu để vẽ đồ thị")
            return
            
        # Tính độ phủ tại mỗi bước
        coverages = []
        steps = []
        
        # Tạo môi trường tạm để tính độ phủ
        temp_env = Environment(self.env.width, self.env.height)
        temp_env.grid = self.env.grid.copy()
        
        for i, (x, y) in enumerate(path_history):
            temp_env.mark_cleaned(x, y)
            coverages.append(temp_env.get_coverage_percentage())
            steps.append(i)
            
        # Vẽ đồ thị
        plt.figure(figsize=(12, 6))
        plt.plot(steps, coverages, 'b-', linewidth=2, label='Coverage Progress')
        plt.fill_between(steps, coverages, alpha=0.3, color='blue')
        
        plt.title('Coverage Progress Over Time', fontsize=16, fontweight='bold')
        plt.xlabel('Steps', fontsize=12)
        plt.ylabel('Coverage (%)', fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.legend()
        
        # Thêm thông tin
        final_coverage = coverages[-1] if coverages else 0
        plt.text(0.02, 0.98, f'Final Coverage: {final_coverage:.1f}%', 
                transform=plt.gca().transAxes, fontsize=12,
                verticalalignment='top', 
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
                
        plt.tight_layout()
        
        if save_path:
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"📈 Đã lưu đồ thị độ phủ tại: {save_path}")
        
        # Không hiển thị hình ảnh trực tiếp
        plt.close()  # Đóng figure để giải phóng bộ nhớ
        
    def create_heatmap(self, robot: Robot, save_path: str = None):
        """Tạo heatmap thể hiện tần suất robot đi qua các ô"""
        path_history = robot.path_history
        
        if len(path_history) == 0:
            print("⚠️ Không có dữ liệu để tạo heatmap")
            return
            
        # Tạo ma trận tần suất
        frequency_map = np.zeros((self.env.height, self.env.width))
        
        # Đếm số lần robot đi qua mỗi ô
        for x, y in path_history:
            frequency_map[y, x] += 1
            
        # Tạo heatmap
        plt.figure(figsize=(10, 8))
        
        # Tạo mask cho vật cản
        mask = self.env.grid == CellType.OBSTACLE.value
        
        # Vẽ heatmap
        sns.heatmap(frequency_map, mask=mask, cmap='YlOrRd', 
                   annot=False, cbar_kws={'label': 'Visit Frequency'})
        
        plt.title('Robot Visit Frequency Heatmap', fontsize=16, fontweight='bold')
        plt.xlabel('X Position', fontsize=12)
        plt.ylabel('Y Position', fontsize=12)
        
        # Thêm thông tin
        max_freq = np.max(frequency_map)
        avg_freq = np.mean(frequency_map[frequency_map > 0])
        plt.text(0.02, 0.98, f'Max visits: {max_freq:.0f}\nAvg visits: {avg_freq:.1f}', 
                transform=plt.gca().transAxes, fontsize=10,
                verticalalignment='top', 
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
                
        plt.tight_layout()
        
        if save_path:
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"🔥 Đã lưu heatmap tại: {save_path}")
        
        # Không hiển thị hình ảnh trực tiếp
        plt.close()  # Đóng figure để giải phóng bộ nhớ
        
    def create_all_algorithms_heatmaps(self, results: Dict[str, Dict], save_path: str = None):
        """Tạo heatmap cho tất cả các thuật toán trong cùng một ảnh"""
        if not results:
            print("⚠️ Không có dữ liệu để tạo heatmap")
            return
            
        algorithms = list(results.keys())
        n_algorithms = len(algorithms)
        
        # Tính số hàng và cột cho subplot
        cols = 3
        rows = (n_algorithms + cols - 1) // cols
        
        # Tạo figure lớn
        fig, axes = plt.subplots(rows, cols, figsize=(18, 6 * rows))
        if rows == 1:
            axes = axes.reshape(1, -1)
        
        for i, (alg_name, alg_result) in enumerate(results.items()):
            row = i // cols
            col = i % cols
            ax = axes[row, col]
            
            # Lấy path history từ kết quả
            if 'path_history' not in alg_result:
                continue
                
            path_history = alg_result['path_history']
            
            if len(path_history) == 0:
                continue
                
            # Tạo ma trận tần suất
            frequency_map = np.zeros((self.env.height, self.env.width))
            
            # Đếm số lần robot đi qua mỗi ô
            for x, y in path_history:
                frequency_map[y, x] += 1
                
            # Tạo mask cho vật cản
            mask = self.env.grid == CellType.OBSTACLE.value
            
            # Vẽ heatmap
            sns.heatmap(frequency_map, mask=mask, cmap='YlOrRd', 
                       annot=False, cbar_kws={'label': 'Visit Frequency'}, ax=ax)
            
            # Thêm thông tin
            max_freq = np.max(frequency_map)
            avg_freq = np.mean(frequency_map[frequency_map > 0]) if np.any(frequency_map > 0) else 0
            coverage = alg_result.get('coverage_percentage', 0)
            steps = alg_result.get('steps', 0)
            
            ax.set_title(f'{alg_name}\nCoverage: {coverage:.1f}% | Steps: {steps}', 
                        fontsize=12, fontweight='bold')
            ax.set_xlabel('X Position')
            ax.set_ylabel('Y Position')
            
            # Thêm thông tin tần suất
            ax.text(0.02, 0.98, f'Max visits: {max_freq:.0f}\nAvg visits: {avg_freq:.1f}', 
                    transform=ax.transAxes, fontsize=10,
                    verticalalignment='top', 
                    bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
        
        # Ẩn các subplot không sử dụng
        for i in range(n_algorithms, rows * cols):
            row = i // cols
            col = i % cols
            axes[row, col].set_visible(False)
        
        plt.tight_layout()
        
        if save_path is None:
            save_path = 'results/all_algorithms_heatmaps.png'
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"🔥 Đã lưu heatmap tất cả thuật toán tại: {save_path}")
        
        plt.close()
        
    def save_final_state(self, robot: Robot, save_path: str = None):
        """Lưu trạng thái cuối cùng của môi trường"""
        if save_path is None:
            save_path = 'results/final_state.png'
            
        self.plot_environment(robot.get_position(), robot.path_history)
        
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"💾 Đã lưu trạng thái cuối tại: {save_path}")
        
        plt.close() 
        
    def plot_all_algorithms_final_states(self, results: Dict[str, Dict], save_path: str = None):
        """Vẽ trạng thái cuối của tất cả các thuật toán trong cùng một ảnh"""
        if not results:
            print("⚠️ Không có dữ liệu để vẽ")
            return
            
        algorithms = list(results.keys())
        n_algorithms = len(algorithms)
        
        # Tính số hàng và cột cho subplot
        cols = 3
        rows = (n_algorithms + cols - 1) // cols
        
        # Tạo figure lớn
        fig, axes = plt.subplots(rows, cols, figsize=(18, 6 * rows))
        if rows == 1:
            axes = axes.reshape(1, -1)
        
        # Tạo môi trường tạm để vẽ từng thuật toán
        temp_env = Environment(self.env.width, self.env.height)
        temp_env.grid = self.env.grid.copy()
        
        for i, (alg_name, alg_result) in enumerate(results.items()):
            row = i // cols
            col = i % cols
            ax = axes[row, col]
            
            # Reset môi trường
            temp_env.grid = self.env.grid.copy()
            
            # Lấy path history từ kết quả (nếu có)
            if 'path_history' in alg_result:
                path_history = alg_result['path_history']
                # Đánh dấu các ô đã quét
                for x, y in path_history:
                    if temp_env.is_valid_position(x, y):
                        temp_env.mark_cleaned(x, y)
                
                # Đánh dấu vị trí cuối của robot (điểm đỏ)
                if path_history:
                    final_x, final_y = path_history[-1]
                    if temp_env.is_valid_position(final_x, final_y):
                        temp_env.grid[final_y, final_x] = 3  # Robot position
            
            # Vẽ môi trường
            cmap = ListedColormap(['white', 'black', 'lightgreen', 'red'])
            ax.imshow(temp_env.grid, cmap=cmap, vmin=0, vmax=3)
            
            # Thêm lưới
            ax.grid(True, which='both', color='gray', linewidth=0.5)
            ax.set_xticks(np.arange(-0.5, temp_env.width, 1), minor=True)
            ax.set_yticks(np.arange(-0.5, temp_env.height, 1), minor=True)
            
            # Thêm thông tin
            coverage = alg_result.get('coverage_percentage', 0)
            steps = alg_result.get('steps', 0)
            ax.set_title(f'{alg_name}\nCoverage: {coverage:.1f}% | Steps: {steps}', 
                        fontsize=12, fontweight='bold')
            ax.set_xlabel('X Position')
            ax.set_ylabel('Y Position')
            
            # Thêm legend
            legend_elements = [
                plt.Rectangle((0,0),1,1, facecolor='white', edgecolor='black', label='Empty'),
                plt.Rectangle((0,0),1,1, facecolor='black', label='Obstacle'),
                plt.Rectangle((0,0),1,1, facecolor='lightgreen', label='Cleaned'),
                plt.Rectangle((0,0),1,1, facecolor='red', label='Robot')
            ]
            ax.legend(handles=legend_elements, loc='upper right', fontsize=8)
        
        # Ẩn các subplot không sử dụng và căn giữa
        for i in range(n_algorithms, rows * cols):
            row = i // cols
            col = i % cols
            axes[row, col].set_visible(False)
        
        # Căn giữa các subplot ở hàng cuối nếu có ít hơn 3 thuật toán
        if n_algorithms <= 3:
            # Nếu chỉ có 1 thuật toán, đặt ở giữa
            if n_algorithms == 1:
                axes[0, 0].set_position([0.35, 0.5, 0.3, 0.4])
            # Nếu có 2 thuật toán, đặt ở giữa
            elif n_algorithms == 2:
                axes[0, 0].set_position([0.1, 0.5, 0.3, 0.4])
                axes[0, 1].set_position([0.6, 0.5, 0.3, 0.4])
            # Nếu có 3 thuật toán, đặt ở giữa
            elif n_algorithms == 3:
                axes[0, 0].set_position([0.05, 0.5, 0.25, 0.4])
                axes[0, 1].set_position([0.375, 0.5, 0.25, 0.4])
                axes[0, 2].set_position([0.7, 0.5, 0.25, 0.4])
        
        plt.tight_layout()
        
        # Lưu ảnh
        if save_path is None:
            save_path = 'results/all_algorithms_final_states.png'
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"🖼️ Đã lưu ảnh trạng thái cuối tất cả thuật toán tại: {save_path}")
        
        plt.close() 