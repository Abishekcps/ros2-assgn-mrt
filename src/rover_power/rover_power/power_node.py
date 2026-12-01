import random
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray
from geometry_msgs.msg import Twist

class PowerNode(Node):
    def __init__(self):
        super().__init__('power_node')
        
        self.declare_parameter('publish_hz', 3.0)
        self.declare_parameter('drain_coeff', 0.7)
        
        hz = self.get_parameter('publish_hz').get_parameter_value().double_value
        self.drain_coeff = self.get_parameter('drain_coeff').get_parameter_value().double_value

        self.battery = 100.0
        self.temperature = 20.0
        self.current_linear_x = 0.0
        self.last_time = self.get_clock().now()

        self.pub = self.create_publisher(Float32MultiArray, 'rover/power', 10)
        self.create_subscription(Twist, 'cmd_vel', self.on_cmd_vel, 10)
        self.timer = self.create_timer(1.0 / hz, self.tick)

    def on_cmd_vel(self, msg):
        self.current_linear_x = msg.linear.x

    def tick(self):
        current_time = self.get_clock().now()
        dt = (current_time - self.last_time).nanoseconds / 1e9
        self.last_time = current_time

        base_drain = 0.05
        driving_drain = self.drain_coeff * abs(self.current_linear_x)
        drain_rate = base_drain + driving_drain

        if self.temperature < 0.0 or self.temperature > 60.0:
            drain_rate *= 1.5

        self.battery = max(0.0, self.battery - (drain_rate * dt))

        self.temperature += random.uniform(-0.5, 0.5)
        self.temperature = max(-20.0, min(80.0, self.temperature))

        msg = Float32MultiArray()
        msg.data = [float(self.battery), float(self.temperature), float(drain_rate)]
        self.pub.publish(msg)

        self.get_logger().info(f'battery={self.battery:.1f}% temp={self.temperature:.1f}C drain={drain_rate:.2f}%/s')

def main():
    rclpy.init()
    node = PowerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
