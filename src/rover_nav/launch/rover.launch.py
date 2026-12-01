from launch import LaunchDescription
from launch_ros.actions import Node, PushRosNamespace
from launch.actions import DeclareLaunchArgument, GroupAction
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    namespace = LaunchConfiguration('namespace')
    params_file = LaunchConfiguration('params_file')
    rover_id = LaunchConfiguration('rover_id')

    return LaunchDescription([
        DeclareLaunchArgument('namespace', default_value=''),
        DeclareLaunchArgument('params_file', default_value=''),
        DeclareLaunchArgument('rover_id', default_value='1'),

        GroupAction([
            PushRosNamespace(namespace),
            
            Node(package='rover_power', executable='power_node', parameters=[params_file], output='screen'),
            Node(package='rover_power', executable='health_node', output='screen'),
            Node(package='rover_power', executable='monitor_node', output='screen'),
            
            Node(package='rover_nav', executable='drive_node', parameters=[params_file], output='screen'),

            Node(package='rover_nav', executable='odom_node', parameters=[params_file, {'rover_id': rover_id}], output='screen'),
            Node(package='rover_nav', executable='navigator_node', output='screen'),
        ])
    ])
