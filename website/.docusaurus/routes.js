
import React from 'react';
import ComponentCreator from '@docusaurus/ComponentCreator';

export default [
  {
    path: '/',
    component: ComponentCreator('/','deb'),
    exact: true
  },
  {
    path: '/blog',
    component: ComponentCreator('/blog','520'),
    exact: true
  },
  {
    path: '/blog/archive',
    component: ComponentCreator('/blog/archive','f4c'),
    exact: true
  },
  {
    path: '/blog/first-blog-post',
    component: ComponentCreator('/blog/first-blog-post','6c7'),
    exact: true
  },
  {
    path: '/blog/long-blog-post',
    component: ComponentCreator('/blog/long-blog-post','f06'),
    exact: true
  },
  {
    path: '/blog/mdx-blog-post',
    component: ComponentCreator('/blog/mdx-blog-post','bee'),
    exact: true
  },
  {
    path: '/blog/tags',
    component: ComponentCreator('/blog/tags','e13'),
    exact: true
  },
  {
    path: '/blog/tags/docusaurus',
    component: ComponentCreator('/blog/tags/docusaurus','ddf'),
    exact: true
  },
  {
    path: '/blog/tags/facebook',
    component: ComponentCreator('/blog/tags/facebook','ede'),
    exact: true
  },
  {
    path: '/blog/tags/hello',
    component: ComponentCreator('/blog/tags/hello','4c2'),
    exact: true
  },
  {
    path: '/blog/tags/hola',
    component: ComponentCreator('/blog/tags/hola','752'),
    exact: true
  },
  {
    path: '/blog/welcome',
    component: ComponentCreator('/blog/welcome','bfa'),
    exact: true
  },
  {
    path: '/docs/tags',
    component: ComponentCreator('/docs/tags','0cc'),
    exact: true
  },
  {
    path: '/markdown-page',
    component: ComponentCreator('/markdown-page','be1'),
    exact: true
  },
  {
    path: '/docs',
    component: ComponentCreator('/docs','00e'),
    routes: [
      {
        path: '/docs/intro',
        component: ComponentCreator('/docs/intro','aed'),
        exact: true,
        'sidebar': "tutorialSidebar"
      },
      {
        path: '/docs/module-1/chap-1-ros2-nervous-system',
        component: ComponentCreator('/docs/module-1/chap-1-ros2-nervous-system','16e'),
        exact: true,
        'sidebar': "tutorialSidebar"
      },
      {
        path: '/docs/module-1/chap-2-communication-control',
        component: ComponentCreator('/docs/module-1/chap-2-communication-control','feb'),
        exact: true,
        'sidebar': "tutorialSidebar"
      },
      {
        path: '/docs/module-1/chap-3-humanoid-structure-urdf',
        component: ComponentCreator('/docs/module-1/chap-3-humanoid-structure-urdf','aa2'),
        exact: true,
        'sidebar': "tutorialSidebar"
      },
      {
        path: '/docs/module-1/summary',
        component: ComponentCreator('/docs/module-1/summary','277'),
        exact: true
      },
      {
        path: '/docs/module-2-digital-twin/chapter-1-digital-twins-for-physical-ai',
        component: ComponentCreator('/docs/module-2-digital-twin/chapter-1-digital-twins-for-physical-ai','979'),
        exact: true,
        'sidebar': "tutorialSidebar"
      },
      {
        path: '/docs/module-2-digital-twin/chapter-2-physics-simulation-with-gazebo',
        component: ComponentCreator('/docs/module-2-digital-twin/chapter-2-physics-simulation-with-gazebo','a2a'),
        exact: true,
        'sidebar': "tutorialSidebar"
      },
      {
        path: '/docs/module-2-digital-twin/chapter-3-high-fidelity-interaction-with-unity',
        component: ComponentCreator('/docs/module-2-digital-twin/chapter-3-high-fidelity-interaction-with-unity','5a6'),
        exact: true,
        'sidebar': "tutorialSidebar"
      },
      {
        path: '/docs/module-2-digital-twin/README',
        component: ComponentCreator('/docs/module-2-digital-twin/README','eb2'),
        exact: true,
        'sidebar': "tutorialSidebar"
      },
      {
        path: '/docs/module-3/isaac-ros',
        component: ComponentCreator('/docs/module-3/isaac-ros','8f0'),
        exact: true,
        'sidebar': "tutorialSidebar"
      },
      {
        path: '/docs/module-3/isaac-sim',
        component: ComponentCreator('/docs/module-3/isaac-sim','1b0'),
        exact: true,
        'sidebar': "tutorialSidebar"
      },
      {
        path: '/docs/module-3/nav2',
        component: ComponentCreator('/docs/module-3/nav2','7b3'),
        exact: true,
        'sidebar': "tutorialSidebar"
      },
      {
        path: '/docs/module-4/chatbot-integration',
        component: ComponentCreator('/docs/module-4/chatbot-integration','9a5'),
        exact: true,
        'sidebar': "tutorialSidebar"
      },
      {
        path: '/docs/module-4/deployment-guide',
        component: ComponentCreator('/docs/module-4/deployment-guide','b6e'),
        exact: true,
        'sidebar': "tutorialSidebar"
      },
      {
        path: '/docs/module-4/quickstart',
        component: ComponentCreator('/docs/module-4/quickstart','107'),
        exact: true,
        'sidebar': "tutorialSidebar"
      },
      {
        path: '/docs/module-4/rag-system-overview',
        component: ComponentCreator('/docs/module-4/rag-system-overview','0d9'),
        exact: true,
        'sidebar': "tutorialSidebar"
      },
      {
        path: '/docs/tutorial-basics/congratulations',
        component: ComponentCreator('/docs/tutorial-basics/congratulations','7ef'),
        exact: true
      },
      {
        path: '/docs/tutorial-basics/create-a-blog-post',
        component: ComponentCreator('/docs/tutorial-basics/create-a-blog-post','2c8'),
        exact: true
      },
      {
        path: '/docs/tutorial-basics/create-a-document',
        component: ComponentCreator('/docs/tutorial-basics/create-a-document','f0d'),
        exact: true
      },
      {
        path: '/docs/tutorial-basics/create-a-page',
        component: ComponentCreator('/docs/tutorial-basics/create-a-page','ca5'),
        exact: true
      },
      {
        path: '/docs/tutorial-basics/deploy-your-site',
        component: ComponentCreator('/docs/tutorial-basics/deploy-your-site','508'),
        exact: true
      },
      {
        path: '/docs/tutorial-basics/markdown-features',
        component: ComponentCreator('/docs/tutorial-basics/markdown-features','f90'),
        exact: true
      },
      {
        path: '/docs/tutorial-extras/manage-docs-versions',
        component: ComponentCreator('/docs/tutorial-extras/manage-docs-versions','d64'),
        exact: true
      },
      {
        path: '/docs/tutorial-extras/translate-your-site',
        component: ComponentCreator('/docs/tutorial-extras/translate-your-site','16a'),
        exact: true
      }
    ]
  },
  {
    path: '*',
    component: ComponentCreator('*')
  }
];
