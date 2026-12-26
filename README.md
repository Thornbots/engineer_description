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
(1.224). We changed the mesh URIs, from `package://engineer/` to
`package://engineer_description/`, and the [masses](#masses). The tree root is
`root`, and RViz uses it as its fixed frame.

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
- **Estimated masses.** See below. Nothing here has been weighed.

## Masses

The export gave most links a density of 1 kg/m³, because their CAD parts have
no material. We replaced those masses with mesh volume times a density, and
scaled each inertia by the same factor, which assumes each part is uniform.
The total is about 24 kg.

| Links | Value | Basis |
| --- | --- | --- |
| `*_sus_arm*` | 1600 kg/m³ | From the export (CAD material) |
| `socket_button_head_cap_screw*` | about 7770 kg/m³ | From the export (CAD material) |
| `lpr_real_sense` | 72 g | Intel D435, nominal ([D400 datasheet](https://www.realsenseai.com/wp-content/uploads/2020/06/Intel-RealSense-D400-Series-Datasheet-June-2020.pdf)); the part is assumed to be a D435 from its 90 x 25 x 25 mm size |
| `bs_alu_plate*` | 2700 kg/m³ | Estimate: aluminium, from the name |
| `bs_cf_plate*` | 1600 kg/m³ | Estimate: carbon fibre, from the name |
| `bearing`, `bearing_1` to `bearing_5` | 7850 kg/m³ | Estimate: solid steel |
| `*_belt` | 1200 kg/m³ | Estimate: reinforced rubber |
| Everything else | 1240 kg/m³ | Estimate: an effective density (that of PLA) for parts that mix plastic, metal, motors and electronics. All aluminium would exceed 40 kg |
| `ir_fov`, `rgb_fov_cone` | no inertia | View volumes, not parts |

A new export brings the wrong masses back and fails `colcon test`. Assign
materials in Onshape before exporting, or reapply this table. Weigh the real
assemblies before relying on the model for dynamics.
