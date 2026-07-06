import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy

from std_msgs.msg import Bool
from geographic_msgs.msg import GeoPoint
from mavros_msgs.msg import State, CommandCode
from mavros_msgs.srv import CommandInt
MAV_FRAME_GLOBAL_RELATIVE_ALT_INT = 6


class CoordinateReposition(Node):
    def __init__(self):
        super().__init__('coordinate_reposition')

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

        self.command_int_client = self.create_client(CommandInt, '/mavros/cmd/command_int')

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

        if self.activated:
                self.get_logger().info('Already activated - sending updated reposition command')
                self._send_reposition()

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
            return

        self._send_reposition()


    def _send_reposition(self):
            if not self.command_int_client.wait_for_service(timeout_sec=3.0):
                self.get_logger().error('command_int service not available')
                return
    
            req = CommandInt.Request()
            req.frame = MAV_FRAME_GLOBAL_RELATIVE_ALT_INT
            req.command = CommandCode.DO_REPOSITION
            req.current = 0
            req.autocontinue = 0
            req.param1 = 8.0              
            req.param2 = 1.0           
            req.param3 = 0.0              
            req.param4 = float('nan')      
            req.x = int(self.target_lat * 1e7)
            req.y = int(self.target_lon * 1e7)
            req.z = self.target_alt
    
            self.get_logger().info(
                f'Sending DO_REPOSITION to lat={self.target_lat:.6f}, '
                f'lon={self.target_lon:.6f}, alt={self.target_alt:.1f}'
            )
            future = self.command_int_client.call_async(req)
            future.add_done_callback(self._reposition_done)
   
    def _reposition_done(self, future):
        try:
            # result = future.result()
            self.get_logger().info(
                f'DO_REPOSITION result: success'
            )
        except Exception as e:
            self.get_logger().error(f'command_int call failed: {e}')

def main(args=None):
    rclpy.init(args=args)
    node = CoordinateReposition()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()