---
sidebar_position: 4
description: Learn about URDF (Unified Robot Description Format), understanding links, joints, and kinematic structure, and how physical structure enables motion and control in humanoid robots.
---

# Chapter 3: Humanoid Structure & URDF

## Learning Objectives

After completing this chapter, you will be able to:
- Explain the purpose of URDF in humanoid robotics
- Understand links, joints, and kinematic structure
- Explain how physical structure enables motion and control
- Interpret URDF files and predict robot capabilities
- Analyze how joint movements affect end-effector position

## Understanding URDF: Unified Robot Description Format

URDF (Unified Robot Description Format) is an XML-based format used in ROS to describe the physical properties of a robot. It defines the robot's structure, appearance, and inertial properties. For humanoid robots, URDF is especially important because of the complex multi-link structures involved.

### Key Components of URDF

URDF describes a robot as a collection of rigid bodies (links) connected by joints. This creates a kinematic chain that can be analyzed mathematically.

### Purpose in Robotics

URDF serves several critical functions:
- Visualization in tools like RViz
- Collision detection and avoidance
- Physics simulation
- Kinematic analysis
- Motion planning

## Links, Joints, and Kinematic Structure

### Links

Links represent rigid bodies in the robot. Each link has:
- Physical dimensions and shape
- Mass and inertial properties
- Visual and collision representations
- Coordinate frame

For humanoid robots, links typically represent parts like limbs, torso segments, head, and individual fingers.

### Joints

Joints connect links and define their relative motion. Common joint types include:
- **Revolute**: Rotational motion with limits
- **Continuous**: Rotational motion without limits
- **Prismatic**: Linear sliding motion with limits
- **Fixed**: No relative motion (used to attach non-moving parts)

### Kinematic Structure

The arrangement of links and joints creates the robot's kinematic structure, which determines:
- Range of motion
- Reachable workspace
- Degrees of freedom
- Singularity points

## How Physical Structure Enables Motion and Control

### Forward Kinematics

Given joint angles, forward kinematics calculates the position and orientation of end-effectors (hands, feet, etc.). This is essential for understanding where robot parts are located in space.

### Inverse Kinematics

Inverse kinematics solves the opposite problem: given a desired end-effector position, calculate the required joint angles. This is crucial for controlling humanoid robots to perform specific tasks.

### Dynamic Considerations

Beyond kinematics, URDF also includes dynamic properties:
- Mass distribution
- Center of mass
- Moments of inertia
- Friction and damping coefficients

## URDF File Structure

A typical URDF file includes:
- Material definitions
- Link definitions (visual, collision, inertial)
- Joint definitions (parent-child relationships)
- Transmission information (for actuator control)

### Example Structure
```
<robot name="humanoid_robot">
  <material name="blue">
    <color rgba="0.0 0.0 0.8 1.0"/>
  </material>

  <link name="base_link">
    <visual>
      <geometry>
        <box size="0.1 0.1 0.1"/>
      </geometry>
      <material name="blue"/>
    </visual>
  </link>

  <joint name="joint1" type="revolute">
    <parent link="base_link"/>
    <child link="arm_link"/>
    <axis xyz="0 0 1"/>
    <limit lower="-1.57" upper="1.57" effort="100" velocity="1"/>
  </joint>

  <link name="arm_link">...</link>
</robot>
```

## Interpreting URDF Files

When reading URDF files, pay attention to:
- The kinematic tree structure
- Joint limits and types
- Link masses and inertias
- Physical dimensions

Understanding these elements helps predict robot capabilities and limitations.

## Applications in Humanoid Robotics

In humanoid robotics specifically, URDF models must account for:
- Balance and center of gravity
- Complex limb arrangements
- Multi-fingered hands
- Human-like proportions and ranges of motion

## Summary

URDF provides the foundation for simulating, visualizing, and controlling humanoid robots. Understanding its structure is essential for anyone working with physical robots, as it bridges the gap between conceptual design and real-world implementation.