# xe_tu_hanh_description

Xe RC 4WD kiểu Ackermann (wheelbase 0,26 m, track 0,17 m, bánh r = 0,05 m, lái ±30°).
Mesh lấy từ `RC_4WD_ROS2.FCStd` (thư mục dự án `xe tự hành/ros2_model/meshes`).

## Cài gói cần cho Gazebo + ros2_control
```bash
sudo apt update
sudo apt install ros-jazzy-gz-ros2-control ros-jazzy-ros2-controllers ros-jazzy-ros2-control ros-jazzy-ros2controlcli
```

## Build
```bash
cd ~/xe_tu_hanh_ws
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
source install/setup.bash
```

## Xem trong RViz 
```bash
ros2 launch xe_tu_hanh_description display.launch.py
```

## Mô phỏng Gazebo Harmonic
```bash
ros2 launch xe_tu_hanh_description gazebo.launch.py          # rviz:=false headless:=true world:=empty.sdf
```
Terminal khác, lái bằng bàn phím:
```bash
source ~/xe_tu_hanh_ws/install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true -r cmd_vel:=/ackermann_steering_controller/reference
```
Hoặc gửi lệnh trực tiếp:
```bash
ros2 topic pub -r 20 /ackermann_steering_controller/reference geometry_msgs/msg/TwistStamped "{twist: {linear: {x: 0.5}, angular: {z: 0.8}}}"
```

## Cấu trúc
- `urdf/xe_tu_hanh.urdf.xacro`: link/khớp, quán tính, collision hình cơ bản, khối `ros2_control` (bật bằng `sim_gz:=true`).
- `config/ackermann_controllers.yaml`: `joint_state_broadcaster` + `ackermann_steering_controller`; odom publish TF `odom -> base_footprint`.
- `launch/display.launch.py`, `launch/gazebo.launch.py`, `rviz/xe_tu_hanh.rviz`.

Lưu ý: file `.py` phải là LF. Nếu sửa trên Windows, chạy `sed -i 's/\r$//' launch/*.py`.
