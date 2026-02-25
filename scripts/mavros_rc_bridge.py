#!/usr/bin/env python3

import rospy
from std_msgs.msg import Float32MultiArray
from mavros_msgs.msg import OverrideRCIn

class MavrosRCBridge:
    def __init__(self):
        rospy.init_node('mavros_rc_bridge', anonymous=True)

        # Configuration parameters
        # List of RC numbers to invert (e.g., [1, 2, 3])
        self.reverse_channels = rospy.get_param('~reverse_channels', [])
        
        # RC PWM limits
        self.rc_min = 1000
        self.rc_mid = 1500
        self.rc_max = 2000

        # ROS Publishers and Subscribers
        # Publisher for MAVROS RC Override
        self.rc_pub = rospy.Publisher('/mavros/rc/override', OverrideRCIn, queue_size=10)
        
        # Subscriber to processed joystick channels
        self.channel_sub = rospy.Subscriber("joystick_channels", Float32MultiArray, self.channel_callback)

        rospy.loginfo("MAVROS RC Bridge Started. Reversed channels: %s", str(self.reverse_channels))

    def channel_callback(self, msg):
        # msg.data format: [Mode, Axis0, Axis1, ..., Button0, ...]
        if len(msg.data) < 2:
            return

        # Initialize OverrideRCIn message with "No Change" (65535)
        rc_msg = OverrideRCIn()
        rc_msg.channels = [OverrideRCIn.CHAN_NOCHANGE] * 18
        
        # 1. Map Mode to RC10 (Index 9)
        current_mode = int(msg.data[0])
        # Modes: 0 -> 1000, 1 -> 1500, 2 -> 2000
        rc_msg.channels[9] = 1000 + (current_mode * 500)

        # 2. Extract and map Joystick Axes (starting from RC1)
        joy_inputs = msg.data[1:] # joy_inputs[0] is Axis 0
        
        # We only override the first 8 analog-style inputs (axes/sticks)
        # to prevent filling all 18 channels with button data.
        for i, val in enumerate(joy_inputs):
            if i >= 8: break # Process only first 8 inputs
            
            rc_num = i + 1 # RC1, RC2...
            target_idx = i
            
            # Skip RC10 as it's reserved for Mode
            if target_idx == 9:
                continue
            
            # Apply channel reversing if requested
            if rc_num in self.reverse_channels:
                val = val * -1.0

            # Convert -1.0/1.0 range to 1000-2000 PWM
            pwm = int(1500 + (val * 500))
            
            # Constrain to valid PWM range
            pwm = max(self.rc_min, min(self.rc_max, pwm))
            rc_msg.channels[target_idx] = pwm

        self.rc_pub.publish(rc_msg)

if __name__ == '__main__':
    try:
        MavrosRCBridge()
        rospy.spin()
    except rospy.ROSInterruptException:
        pass
