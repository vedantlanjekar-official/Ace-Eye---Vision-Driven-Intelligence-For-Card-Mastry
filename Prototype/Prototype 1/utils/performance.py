"""
Performance monitoring utilities for CardVision AI.
"""

import time
import psutil
import threading
from typing import Dict, List, Optional
from collections import deque
from dataclasses import dataclass
from loguru import logger


@dataclass
class PerformanceMetrics:
    """Performance metrics data class."""
    timestamp: float
    cpu_percent: float
    memory_percent: float
    memory_used_mb: float
    inference_time: float
    fps: float
    active_connections: int


class PerformanceMonitor:
    """Performance monitoring class."""
    
    def __init__(self, max_history: int = 1000):
        """
        Initialize performance monitor.
        
        Args:
            max_history: Maximum number of metrics to keep in history
        """
        self.max_history = max_history
        self.metrics_history = deque(maxlen=max_history)
        self.inference_times = deque(maxlen=100)
        self.fps_counter = 0
        self.last_fps_time = time.time()
        self.active_connections = 0
        self.monitoring = False
        self.monitor_thread = None
        
    def start_monitoring(self, interval: float = 1.0):
        """
        Start performance monitoring.
        
        Args:
            interval: Monitoring interval in seconds
        """
        if self.monitoring:
            return
            
        self.monitoring = True
        self.monitor_thread = threading.Thread(
            target=self._monitor_loop,
            args=(interval,),
            daemon=True
        )
        self.monitor_thread.start()
        logger.info("Performance monitoring started")
        
    def stop_monitoring(self):
        """Stop performance monitoring."""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join()
        logger.info("Performance monitoring stopped")
        
    def _monitor_loop(self, interval: float):
        """Main monitoring loop."""
        while self.monitoring:
            try:
                metrics = self._collect_metrics()
                self.metrics_history.append(metrics)
                time.sleep(interval)
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                
    def _collect_metrics(self) -> PerformanceMetrics:
        """Collect current performance metrics."""
        # System metrics
        cpu_percent = psutil.cpu_percent()
        memory = psutil.virtual_memory()
        memory_percent = memory.percent
        memory_used_mb = memory.used / (1024 * 1024)
        
        # Application metrics
        avg_inference_time = self._calculate_average_inference_time()
        fps = self._calculate_fps()
        
        return PerformanceMetrics(
            timestamp=time.time(),
            cpu_percent=cpu_percent,
            memory_percent=memory_percent,
            memory_used_mb=memory_used_mb,
            inference_time=avg_inference_time,
            fps=fps,
            active_connections=self.active_connections
        )
        
    def record_inference_time(self, inference_time: float):
        """Record inference time."""
        self.inference_times.append(inference_time)
        self.fps_counter += 1
        
    def _calculate_average_inference_time(self) -> float:
        """Calculate average inference time."""
        if not self.inference_times:
            return 0.0
        return sum(self.inference_times) / len(self.inference_times)
        
    def _calculate_fps(self) -> float:
        """Calculate current FPS."""
        current_time = time.time()
        time_diff = current_time - self.last_fps_time
        
        if time_diff >= 1.0:  # Update FPS every second
            fps = self.fps_counter / time_diff
            self.fps_counter = 0
            self.last_fps_time = current_time
            return fps
            
        return 0.0
        
    def set_active_connections(self, count: int):
        """Set number of active connections."""
        self.active_connections = count
        
    def get_current_metrics(self) -> Optional[PerformanceMetrics]:
        """Get current performance metrics."""
        if not self.metrics_history:
            return None
        return self.metrics_history[-1]
        
    def get_metrics_summary(self, duration: float = 60.0) -> Dict:
        """
        Get performance metrics summary for the last duration seconds.
        
        Args:
            duration: Duration in seconds to summarize
            
        Returns:
            Dictionary with performance summary
        """
        current_time = time.time()
        cutoff_time = current_time - duration
        
        # Filter metrics within duration
        recent_metrics = [
            m for m in self.metrics_history 
            if m.timestamp >= cutoff_time
        ]
        
        if not recent_metrics:
            return {}
            
        # Calculate averages
        avg_cpu = sum(m.cpu_percent for m in recent_metrics) / len(recent_metrics)
        avg_memory = sum(m.memory_percent for m in recent_metrics) / len(recent_metrics)
        avg_inference_time = sum(m.inference_time for m in recent_metrics) / len(recent_metrics)
        avg_fps = sum(m.fps for m in recent_metrics) / len(recent_metrics)
        
        # Calculate max values
        max_cpu = max(m.cpu_percent for m in recent_metrics)
        max_memory = max(m.memory_percent for m in recent_metrics)
        max_inference_time = max(m.inference_time for m in recent_metrics)
        max_fps = max(m.fps for m in recent_metrics)
        
        return {
            'duration': duration,
            'sample_count': len(recent_metrics),
            'cpu': {
                'average': avg_cpu,
                'maximum': max_cpu
            },
            'memory': {
                'average_percent': avg_memory,
                'maximum_percent': max_memory,
                'current_mb': recent_metrics[-1].memory_used_mb
            },
            'inference': {
                'average_time': avg_inference_time,
                'maximum_time': max_inference_time
            },
            'fps': {
                'average': avg_fps,
                'maximum': max_fps
            },
            'connections': {
                'current': recent_metrics[-1].active_connections,
                'average': sum(m.active_connections for m in recent_metrics) / len(recent_metrics)
            }
        }
        
    def get_alerts(self) -> List[str]:
        """
        Get performance alerts based on thresholds.
        
        Returns:
            List of alert messages
        """
        alerts = []
        current_metrics = self.get_current_metrics()
        
        if not current_metrics:
            return alerts
            
        # CPU threshold
        if current_metrics.cpu_percent > 80:
            alerts.append(f"High CPU usage: {current_metrics.cpu_percent:.1f}%")
            
        # Memory threshold
        if current_metrics.memory_percent > 85:
            alerts.append(f"High memory usage: {current_metrics.memory_percent:.1f}%")
            
        # Inference time threshold
        if current_metrics.inference_time > 0.1:  # 100ms
            alerts.append(f"Slow inference: {current_metrics.inference_time*1000:.1f}ms")
            
        # FPS threshold
        if current_metrics.fps > 0 and current_metrics.fps < 10:
            alerts.append(f"Low FPS: {current_metrics.fps:.1f}")
            
        return alerts
        
    def export_metrics(self, file_path: str):
        """
        Export metrics to file.
        
        Args:
            file_path: Path to export file
        """
        import json
        
        metrics_data = []
        for metric in self.metrics_history:
            metrics_data.append({
                'timestamp': metric.timestamp,
                'cpu_percent': metric.cpu_percent,
                'memory_percent': metric.memory_percent,
                'memory_used_mb': metric.memory_used_mb,
                'inference_time': metric.inference_time,
                'fps': metric.fps,
                'active_connections': metric.active_connections
            })
            
        with open(file_path, 'w') as f:
            json.dump(metrics_data, f, indent=2)
            
        logger.info(f"Metrics exported to {file_path}")


