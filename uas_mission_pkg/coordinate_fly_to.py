import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy

from std_msgs.msg import Bool
from geographic_msgs.msg import GeoPoint, GeoPoseStamped
from mavros_msgs.msg import State


class CoordinateFlyTo(Node):
    def __init__(self):
        super().__init__('coordinate_fly_to')

        self.current_state = State()
        self.has_coordinate = False
        self.target_lat = 0.0
        self.target_lon = 0.0
        self.target_alt = 0.0

        self.activated = False     

        qos_be = QoSProfile(depth=10, reliability=ReliabilityPolicy.BEST_EFFORT)

        self.create_subscription(GeoPoint, '/mission/coordinate', self.coordinate_cb, 10)
        self.create_subscription(Bool, '/mission/activate', self.activate_cb, 10)
        self.create_subscription(State, '/mavros/state', self.state_cb, qos_be)

        self.setpoint_pub = self.create_publisher(
            GeoPoseStamped, '/mavros/setpoint_position/global', 10
        )
        
        self.timer = self.create_timer(0.02, self.publish_setpoint)

        self.get_logger().info(
            'coordinate_fly_to ready - waiting for /mission/coordinate and /mission/activate'
        )

    def state_cb(self, msg: State):
        self.current_state = msg

    def coordinate_cb(self, msg: GeoPoint):
        self.target_lat = msg.latitude
        self.target_lon = msg.longitude
        self.target_alt = msg.altitude
        self.has_coordinate = True
        self.get_logger().info(
            f'Coordinate updated: lat={self.target_lat:.6f}, '
            f'lon={self.target_lon:.6f}, alt={self.target_alt:.1f}'
        )

    def activate_cb(self, msg: Bool):
        if not msg.data:
            self.get_logger().info('Received activate=false')
            return

        self.activated = True

        if not self.has_coordinate:
            self.get_logger().warn(
                'Activate received but no coordinate has been set yet - '
                'will start flying as soon as one arrives'
            )

    def publish_setpoint(self):
        if not (self.activated and self.has_coordinate):
            return
        
        msg = GeoPoseStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'map'
        msg.pose.position.latitude = self.target_lat
        msg.pose.position.longitude = self.target_lon
        msg.pose.position.altitude = self.target_alt
        msg.pose.orientation.x = 0.0
        msg.pose.orientation.y = 0.0
        msg.pose.orientation.z = 0.0
        msg.pose.orientation.w = 1.0
        self.setpoint_pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = CoordinateFlyTo()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()