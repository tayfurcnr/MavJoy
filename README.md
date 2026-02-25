# MavJoy: Joystick to MAVROS RC Bridge

**MavJoy** is a ROS-based bridge that allows you to control a drone (in Gazebo or real hardware) using a USB joystick or radio transmitter (like FrSky Taranis). It maps joystick axes to MAVROS RC Override channels with built-in mode switching and channel reversing support.

## 📋 System Requirements
- **OS:** Linux (Ubuntu 20.04 recommended)
- **ROS:** Noetic Ninjemys
- **Python:** 3.8+
- **Hardware:** USB Joystick / RC Transmitter in Joystick mode

### Dependencies
| Package | Version | Description |
| :--- | :--- | :--- |
| `ros-noetic-joy` | 1.15.1 | Joystick hardware driver |
| `ros-noetic-mavros` | 1.20.1 | MAVLink/ROS bridge |
| `ros-noetic-mavros-msgs` | 1.20.1 | MAVROS message definitions |

## 🚀 Installation & Setup

### 1. Install System Dependencies
```bash
sudo apt-get update
sudo apt-get install ros-noetic-joy ros-noetic-mavros ros-noetic-mavros-msgs ros-noetic-sensor-msgs ros-noetic-std-msgs
```

### 2. Create Workspace and Clone
```bash
# Create a catkin workspace if you don't have one
mkdir -p ~/catkin_ws/src
cd ~/catkin_ws/src

# Clone/Copy the mavjoy package into src directory
# After copying, build the workspace:
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

## 🎮 Usage

### 1. Launching the Bridge
Ensure your joystick is plugged in and recognized as `/dev/input/js0`.
```bash
roslaunch mavjoy joystick.launch
```

### 2. Verification
Monitor the data being sent to the drone:
```bash
rostopic echo /mavros/rc/override
```
You should see PWM values (1000-2000) on Channels 1-8 and 10. Unused channels will stay at `65535` (No Change).

### 3. Key Features
- **Mode Switching:** Use **Button 0** to toggle through 3 flight modes (mapped to **RC10**).
- **Channel Reversing:** Reverse any axis via launch argument:
  ```bash
  roslaunch mavjoy joystick.launch reverse_channels:="[3]"
  ```
- **1-Indexed Logging:** Real-time feedback in the terminal uses `Axis 1`, `Axis 2` etc., for easier debugging.

## 🔧 Configuring Different Controllers
If you use a different controller (Xbox, PS4, etc.):

1. **Find Device ID:** `ls /dev/input/by-id/`
2. **Launch with Device Path:** 
   ```bash
   roslaunch mavjoy joystick.launch joy_dev:="/dev/input/by-id/YOUR_DEVICE"
   ```
3. **Identify Axes:** Run `rostopic echo /joy` while moving sticks to verify which axis corresponds to which RC channel.

---
> [!IMPORTANT]
> Always verify stick directions in a ground control station (QGroundControl/Mission Planner) before attempting a real flight.
