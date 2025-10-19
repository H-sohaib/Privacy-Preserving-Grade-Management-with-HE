import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

def plot_results(grades, decrypted_average, student_names=None):
    """Visualizes grades and decrypted average."""
    student_names = student_names if student_names is not None else [f"S{i+1}" for i in range(len(grades))]
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    # Morocco grading colors: <10 (Fail), 10-12 (Pass), 12-14 (Good), 14-16 (Very Good), 16+ (Excellent)
    colors = ['#e74c3c' if g < 10 else '#f39c12' if g < 12 else '#f1c40f' if g < 14 else '#2ecc71' if g < 16 else '#27ae60' for g in grades]
    bars = ax1.bar(range(len(grades)), grades, color=colors, alpha=0.8, edgecolor='black', linewidth=1.5)
    ax1.axhline(y=decrypted_average, color='#3498db', linestyle='--', linewidth=2.5,
                label=f'Encrypted Avg: {decrypted_average:.2f}/20', zorder=5)
    
    # Styling
    ax1.set_title('Student Grades Distribution\n(Computed via Homomorphic Encryption)', 
                  fontsize=14, fontweight='bold', pad=20)
    ax1.set_xlabel('Students', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Grade (0-20)', fontsize=12, fontweight='bold')
    ax1.set_xticks(range(len(grades)))
    ax1.set_xticklabels(student_names, rotation=45, ha='right', fontsize=10)
    ax1.legend(loc='upper left', fontsize=11, framealpha=0.9)
    ax1.grid(axis='y', alpha=0.3, linestyle='--')
    ax1.set_ylim([0, 21])
    
    # Add value labels on bars
    for i, bar in enumerate(bars):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + 0.3,
                f'{height:.1f}', ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    # Right plot: Statistics and privacy info
    plain_avg = np.mean(grades)
    min_grade = np.min(grades)
    max_grade = np.max(grades)
    std_dev = np.std(grades)
    error = abs(plain_avg - decrypted_average)
    
    stats_text = f"""
    COURSE STATISTICS (Morocco 0-20 Scale)
    {'─' * 40}
    
    Total Students:      {len(grades)}
    
    Plain Average:       {plain_avg:.2f}/20
    Encrypted Average:   {decrypted_average:.2f}/20
    Computation Error:   {error:.4f}
    
    Minimum Grade:       {min_grade:.1f}/20
    Maximum Grade:       {max_grade:.1f}/20
    Standard Deviation:  {std_dev:.2f}
    
    {'─' * 40}
    PRIVACY FEATURES
    {'─' * 40}
    
    ✓ Individual grades encrypted
    ✓ Server computed on encrypted data
    ✓ Only average was decrypted
    ✓ Student privacy preserved
    
    {'─' * 40}
    GRADING SCALE (Morocco)
    {'─' * 40}
    
    16-20: Excellent
    14-16: Very Good
    12-14: Good
    10-12: Pass
     0-10: Fail
    """
    
    ax2.text(0.05, 0.5, stats_text, transform=ax2.transAxes,
             fontsize=10, verticalalignment='center', family='monospace',
             bbox=dict(boxstyle='round,pad=1', facecolor='#ecf0f1', 
                      edgecolor='#34495e', linewidth=2))
    ax2.axis('off')
    ax2.set_title('Encryption Verification & Privacy Report', 
                  fontsize=14, fontweight='bold', pad=20)
    
    plt.tight_layout()
    
    # Create results directory if it doesn't exist
    results_dir = Path(__file__).parent.parent / 'results'
    results_dir.mkdir(exist_ok=True)
    
    output_path = results_dir / 'grade_analysis.png'
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"  📊 Visualization saved to: {output_path}")
    plt.show()