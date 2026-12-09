# xe_tu_hanh: mô phỏng xe tự hành

Workspace ROS 2 Jazzy cho xe: mô hình URDF dựng từ FreeCAD, hiển thị trong RViz và mô phỏng lái được trong Gazebo Harmonic bằng ros2_control.

| Thông số xe | Giá trị |
| --- | --- |
| Wheelbase (trục trước–sau) | 0,26 m |
| Track (tâm hai bánh cùng trục) | 0,17 m |
| Bán kính / bề rộng bánh | 0,05 m / 0,04 m |
| Góc lái tối đa | ±30° |
| Khối lượng | 2,5 kg |
| Kéo / lái | 2 bánh sau kéo, 2 bánh trước lái |

## Cấu trúc

```text
xe_tu_hanh_ws/                     (gốc repo = gốc workspace)
├── .gitignore                     bỏ qua build/ install/ log/
├── README.md
└── src/xe_tu_hanh_description/
    ├── CMakeLists.txt             cài các thư mục vào share/
    ├── package.xml                tên package + gói phụ thuộc
    ├── urdf/xe_tu_hanh.urdf.xacro mô hình xe, khối ros2_control
    ├── meshes/*.stl               4 mesh từ FreeCAD (đơn vị mm)
    ├── config/ackermann_controllers.yaml
    ├── launch/display.launch.py   xem xe trong RViz
    ├── launch/gazebo.launch.py    mô phỏng Gazebo + controller
    └── rviz/xe_tu_hanh.rviz
```

## Yêu cầu

- Windows 10 (bản 19044 trở lên) hoặc 11, có WSL 2 + WSLg; hoặc máy Ubuntu 24.04 cài thẳng.
- Ubuntu 24.04 LTS (Noble), ROS 2 Jazzy, Gazebo Harmonic.
- Khoảng 10 GB ổ đĩa trống.

Từ bước 2 trở đi, mọi lệnh chạy trong **terminal Ubuntu**, không chạy trong PowerShell.

## 1. Cài WSL và Ubuntu 24.04 (bỏ qua nếu đã dùng Ubuntu)

Trong PowerShell chạy bằng quyền Administrator:

```powershell
wsl --install -d Ubuntu-24.04
```

Khởi động lại máy nếu được yêu cầu, mở ứng dụng **Ubuntu 24.04**, tạo tên người dùng và mật khẩu Linux. Nếu WSL đã có sẵn, chạy `wsl --update` để có WSLg. Kiểm tra bằng `wsl -l -v`: cột `VERSION` phải là `2`.

## 2. Cài ROS 2 Jazzy

