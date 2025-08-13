#!/usr/bin/env python3
"""
Script to create visualizations of the three environments used in the project
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from environment import Environment

def create_simple_room():
    """Tạo phòng đơn giản 15x10"""
    env = Environment(width=15, height=10)
    
    # Thêm một vài vật cản đơn giản
    env.add_obstacle_rectangle(5, 3, 7, 3)  # Vật cản ngang
    env.add_obstacle_rectangle(10, 6, 10, 8)  # Vật cản dọc
    
    return env

def create_l_shaped_room():
    """Tạo phòng với vật cản hình chữ L 20x15"""
    env = Environment(width=20, height=15)
    
    # Thêm vật cản hình chữ L
    env.add_l_shaped_obstacle(8, 5, 6, 8)  # Chữ L lớn
    
    # Thêm một số vật cản nhỏ
    env.add_obstacle_rectangle(3, 3, 5, 3)  # Vật cản ngang nhỏ
    env.add_obstacle_rectangle(15, 10, 17, 12)  # Vật cản góc
    
    return env

def create_complex_room():
    """Tạo phòng phức tạp 25x20"""
    env = Environment(width=25, height=20)
    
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
    
    return env

def visualize_environment(env, title, save_path):
    """Vẽ môi trường và lưu ảnh"""
    plt.figure(figsize=(12, 8))
    
    # Tạo colormap
    cmap = ListedColormap(['white', 'black'])
    
    # Vẽ môi trường
    plt.imshow(env.grid, cmap=cmap, vmin=0, vmax=1)
    
    # Thêm lưới
    plt.grid(True, which='both', color='gray', linewidth=0.5)
    ax = plt.gca()
    ax.set_xticks(np.arange(-0.5, env.width, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, env.height, 1), minor=True)
    
    # Thêm thông tin
    plt.title(f'{title}\nDimensions: {env.width}×{env.height} | Obstacles: {env.width * env.height - env.get_free_cells_count()}', 
              fontsize=16, fontweight='bold')
    plt.xlabel('X Position', fontsize=12)
    plt.ylabel('Y Position', fontsize=12)
    
    # Thêm legend
    legend_elements = [
        plt.Rectangle((0,0),1,1, facecolor='white', edgecolor='black', label='Empty Space'),
        plt.Rectangle((0,0),1,1, facecolor='black', label='Obstacle')
    ]
    plt.legend(handles=legend_elements, loc='upper right', fontsize=12)
    
    # Thêm thống kê
    total_cells = env.width * env.height
    obstacle_cells = total_cells - env.get_free_cells_count()
    obstacle_percentage = (obstacle_cells / total_cells) * 100
    
    stats_text = f'Total Cells: {total_cells}\nObstacle Cells: {obstacle_cells}\nObstacle Density: {obstacle_percentage:.1f}%'
    plt.text(0.02, 0.98, stats_text, transform=plt.gca().transAxes, fontsize=12,
             verticalalignment='top', 
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
    
    plt.tight_layout()
    
    # Tạo thư mục nếu chưa có
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"✅ Đã lưu ảnh {title} tại: {save_path}")
    
    plt.close()

def create_combined_visualization():
    """Tạo ảnh kết hợp 3 môi trường"""
    print("🎨 Tạo ảnh kết hợp 3 môi trường...")
    
    # Tạo figure với 3 subplot
    fig, axes = plt.subplots(1, 3, figsize=(18, 6))
    
    # Tạo các môi trường
    simple_env = create_simple_room()
    lshaped_env = create_l_shaped_room()
    complex_env = create_complex_room()
    
    environments = [
        (simple_env, 'Simple Room', axes[0]),
        (lshaped_env, 'L-shaped Room', axes[1]),
        (complex_env, 'Complex Room', axes[2])
    ]
    
    for env, title, ax in environments:
        # Tạo colormap
        cmap = ListedColormap(['white', 'black'])
        
        # Vẽ môi trường
        im = ax.imshow(env.grid, cmap=cmap, vmin=0, vmax=1)
        
        # Thêm lưới
        ax.grid(True, which='both', color='gray', linewidth=0.5)
        ax.set_xticks(np.arange(-0.5, env.width, 1), minor=True)
        ax.set_yticks(np.arange(-0.5, env.height, 1), minor=True)
        
        # Thêm thông tin
        total_cells = env.width * env.height
        obstacle_cells = total_cells - env.get_free_cells_count()
        obstacle_percentage = (obstacle_cells / total_cells) * 100
        
        ax.set_title(f'{title}\n{env.width}×{env.height}', 
                    fontsize=14, fontweight='bold')
        ax.set_xlabel('X Position', fontsize=12)
        ax.set_ylabel('Y Position', fontsize=12)
        
        # Thêm thống kê
        stats_text = f'Cells: {total_cells}\nObstacles: {obstacle_cells}'
        ax.text(0.02, 0.98, stats_text, transform=ax.transAxes, fontsize=10,
                verticalalignment='top', 
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
    
    # Thêm legend chung
    legend_elements = [
        plt.Rectangle((0,0),1,1, facecolor='white', edgecolor='black', label='Empty Space'),
        plt.Rectangle((0,0),1,1, facecolor='black', label='Obstacle')
    ]
    fig.legend(handles=legend_elements, loc='upper center', bbox_to_anchor=(0.5, 0.05), 
               ncol=2, fontsize=12)
    
    # Thêm tiêu đề chung
    fig.suptitle('Three Test Environments for Robot Vacuum Coverage Evaluation', 
                fontsize=16, fontweight='bold', y=0.95)
    
    plt.tight_layout()
    
    # Lưu ảnh
    os.makedirs('results', exist_ok=True)
    save_path = 'results/three_environments_combined.png'
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"✅ Đã lưu ảnh kết hợp tại: {save_path}")
    
    plt.close()

def main():
    """Hàm chính"""
    print("🎨 Tạo ảnh trực quan 3 môi trường...")
    
    # Tạo ảnh kết hợp
    create_combined_visualization()
    
    print("\n🎉 Hoàn thành tạo ảnh trực quan 3 môi trường!")
    print("📁 Ảnh được lưu trong thư mục 'results/'")

if __name__ == "__main__":
    main() 