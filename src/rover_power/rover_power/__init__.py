import random
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray
class PowerNode(Node):
 def __init__(self):
  super().__init__('power_node')
  self.pub = self.create_publisher(Float32MultiArray, '/rover/power', 10)
  self.timer = self.create_timer(0.5, self.tick) # 2 Hz for now
  self.battery = 100.0
  self.temperature = 20.0
# TODO: decide the health string and publish it
 def tick(self):
# TODO: reduce battery by a small random amount, never below 0
# TODO: change temperature by a random step of at most 0.5,
# and keep it between -20 and 80
  msg = Float32MultiArray()
  msg.data = [self.battery, self.temperature]
  self.pub.publish(msg)
  self.get_logger().info(f'battery={self.battery:.1f}% temp={self.
 temperature:.1f}C')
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