Theo [hướng dẫn chính thức](https://github.com/ros2/ros2_documentation/blob/jazzy/source/Installation/Ubuntu-Install-Debs.rst):

```bash
sudo apt install -y software-properties-common
sudo add-apt-repository -y universe

sudo apt update && sudo apt install -y curl
export ROS_APT_SOURCE_VERSION=$(curl -fsSL -o /dev/null -w '%{url_effective}' https://github.com/ros-infrastructure/ros-apt-source/releases/latest | awk -F/ '{print $NF}')
curl -L -o /tmp/ros2-apt-source.deb "https://github.com/ros-infrastructure/ros-apt-source/releases/download/${ROS_APT_SOURCE_VERSION}/ros2-apt-source_${ROS_APT_SOURCE_VERSION}.$(. /etc/os-release && echo ${UBUNTU_CODENAME:-${VERSION_CODENAME}})_all.deb"
sudo dpkg -i /tmp/ros2-apt-source.deb

sudo apt update && sudo apt full-upgrade -y
sudo apt install -y ros-jazzy-desktop ros-dev-tools
```

Kiểm tra: `source /opt/ros/jazzy/setup.bash && ros2 --help`.

## 3. Cài các gói cho dự án

```bash
sudo apt install -y git unzip \
  ros-jazzy-ros-gz ros-jazzy-gz-ros2-control \
  ros-jazzy-ros2-control ros-jazzy-ros2-controllers ros-jazzy-ros2controlcli \
  ros-jazzy-xacro ros-jazzy-joint-state-publisher-gui ros-jazzy-teleop-twist-keyboard
```

| Gói | Dùng để |
| --- | --- |
| `ros-jazzy-ros-gz` | Gazebo Harmonic + cầu nối ROS–Gazebo |
| `ros-jazzy-gz-ros2-control` | ros2_control điều khiển khớp trong Gazebo |
| `ros-jazzy-ros2-control` | `controller_manager`, `spawner` |
| `ros-jazzy-ros2-controllers` | `ackermann_steering_controller`, `joint_state_broadcaster` |
| `ros-jazzy-ros2controlcli` | lệnh `ros2 control ...` |
| `ros-jazzy-xacro` | dịch `.xacro` ra URDF |
| `ros-jazzy-joint-state-publisher-gui` | thanh trượt khớp trong RViz |
| `ros-jazzy-teleop-twist-keyboard` | lái xe bằng bàn phím |

## 4. Tải code và build

Repo là public, nên máy nào cũng tải được mà không cần tài khoản GitHub. Chọn một trong hai cách:

**Cách A: git clone (nên dùng, sau này `git pull` để cập nhật)**

```bash
git config --global core.autocrlf input
git clone https://github.com/mikebeolt-coder/xe_tu_hanh.git ~/xe_tu_hanh_ws
```

**Cách B: tải file zip (không cần git)**

```bash
cd ~
wget https://github.com/mikebeolt-coder/xe_tu_hanh/archive/refs/heads/main.zip -O xe_tu_hanh.zip
unzip xe_tu_hanh.zip
mv xe_tu_hanh-main ~/xe_tu_hanh_ws
rm xe_tu_hanh.zip
```

Bản zip không có lịch sử git, nên không dùng được `git pull` / `git push`.

Sau khi tải, cài gói phụ thuộc và build:

```bash
sudo rosdep init        # chỉ chạy một lần trên mỗi máy
rosdep update
cd ~/xe_tu_hanh_ws
rosdep install --from-paths src --ignore-src --rosdistro jazzy -y

source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
```

Kết quả đúng: `Summary: 1 package finished`. Với `--symlink-install`, sửa xacro, yaml hay launch không cần build lại; chỉ build lại khi thêm file mới hoặc sửa `CMakeLists.txt` / `package.xml`.

Tự nạp môi trường ở mỗi terminal mới (làm một lần):

```bash
echo 'source /opt/ros/jazzy/setup.bash' >> ~/.bashrc
echo 'source ~/xe_tu_hanh_ws/install/setup.bash' >> ~/.bashrc
source ~/.bashrc
```

## 5. Chạy

Xem mô hình trong RViz (kéo thanh trượt để xoay bánh, khớp lái):

```bash
ros2 launch xe_tu_hanh_description display.launch.py
```

Mô phỏng trong Gazebo (terminal 1):

```bash
ros2 launch xe_tu_hanh_description gazebo.launch.py
```

| Tham số | Mặc định | Ý nghĩa |
| --- | --- | --- |
| `rviz:=false` | true | Không mở RViz |
| `headless:=true` | false | Chỉ chạy server vật lý, không mở cửa sổ Gazebo |
| `world:=<file.sdf>` | empty.sdf | Đổi thế giới mô phỏng |

Lái xe bằng bàn phím (terminal 2, bấm vào cửa sổ này trước khi gõ):

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -p stamped:=true -r cmd_vel:=/ackermann_steering_controller/reference
```

Phím: `i` tiến, `,` lùi, `u` / `o` rẽ trái / phải, `k` dừng, `q` / `z` tăng / giảm tốc. Xe tự dừng nếu 0,5 s không có lệnh mới.

Gửi lệnh cố định (tiến 0,5 m/s, quay 0,8 rad/s):

```bash
ros2 topic pub -r 20 /ackermann_steering_controller/reference geometry_msgs/msg/TwistStamped "{twist: {linear: {x: 0.5}, angular: {z: 0.8}}}"
```

Kiểm tra:

| Lệnh | Dùng để |
| --- | --- |
| `ros2 control list_controllers` | Hai controller phải ở trạng thái `active` |
| `ros2 topic echo /joint_states` | Góc, vận tốc 6 khớp |
| `ros2 topic echo /ackermann_steering_controller/odometry` | Vị trí, vận tốc ước lượng từ bánh |
| `ros2 run tf2_ros tf2_echo odom base_footprint` | Vị trí xe trong khung `odom` |
| `gz model -m xe_tu_hanh -p` | Vị trí thật của xe trong Gazebo |

## Cách hoạt động (tóm tắt)

```text
bàn phím -> TwistStamped (v, ω) -> ackermann_steering_controller
         -> góc lái (vị trí) + tốc độ bánh sau (vận tốc) -> gz_ros2_control -> Gazebo
Gazebo -> joint_state_broadcaster -> /joint_states -> robot_state_publisher -> /tf -> RViz
ackermann_steering_controller -> odometry + TF odom -> base_footprint -> RViz
```

Góc lái tương đương: δ = atan(L·ω / v), với L = 0,26 m. Bán kính quay nhỏ nhất ≈ 0,26 / tan 30° ≈ 0,45 m.

## Lỗi thường gặp

| Hiện tượng | Cách sửa |
| --- | --- |
| `Unable to locate package ros-jazzy-...` | Làm lại phần thêm kho gói ở bước 2, rồi `sudo apt update` |
| `rosdep init`: `default sources list file already exists` | Bỏ qua, chạy tiếp `rosdep update` |
| `git clone` báo `Repository not found` | Kiểm tra lại đường dẫn `https://github.com/mikebeolt-coder/xe_tu_hanh.git` |
| `git push` báo `Permission denied` hoặc hỏi mật khẩu | Cần đăng nhập tài khoản có quyền ghi (xem phần Cập nhật code) |
| `Package 'xe_tu_hanh_description' not found` | `source ~/xe_tu_hanh_ws/install/setup.bash` |
| Lỗi `'python3\r'` hoặc lỗi cú pháp lạ khi chạy launch | File bị CRLF do sửa trên Windows: `find ~/xe_tu_hanh_ws/src -type f \( -name '*.py' -o -name '*.yaml' -o -name '*.xacro' \) -exec sed -i 's/\r$//' {} +` |
| `Failed to load system plugin [gz_ros2_control-system]` | `sudo apt install ros-jazzy-gz-ros2-control` |
| `package 'controller_manager' not found` | `sudo apt install ros-jazzy-ros2-control` |
| `ros2: invalid choice: 'control'` | `sudo apt install ros-jazzy-ros2controlcli` |
| Xe có trong Gazebo nhưng không thấy hình | Luôn mở bằng `gazebo.launch.py` (đã đặt `GZ_SIM_RESOURCE_PATH`) |
| Bấm phím mà xe đứng yên | Thiếu `-p stamped:=true` hoặc phần remap topic; bấm vào cửa sổ teleop trước khi gõ |
| RViz/Gazebo không mở cửa sổ (`could not connect to display`) | PowerShell: `wsl --update`, `wsl --shutdown`, mở lại Ubuntu |
| Cửa sổ Gazebo đen hoặc rất chậm | `gazebo.launch.py headless:=true`, xem xe trong RViz |
| Gazebo cũ còn chạy ngầm | `pkill -f 'gz sim'` |

Nên sửa code ngay trong Ubuntu (ví dụ `code ~/xe_tu_hanh_ws` để mở VS Code qua WSL) để file giữ xuống dòng LF.

## Cập nhật code

Lấy bản mới nhất (máy nào cũng làm được, không cần đăng nhập):

```bash
cd ~/xe_tu_hanh_ws
git pull && colcon build --symlink-install
```

Đẩy thay đổi lên GitHub: chỉ chủ repo (hoặc người được mời làm collaborator) mới làm được, và phải đăng nhập GitHub một lần trên máy đó:

```bash
sudo apt install -y gh
gh auth login      # GitHub.com -> HTTPS -> Yes -> Login with a web browser, nhập mã tại https://github.com/login/device
cd ~/xe_tu_hanh_ws
git add . && git commit -m "mô tả thay đổi" && git push
```

Người khác muốn đóng góp thì fork repo trên GitHub rồi gửi pull request.
