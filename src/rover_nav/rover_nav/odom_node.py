import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from mars_msgs.msg import RoverOdometry
from rcl_interfaces.msg import SetParametersResult
class OdomNode(Node):
    def __init__(self):
        super().__init__('odom_node')
        
     
        self.declare_parameter('speed_limit', 2.5)
        self.declare_parameter('rover_id', 849)
        self.declare_parameter('odom_hz', 1.0)

       
        self.speed_limit = self.get_parameter('speed_limit').get_parameter_value().double_value
        self.rover_id = self.get_parameter('rover_id').get_parameter_value().integer_value
        odom_hz = self.get_parameter('odom_hz').get_parameter_value().double_value

        
        self.sub = self.create_subscription(Twist, 'cmd_vel', self.on_cmd, 10)
        self.pub = self.create_publisher(RoverOdometry, 'rover/odom', 10)
        
       
        self.x = 0.0
        self.y = 0.0
        self.heading = 0.0
        self.v = 0.0
        self.w = 0.0
        self.add_on_set_parameters_callback(self.parameter_callback)
        
       
        self.publish_timer = self.create_timer(1.0 / odom_hz, self.publish_odom)
        self.update_timer = self.create_timer(0.05, self.update_odom)

    def on_cmd(self, msg):
        self.v = msg.linear.x
        self.w = msg.angular.z
        if self.v > self.speed_limit:
            self.get_logger().warn(f'Overspeed! {self.v:.2f} m/s')

    def update_odom(self):
        dt = 0.05 
        
       
        if abs(self.w) < 0.001: 
            
            self.x += self.v * math.cos(self.heading) * dt
            self.y += self.v * math.sin(self.heading) * dt
        else: 
            
            self.x += (self.v / self.w) * (math.sin(self.heading + self.w * dt) - math.sin(self.heading))
            self.y -= (self.v / self.w) * (math.cos(self.heading + self.w * dt) - math.cos(self.heading))


        self.heading += self.w * dt

        self.heading = math.atan2(math.sin(self.heading), math.cos(self.heading))

    def publish_odom(self):
        msg = RoverOdometry()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'odom'  
        
        msg.rover_id = self.rover_id
        msg.x = float(self.x)
        msg.y = float(self.y)
        msg.heading = float(self.heading)
        
        msg.velocity.linear.x = self.v
        msg.velocity.angular.z = self.w
        
        self.pub.publish(msg)
    def parameter_callback(self, params):
        for param in params:
            if param.name == 'speed_limit':
                self.speed_limit = param.value
                self.get_logger().info(f'Live update! Speed limit changed to {self.speed_limit}')
        return SetParametersResult(successful=True)

def main():
    rclpy.init()
    node = OdomNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()

if __name__ == '__main__':
    main()
