import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

def generate_launch_description():
    rover_launch_path = os.path.join(
        get_package_share_directory('rover_nav'),
        'launch',
        'rover.launch.py'
    )
    
    params_file = os.path.join(
        get_package_share_directory('rover_nav'),
        'config',
        'rover_params.yaml'
    )

    return LaunchDescription([
        
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(rover_launch_path),
            launch_arguments={
                'namespace': 'r1',
                'params_file': params_file,
                'rover_id': '1'
            }.items()
        ),
        
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(rover_launch_path),
            launch_arguments={
                'namespace': 'r2',
                'params_file': params_file,
                'rover_id': '2'
            }.items()
        )
    ])
