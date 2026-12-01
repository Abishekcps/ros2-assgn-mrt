import math
import time
import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer, GoalResponse, CancelResponse
from geometry_msgs.msg import Twist
from std_msgs.msg import Float32MultiArray, String
from mars_msgs.msg import RoverOdometry
from mars_msgs.action import DriveTo
from rclpy.executors import MultiThreadedExecutor
class NavigatorNode(Node):
    def __init__(self):
        super().__init__('navigator_node')
        
        self.x = 0.0
        self.y = 0.0
        self.heading = 0.0
        self.battery = 100.0
        self.health = "HEALTHY"
        self.current_mode = "AUTO"

        self.cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.create_subscription(RoverOdometry, 'rover/odom', self.on_odom, 10)
        self.create_subscription(Float32MultiArray, 'rover/power', self.on_power, 10)
        self.create_subscription(String, 'rover/health', self.on_health, 10)
        self.create_subscription(String, 'rover/current_mode', self.on_mode, 10)

      
        self._action_server = ActionServer(
            self,
            DriveTo,
            '/rover/drive_to',
            execute_callback=self.execute_callback,
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback
        )
        self.get_logger().info("Navigator Node (Action Server) is ready.")

    def on_odom(self, msg):
        self.x = msg.x
        self.y = msg.y
        self.heading = msg.heading

    def on_power(self, msg):
        self.battery = msg.data[0]

    def on_health(self, msg):
        self.health = msg.data
        
    def on_mode(self, msg):
        self.current_mode = msg.data


    def goal_callback(self, goal_request):
        self.get_logger().info('Received a goal request!')
        

        if self.current_mode != "MISSION":
            self.get_logger().warn(f'Rejected: Mode is {self.current_mode}, must be MISSION')
            return GoalResponse.REJECT
            
        return GoalResponse.ACCEPT

    def cancel_callback(self, goal_handle):
        self.get_logger().info('Received cancel request!')
        return CancelResponse.ACCEPT

    def execute_callback(self, goal_handle):
        self.get_logger().info('Executing goal...')
        

        target_x = goal_handle.request.x
        target_y = goal_handle.request.y
        tolerance = goal_handle.request.tolerance
        
        start_battery = self.battery
        result = DriveTo.Result()
        feedback = DriveTo.Feedback()
        

        while rclpy.ok():
            

            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                self.stop_rover()
                result.reached = False
                return result
                

            if self.health == "CRITICAL" or self.health == "OVERHEAT":
                self.get_logger().error(f'Aborting! Health is {self.health}')
                goal_handle.abort()
                self.stop_rover()
                result.reached = False
                return result


            dx = target_x - self.x
            dy = target_y - self.y
            distance = math.hypot(dx, dy)
            

            if distance <= tolerance:
                self.get_logger().info('Goal reached!')
                goal_handle.succeed()
                self.stop_rover()
                result.reached = True
                result.final_error = float(distance)
                result.battery_used = float(start_battery - self.battery)
                return result


            angle_to_goal = math.atan2(dy, dx)
            angle_diff = angle_to_goal - self.heading

            angle_diff = math.atan2(math.sin(angle_diff), math.cos(angle_diff))

            msg = Twist()
            if abs(angle_diff) > 0.1:

                msg.linear.x = 0.0
                msg.angular.z = 0.5 if angle_diff > 0 else -0.5
            else:
                msg.linear.x = 0.5
                msg.angular.z = 0.0
                
            self.cmd_pub.publish(msg)


            feedback.distance_remaining = float(distance)
            feedback.battery_pct = float(self.battery)
            goal_handle.publish_feedback(feedback)
            
            time.sleep(0.5) # 2 Hz

        return result

    def stop_rover(self):
        msg = Twist()
        msg.linear.x = 0.0
        msg.angular.z = 0.0
        self.cmd_pub.publish(msg)

def main():
    rclpy.init()
    node = NavigatorNode()
    executor = MultiThreadedExecutor()
    executor.add_node(node)
    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()

if __name__ == '__main__':
    main()
