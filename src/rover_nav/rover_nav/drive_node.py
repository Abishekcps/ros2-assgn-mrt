import random
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import String
from mars_msgs.srv import SetMode 
class DriveNode(Node):
    def __init__(self):
        super().__init__('drive_node')
        self.declare_parameter('max_speed', 3.0)
        self.max_speed = self.get_parameter('max_speed').get_parameter_value().double_value
        
        self.current_health = "HEALTHY"
        self.mode = "AUTO" 
        self.v = 0.0
        self.w = 0.0
        self.mode_pub = self.create_publisher(String, 'rover/current_mode', 10)

        self.pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.create_subscription(String, 'rover/health', self.on_health, 10)
        
        self.create_timer(0.1, self.publish_cmd)
        self.create_timer(3.0, self.pick_random)
        self.srv = self.create_service(SetMode, 'rover/set_mode', self.handle_set_mode)
        

    def on_health(self, msg):
        self.current_health = msg.data
    def handle_set_mode(self, request, response):
        requested_mode = request.mode
        if requested_mode == "MISSION":
            if self.current_health in ["CRITICAL", "OVERHEAT"]:
                response.accepted = False
                response.reason = f"Cannot enter MISSION. Health is {self.current_health}"
                self.get_logger().warn(response.reason)
                return response
                
        
        self.mode = requested_mode
        mode_msg = String()
        mode_msg.data = self.mode
        self.mode_pub.publish(mode_msg)
        response.accepted = True
        response.reason = f"Mode changed to {requested_mode}"
        self.get_logger().info(f'Mode changed to {requested_mode}')
        
        return response

    def pick_random(self):
      if self.mode == "AUTO":
     
        self.v = random.uniform(0.0, self.max_speed)
        self.w = random.uniform(-0.5, 0.5)

    def publish_cmd(self):
        if self.mode == "MISSION":
            return
        if self.mode == "HOLD":
            v_cmd = 0.0
            w_cmd = 0.0
        else:
            if self.current_health == "HEALTHY":
                scale = 1.0
            elif self.current_health == "WARNING":
                scale = 0.5
            else:
                scale = 0.0
                
            v_cmd = self.v * scale
            w_cmd = self.w * scale

        msg = Twist()
        msg.linear.x = v_cmd
        msg.angular.z = w_cmd
        self.pub.publish(msg)
def main():
    rclpy.init()
    node = DriveNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
