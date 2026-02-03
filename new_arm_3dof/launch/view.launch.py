from launch import LaunchDescription
from launch.actions import ExecuteProcess, SetEnvironmentVariable, TimerAction
from launch_ros.actions import Node
from launch.substitutions import Command, PathJoinSubstitution, FindExecutable
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg_share = FindPackageShare('new_arm_3dof')
    urdf_file = PathJoinSubstitution([pkg_share, 'urdf', 'new_arm_3dof.xacro'])

    return LaunchDescription([
        SetEnvironmentVariable(
            name='IGN_GAZEBO_RESOURCE_PATH',
            value=['/home/unknownlegend/ros2_ws/install/new_arm_3dof/share']
        ),

        # ExecuteProcess( 
        #     cmd=['ign', 'gazebo', '-v', '4', '-r', 'empty.sdf'],
        #     output='screen'
        # ),

        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            output='screen',
            parameters=[{'robot_description': Command([FindExecutable(name='xacro'), ' ', urdf_file])}]
        ),

        ExecuteProcess(
            cmd=['ros2', 'run', 'ros_gz_sim', 'create', '-topic', 'robot_description', '-name', 'new_arm_3dof'],
            output='screen'
        ),

        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            output='screen'
        ),

        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=[
                '-d',
                PathJoinSubstitution([
                    pkg_share,
                    'rviz',
                    'default.rviz'
                ])
            ],
            output='screen'
        ),


        Node(
            package='controller_manager',
            executable='ros2_control_node',
            parameters=[
                {'use_sim_time': True},
                PathJoinSubstitution([pkg_share, 'config', 'arm_controllers.yaml']),
                {'robot_description': Command([FindExecutable(name='xacro'), ' ', urdf_file])}
            ],
            output='screen'
        ),

        TimerAction(
            period=3.0,
            actions=[
                ExecuteProcess(
                    cmd=['ros2', 'control', 'load_controller', '--set-state', 'active', 'joint_state_broadcaster'],
                    output='screen'
                ),
                ExecuteProcess(
                    cmd=['ros2', 'control', 'load_controller', '--set-state', 'active', 'joint_trajectory_controller'],
                    output='screen'
                )
            ]
        )
    ])
