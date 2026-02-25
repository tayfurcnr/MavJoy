#!/usr/bin/env python3

import rospy
from sensor_msgs.msg import Joy
from std_msgs.msg import Float32MultiArray

class JoystickMapper:
    def __init__(self):
        rospy.init_node('joystick_mapper', anonymous=True)

        # Configuration parameters
        self.mode_button_idx = rospy.get_param('~mode_button_idx', 0)
        
        # State variables
        self.current_mode = 0  # Modes: 0, 1, 2
        self.num_modes = 3
        self.prev_button_state = 0
        self.prev_axes = None
        self.prev_buttons = None

        # ROS Publishers and Subscribers
        self.joy_sub = rospy.Subscriber("joy", Joy, self.joy_callback)
        self.channel_pub = rospy.Publisher("joystick_channels", Float32MultiArray, queue_size=10)

        rospy.loginfo("Joystick Mapper started. Mode: %d", self.current_mode)

    def joy_callback(self, data):
        # 1. Handle Mode Switching logic
        # Check for rising edge on the mode button
        if data.buttons[self.mode_button_idx] == 1 and self.prev_button_state == 0:
            self.current_mode = (self.current_mode + 1) % self.num_modes
            rospy.loginfo("Mode changed to: %d", self.current_mode)
        
        self.prev_button_state = data.buttons[self.mode_button_idx]

        # 2. Combine Mode and Axis data into a single array
        # Format: [Mode, Axis0, Axis1, Axis2, ..., Button0, Button1, ...]
        channels = [float(self.current_mode)]
        channels.extend(list(data.axes))
        channels.extend([float(b) for b in data.buttons])

        msg = Float32MultiArray()
        
        # 3. Logging for feedback (only on significant change)
        if self.prev_axes is None:
            self.prev_axes = list(data.axes)
        else:
            for i, val in enumerate(data.axes):
                if abs(val - self.prev_axes[i]) > 0.1: # Sensitivity threshold
                    rospy.loginfo("Axis %d changed to: %.2f", i + 1, val)
                    self.prev_axes = list(data.axes)
                    break

        # Log button changes for debugging
        if self.prev_buttons is None:
            self.prev_buttons = list(data.buttons)
        else:
            for i, val in enumerate(data.buttons):
                if val != self.prev_buttons[i]:
                    rospy.loginfo("Button %d changed to: %d", i, val)
                    self.prev_buttons = list(data.buttons)
                    break

        msg.data = channels
        self.channel_pub.publish(msg)

if __name__ == '__main__':
    try:
        JoystickMapper()
        rospy.spin()
    except rospy.ROSInterruptException:
        pass