class LatencyTracker:
    """Track latency for different operations."""
    
    def __init__(self):
        self.operation_times = {}
        
    def start_operation(self, operation_name: str):
        """Start timing an operation."""
        self.operation_times[operation_name] = time.time()
        
    def end_operation(self, operation_name: str) -> float:
        """
        End timing an operation and return duration.
        
        Args:
            operation_name: Name of the operation
            
        Returns:
            Duration in seconds
        """
        if operation_name not in self.operation_times:
            return 0.0
            
        start_time = self.operation_times[operation_name]
        duration = time.time() - start_time
        del self.operation_times[operation_name]
        
        return duration
        
    def time_operation(self, operation_name: str, func, *args, **kwargs):
        """
        Time an operation by wrapping a function.
        
        Args:
            operation_name: Name of the operation
            func: Function to time
            *args: Function arguments
            **kwargs: Function keyword arguments
            
        Returns:
            Tuple of (result, duration)
        """
        self.start_operation(operation_name)
        try:
            result = func(*args, **kwargs)
            return result, self.end_operation(operation_name)
        except Exception as e:
            self.end_operation(operation_name)
            raise e


# Global performance monitor instance
performance_monitor = PerformanceMonitor()


def get_performance_monitor() -> PerformanceMonitor:
    """Get the global performance monitor instance."""
    return performance_monitor


if __name__ == "__main__":
    # Test performance monitoring
    monitor = PerformanceMonitor()
    monitor.start_monitoring(interval=0.5)
    
    # Simulate some operations
    for i in range(10):
        monitor.record_inference_time(0.05 + i * 0.01)
        time.sleep(0.1)
        
    # Get summary
    summary = monitor.get_metrics_summary(duration=10.0)
    print("Performance Summary:")
    print(f"CPU: {summary.get('cpu', {}).get('average', 0):.1f}%")
    print(f"Memory: {summary.get('memory', {}).get('average_percent', 0):.1f}%")
    print(f"Inference Time: {summary.get('inference', {}).get('average_time', 0)*1000:.1f}ms")
    print(f"FPS: {summary.get('fps', {}).get('average', 0):.1f}")
    
    # Get alerts
    alerts = monitor.get_alerts()
    if alerts:
        print("Alerts:")
        for alert in alerts:
            print(f"  - {alert}")
    else:
        print("No alerts")
        
    monitor.stop_monitoring()
    print("Performance monitoring test completed!")



