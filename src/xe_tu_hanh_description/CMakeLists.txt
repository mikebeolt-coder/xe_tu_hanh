cmake_minimum_required(VERSION 3.8)
project(xe_tu_hanh_description)

find_package(ament_cmake REQUIRED)

install(DIRECTORY urdf meshes launch config rviz
  DESTINATION share/${PROJECT_NAME})

ament_package()
