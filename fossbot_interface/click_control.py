import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge
import cv2










class ClickControl(Node):
    def __init__(self):
        super().__init__('click_control')
        self.declare_parameter('image_topic', "/camera/image_raw")
        self.declare_parameter('linear_speed', 0.2)
        self.declare_parameter('move_duration', 2.0)
        self.image_topic = self.get_parameter('image_topic').value
        self.linear_speed = self.get_parameter('linear_speed').value
        self.move_duration = self.get_parameter('move_duration').value
        self.control_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.create_subscription(Image ,self.image_topic, self.image_callback, 10)
        self.bridge = CvBridge()
        self.image_height = None
        self.stop_timer = None
        self.window_name = "Fossbot - move on click"
        cv2.namedWindow(self.window_name)
        cv2.setMouseCallback(self.window_name, self.mouse_callback)




    def image_callback(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        self.image_height, image_length, _ = frame.shape
        cv2.line(frame, (0, self.image_height//2), (image_length, self.image_height//2), (0, 0, 255), 2)
        cv2.imshow(self.window_name, frame)
        cv2.waitKey(1)

    def mouse_callback(self, event, x, y, flags, param):
        if event != cv2.EVENT_LBUTTONDOWN or self.image_height is None:
            return
        
        if y <= self.image_height/2 :
            speed = self.linear_speed
            message = f"The robot goes forward at {speed} m/s"
        elif y > self.image_height/2 :
            speed = -self.linear_speed
            message = f"The robot goes backward at {speed} m/s" 

        twist = Twist()
        twist.linear.x = speed
        self.control_pub.publish(twist)
        self.get_logger().info(message)
        if self.stop_timer is not None:
            self.stop_timer.cancel()
            self.stop_timer = None
      
        self.stop_timer = self.create_timer(self.move_duration, self.stop_robot)

    def stop_robot(self):
        self.stop_timer.cancel()
        self.stop_timer = None
        twist = Twist()
        self.control_pub.publish(twist)
        self.get_logger().info("The robot has been stopped")



def main():
    rclpy.init()
    node = ClickControl()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("The click control is interrupted")
    finally:
        twist = Twist()
        node.control_pub.publish(twist)
        node.destroy_node()
        cv2.destroyAllWindows()
        rclpy.shutdown()     

if __name__ == '__main__':
    main()
