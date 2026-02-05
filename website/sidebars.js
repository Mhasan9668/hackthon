/**
 * Creating a sidebar enables you to:
 - create an ordered group of docs
 - render a sidebar for each doc of that group
 - provide next/previous navigation

 The sidebars can be generated from the filesystem, or explicitly defined here.

 Create as many sidebars as you want.
 */

module.exports = {
  // By default, Docusaurus generates a sidebar from the docs folder structure
  tutorialSidebar: [
    "intro",
    {
      type: "category",
      label: "Module 1: The Robotic Nervous System",
      items: [
        "module-1/chap-1-ros2-nervous-system",
        "module-1/chap-2-communication-control",
        "module-1/chap-3-humanoid-structure-urdf",
      ],
    },
    {
      type: "category",
      label: "Module 2: Digital Twin (Gazebo & Unity)",
      items: [
        "module-2-digital-twin/README",
        "module-2-digital-twin/chapter-1-digital-twins-for-physical-ai",
        "module-2-digital-twin/chapter-2-physics-simulation-with-gazebo",
        "module-2-digital-twin/chapter-3-high-fidelity-interaction-with-unity",
      ],
    },
    {
      type: "category",
      label: "Module 3: AI-Robot Brain (NVIDIA Isaac™)",
      items: [
        "module-3/isaac-sim",
        "module-3/isaac-ros",
        "module-3/nav2",
      ],
    },
    {
      type: "category",
      label: "Module 4: Knowledge Interaction & Deployment (RAG + Production)",
      items: [
        "module-4/rag-system-overview",
        "module-4/chatbot-integration",
        "module-4/deployment-guide",
        "module-4/quickstart",
      ],
    },
  ],

  // But you can create a sidebar manually
  /*
  tutorialSidebar: [
    {
      type: 'category',
      label: 'Tutorial',
      items: ['hello'],
    },
  ],
   */
};
