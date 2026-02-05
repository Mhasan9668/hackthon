# Physical AI & Humanoid Robotics - Unified Course Book

This repository contains an AI-native technical book using spec-driven development, published with Docusaurus on GitHub Pages, and enhanced with an embedded Retrieval-Augmented Generation (RAG) chatbot.

## Project Structure

```
website/                    # Docusaurus website directory
├── docs/                 # Main documentation files
│   ├── intro.md          # Introduction to the course
│   └── module-1/         # Module 1: The Robotic Nervous System (ROS 2)
│       ├── chap-1-ros2-nervous-system.md    # Chapter 1: ROS 2 as a Robotic Nervous System
│       ├── chap-2-communication-control.md  # Chapter 2: Communication & Control in ROS 2
│       ├── chap-3-humanoid-structure-urdf.md # Chapter 3: Humanoid Structure & URDF
│       └── summary.md     # Module 1 Summary
├── src/
│   ├── components/       # Custom React components for educational content
│   ├── css/             # Custom styles for educational content
│   └── pages/           # Additional pages
├── static/              # Static assets
├── docusaurus.config.js # Docusaurus configuration
├── package.json         # Dependencies and scripts
├── sidebars.js          # Navigation sidebar configuration
└── README.md            # Website-specific README
```

## About This Course

This educational resource is designed for AI and robotics students with Python knowledge and introductory understanding of intelligent systems. The course covers ROS 2 (Robot Operating System 2) as the nervous system of a humanoid robot, enabling perception, communication, and action in the physical world.

## Modules

### Module 1: The Robotic Nervous System (ROS 2)
- Chapter 1: ROS 2 as a Robotic Nervous System
- Chapter 2: Communication & Control in ROS 2
- Chapter 3: Humanoid Structure & URDF

## Local Development

To run the website locally:

```bash
cd website
npm install
npm start
```

## Contributing

This project follows a spec-driven development approach. All content originates from written specifications before implementation begins. The `specs/` directory contains all design specifications and implementation plans.

## Specifications

All implementation is guided by specifications in the `specs/` directory following a structured approach:
- `specs/001-ros2-nervous-system/spec.md` - Feature requirements
- `specs/001-ros2-nervous-system/plan.md` - Implementation plan
- `specs/001-ros2-nervous-system/tasks.md` - Implementation tasks