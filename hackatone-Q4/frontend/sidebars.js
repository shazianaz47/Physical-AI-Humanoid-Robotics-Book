// @ts-check

/** @type {import('@docusaurus/plugin-content-docs').SidebarsConfig} */
const sidebars = {
  tutorialSidebar: [
    'intro',
    {
      type: 'category',
      label: 'Introduction to Physical AI & Humanoid Robotics',
      items: [
        'introduction/welcome',
        'introduction/overview',
        'introduction/prerequisites',
      ],
    },
    {
      type: 'category',
      label: 'Fundamentals',
      items: [
        'fundamentals/kinematics',
        'fundamentals/dynamics',
        'fundamentals/control-theory',
        'fundamentals/sensors-and-actuators',
      ],
    },
    {
      type: 'category',
      label: 'ROS 2 Integration',
      items: [
        'ros2/setup',
        'ros2/basic-concepts',
        'ros2/examples',
      ],
    },
    {
      type: 'category',
      label: 'Gazebo and Isaac Sim Workflows',
      items: [
        'simulation/gazebo-workflows',
        'simulation/isaac-workflows',
        'simulation/physics-modeling',
      ],
    },
    {
      type: 'category',
      label: 'Locomotion and Control',
      items: [
        'locomotion/bipedal',
        'locomotion/quadrupedal',
        'locomotion/stability',
      ],
    },
    {
      type: 'category',
      label: 'Advanced Topics',
      items: [
        'advanced/machine-learning',
        'advanced/perception',
        'advanced/manipulation',
      ],
    },
    {
      type: 'category',
      label: 'Exercises',
      items: [
        'exercises/intro-exercises',
        'exercises/fundamentals-exercises',
        'exercises/ros2-exercises',
      ],
    },
    {
      type: 'category',
      label: 'Projects',
      items: [
        'projects/project-ideas',
        'projects/guidelines',
      ],
    },
    'references/glossary',
    'references/faq',
  ],
};

module.exports = sidebars;