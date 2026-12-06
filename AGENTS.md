# engineer_description

Follow [workspace rules](../AGENTS.md) and [CI](../docs/CI.md).

## Scope

Own the engineer's URDF, meshes and RViz display. Simulation spawning
belongs to `sim`; firmware to `firmware/MCBV3` (`engineer` target).

## Model changes

Re-exports from Onshape keep the `package://engineer_description/` mesh
URIs; `colcon test` checks that every mesh resolves and the tree has one
root. Record export limits in [README](README.md#model).
