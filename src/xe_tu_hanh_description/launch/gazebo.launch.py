"""Mô phỏng xe trong Gazebo Harmonic với ros2_control + Ackermann.

ros2 launch xe_tu_hanh_description gazebo.launch.py [rviz:=true] [world:=empty.sdf] [headless:=false]

Lái xe (terminal khác):
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args \
    -p stamped:=true -r cmd_vel:=/ackermann_steering_controller/reference
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (AppendEnvironmentVariable, DeclareLaunchArgument,
                            IncludeLaunchDescription, RegisterEventHandler)
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import (Command, LaunchConfiguration, PythonExpression)
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    pkg = get_package_share_directory('xe_tu_hanh_description')
    xacro_file = os.path.join(pkg, 'urdf', 'xe_tu_hanh.urdf.xacro')
    rviz_file = os.path.join(pkg, 'rviz', 'xe_tu_hanh.rviz')
    gz_launch = os.path.join(get_package_share_directory('ros_gz_sim'),
                             'launch', 'gz_sim.launch.py')

    rviz = LaunchConfiguration('rviz')
    world = LaunchConfiguration('world')
    headless = LaunchConfiguration('headless')

    robot_description = ParameterValue(
        Command(['xacro ', xacro_file, ' sim_gz:=true']), value_type=str)

    # Gazebo cần tìm được package://xe_tu_hanh_description/meshes/...
    resource_path = AppendEnvironmentVariable(
        'GZ_SIM_RESOURCE_PATH', os.path.dirname(pkg))

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(gz_launch),
        launch_arguments={
            'gz_args': PythonExpression([
                "'-r -v 3 ' + ('-s ' if '", headless, "' == 'true' else '') + '",
                world, "'"]),
            'on_exit_shutdown': 'true',
        }.items())

    rsp = Node(package='robot_state_publisher', executable='robot_state_publisher',
               parameters=[{'robot_description': robot_description,
                            'use_sim_time': True}],
               output='screen')

    spawn = Node(package='ros_gz_sim', executable='create', output='screen',
                 arguments=['-topic', 'robot_description', '-name', 'xe_tu_hanh',
                            '-x', '0', '-y', '0', '-z', '0.02'])

    clock_bridge = Node(package='ros_gz_bridge', executable='parameter_bridge',
                        arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'],
                        output='screen')

    jsb_spawner = Node(package='controller_manager', executable='spawner',
                       arguments=['joint_state_broadcaster'], output='screen')

    ackermann_spawner = Node(
        package='controller_manager', executable='spawner', output='screen',
        arguments=['ackermann_steering_controller',
                   '--controller-ros-args',
                   '-r /ackermann_steering_controller/tf_odometry:=/tf'])

    rviz_node = Node(package='rviz2', executable='rviz2',
                     arguments=['-d', rviz_file, '-f', 'odom'],
                     parameters=[{'use_sim_time': True}],
                     condition=IfCondition(rviz), output='screen')

    return LaunchDescription([
        DeclareLaunchArgument('rviz', default_value='true'),
        DeclareLaunchArgument('world', default_value='empty.sdf'),
        DeclareLaunchArgument('headless', default_value='false',
                              description='true: chỉ chạy server Gazebo, không mở GUI'),
        resource_path,
        gazebo,
        clock_bridge,
        rsp,
        spawn,
        # Bật controller sau khi xe đã được spawn
        RegisterEventHandler(OnProcessExit(target_action=spawn,
                                           on_exit=[jsb_spawner])),
        RegisterEventHandler(OnProcessExit(target_action=jsb_spawner,
                                           on_exit=[ackermann_spawner])),
        rviz_node,
    ])
