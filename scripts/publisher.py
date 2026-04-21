#!/usr/bin/env python3
# A simple ROS2 Publisher

import rclpy 
from rclpy.node import Node

from std_msgs.msg import String 

import serial

class SimplePublisher(Node): 

    def __init__(self):
        super().__init__("simple_publisher") 

        try:
            self.ser = serial.Serial('/dev/ttyUno', baudrate=9600)
            self.get_logger().info("Serial port opened succesfully.")
        except Exception as e:
            self.get_logger().error(f"Failed to open serial: {e}")
            self.ser = None

        self.my_publisher = self.create_publisher(
            msg_type=String,
            topic="tactile",
            qos_profile=10,
        ) 

        publish_rate = 100 # Hz
        self.timer = self.create_timer(
            timer_period_sec=1/publish_rate, 
            callback=self.timer_callback
        ) 

        self.get_logger().info(
            f"The '{self.get_name()}' node is initialised." 
        )

    def timer_callback(self): 
        # ros_time = self.get_clock().now().seconds_nanoseconds()

        if self.ser is None:
            return 
        
        try:
            line = self.ser.readline().decode().strip()
            parts = line.split(',')

            if len(parts) == 9:
                data = list(map(int, parts))

                topic_msg = String()
                topic_msg.data = str(data)

                self.my_publisher.publish(topic_msg)
                self.get_logger().info(f"Publishing: '{topic_msg.data}'")

        except Exception as e:
            self.get_logger().warn(f"Serial read error: {e}")


def main(args=None): 
    rclpy.init(args=args)
    my_simple_publisher = SimplePublisher()
    rclpy.spin(my_simple_publisher)
    my_simple_publisher.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__': 
    main()