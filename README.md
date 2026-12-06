# engineer_description

URDF and meshes for the Thornbots engineer robot, with a launch file that
shows the model in RViz.

```bash
colcon build --packages-select engineer_description
ros2 launch engineer_description display.launch.py              # RViz + joint sliders
ros2 launch engineer_description display.launch.py gui:=false   # no slider window
colcon test --packages-select engineer_description
```

## Model

[`urdf/engineer.urdf`](urdf/engineer.urdf) is the Onshape exporter's output
(1.224). The import changed only the mesh URIs, from `package://engineer/` to
`package://engineer_description/`. The tree root is `root`, and RViz uses it
as its fixed frame.

Known limits of the export:

- **No collision geometry.** It is for visualization only until we add
  simplified collision shapes. Gazebo physics needs those first.
- **Open kinematic loops.** URDF must be a tree, so Onshape cuts each closed
  linkage (suspension arms, belts) and leaves a `*_loop_closure` link with no
  constraint. The sliders therefore move each side of a linkage independently.
- **CAD-level joints.** Onshape cylindrical and planar mates become chains of
  prismatic and continuous joints, with placeholder limits (±10000 m,
  effort 1). They are not drive limits.
- **Hardware as links.** Bearings, belts, pulleys and screws are separate
  links. Some link names start with a digit (`65_tooth_x_9mm_htd5_belt`).
- **Frame names.** The base is `root`, not the
  [REP 105](https://github.com/ros-infrastructure/rep/blob/master/rep-0105.rst)
  `base_link`. No camera or sensor frames are defined yet; `RGB_FOV_cone` and
  `IR_FOV` are field-of-view meshes.
