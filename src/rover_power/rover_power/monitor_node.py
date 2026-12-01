import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray, String
from rclpy.qos import QoSProfile, DurabilityPolicy

class MonitorNode(Node):
    def __init__(self):
        super().__init__('monitor_node')
        
              
        qos_profile = QoSProfile(
            depth=10, 
            durability=DurabilityPolicy.TRANSIENT_LOCAL
        )
        

        self.sub_health = self.create_subscription(
            String, 
            'rover/health', 
            self.on_health, 
            qos_profile  
        )
        
        self.battery = 0.0
        self.temp = 0.0
        self.health = "UNKNOWN"

        self.sub_power = self.create_subscription(Float32MultiArray, 'rover/power', self.on_power, qos_profile)
        
        self.last_power_time = self.get_clock().now()
        self.last_health_time = self.get_clock().now()

        self.is_power_stale = False
        self.is_health_stale = False
        

        self.create_timer(0.5, self.check_stale)
        
    
    def check_stale(self):
        now = self.get_clock().now()
        
        power_elapsed = (now - self.last_power_time).nanoseconds / 1e9
        health_elapsed = (now - self.last_health_time).nanoseconds / 1e9
        
        timeout = 1.5 
        
        if power_elapsed > timeout:
            self.is_power_stale = True
            
        if health_elapsed > timeout:
            self.is_health_stale = True
            
        self.print_status()  

    def on_power(self, msg):
        self.battery = msg.data[0]
        self.temp = msg.data[1]
        
        self.last_power_time = self.get_clock().now()
        self.is_power_stale = False 
        self.print_status()

    def on_health(self, msg):
        self.health = msg.data
        
        
        self.last_health_time = self.get_clock().now()
        self.is_health_stale = False
        self.print_status()

    def print_status(self):
        if self.is_power_stale:
            power_str = "battery STALE | temp STALE"
        else:
            power_str = f"battery {self.battery:.1f}% | temp {self.temp:.1f} C"
            
        if self.is_health_stale:
            health_str = "health STALE"
        else:
            health_str = f"health {self.health}"
            
        
        print(f"[ROVER] {power_str} | {health_str}")
           

def main():
    rclpy.init()
    node = MonitorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()

if __name__ == '__main__':
    main()
