# ROS 2 Setup Guide

This guide will walk you through setting up the Robot Operating System 2 (ROS 2) for use with the Physical AI & Humanoid Robotics examples.

## Prerequisites

Before installing ROS 2, ensure you have:
- Ubuntu 22.04 LTS (Jammy Jellyfish) or Windows 10/11 with WSL2
- At least 5GB of free disk space
- A reasonably modern computer (4+ cores, 8GB+ RAM recommended)

## Installation

### On Ubuntu

1. Set locale:
   ```bash
   locale  # check for UTF-8
   sudo apt update && sudo apt install locales
   sudo locale-gen en_US.UTF-8
   ```

2. Add ROS 2 apt repository:
   ```bash
   sudo apt update && sudo apt install curl gnupg
   curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.asc | sudo apt-key add -
   sudo sh -c 'echo "deb [arch=$(dpkg --print-architecture)] http://packages.ros.org/ros2/ubuntu $(lsb_release -cs) main" > /etc/apt/sources.list.d/ros2-latest.list'
   sudo apt update
   ```

3. Install ROS 2 Humble Hawksbill:
   ```bash
   sudo apt install ros-humble-desktop
   ```

4. Install colcon for building packages:
   ```bash
   sudo apt install python3-colcon-common-extensions
   ```

### On Windows

For Windows users, we strongly recommend using Windows Subsystem for Linux (WSL2) with Ubuntu 22.04 and following the Ubuntu installation instructions.

## Environment Setup

After installation, source the ROS 2 environment:

```bash
source /opt/ros/humble/setup.bash
```

To automatically source the environment in new terminals, add this line to your `~/.bashrc` file:
```bash
echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
```

## Hello World Example

To verify your installation, try running the basic talker/listener example:

1. Open a terminal and source the environment
2. Run the listener in the background: `ros2 run demo_nodes_cpp listener &`
3. Run the talker in the foreground: `ros2 run demo_nodes_cpp talker`

## Resources

- [Official ROS 2 Humble Documentation](https://docs.ros.org/en/humble/)
- [ROS 2 Tutorials](https://docs.ros.org/en/humble/Tutorials.html)
- [Robotics Stack Exchange](https://robotics.stackexchange.com/) for troubleshooting help