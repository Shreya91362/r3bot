from pathlib import Path
import xml.etree.ElementTree as ET

from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    package_dir = Path(__file__).resolve().parents[1]
    urdf_path = package_dir / "description" / "r3bot.urdf"
    controllers_path = package_dir / "config" / "controllers.yaml"

    robot = ET.parse(urdf_path).getroot()
    robot.find("./gazebo/plugin/parameters").text = str(controllers_path)
    robot_description = ET.tostring(robot, encoding="unicode")

    return LaunchDescription([
        ExecuteProcess(
            cmd=["gz", "sim", "-r", "-v", "3", "empty.sdf"],
            additional_env={"LIBGL_ALWAYS_SOFTWARE": "1"},
            output="screen",
        ),
        Node(
            package="ros_gz_bridge",
            executable="parameter_bridge",
            arguments=["/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock"],
            output="screen",
        ),
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            parameters=[{
                "use_sim_time": True,
                "robot_description": ParameterValue(
                    robot_description, value_type=str
                ),
            }],
            output="screen",
        ),
        Node(
            package="ros_gz_sim",
            executable="create",
            arguments=[
                "-world", "empty",
                "-name", "r3bot",
                "-topic", "/robot_description",
            ],
            output="screen",
        ),
        Node(
            package="controller_manager",
            executable="spawner",
            arguments=[
                "joint_state_broadcaster",
                "arm_position_controller",
                "-c", "/controller_manager",
                "--controller-manager-timeout", "60",
            ],
            output="screen",
        ),
    ])