import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray, String
from rclpy.qos import QoSProfile, DurabilityPolicy

class HealthNode(Node):
    def __init__(self):
        super().__init__('health_node')
        
        qos_profile = QoSProfile(
            depth=10, 
            durability=DurabilityPolicy.TRANSIENT_LOCAL
        )
        
       

        self.sub = self.create_subscription(Float32MultiArray, 'rover/power', self.on_power, qos_profile)
        
       
        self.last_health = "UNKNOWN"

    def on_power(self, msg):
        battery = msg.data[0]
        temperature = msg.data[1]

        # Standard thresholds
        if temperature > 70.0:
            health = "OVERHEAT"
        elif battery > 40.0:
            health = "HEALTHY"
        elif battery >= 15.0:
            health = "WARNING"
        else:
            health = "CRITICAL"
            
        if self.last_health == "WARNING" and 40.0 < battery <= 43.0:
            health = "WARNING"
        if health != self.last_health:
            out = String()
            out.data = health
            self.pub.publish(out)
            
            self.get_logger().info(f'Health changed to: {health}')
            
            self.last_health = health

def main():
    rclpy.init()
    node = HealthNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()

if __name__ == '__main__':
    main()
