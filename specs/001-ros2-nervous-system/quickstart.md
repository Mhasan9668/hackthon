# Quickstart Guide: Setting Up Docusaurus for ROS 2 Education

## Prerequisites
- Node.js 18 or higher
- npm or yarn package manager
- Git for version control

## Installation Steps

1. **Navigate to project directory**:
   ```bash
   cd /path/to/your/project
   ```

2. **Create website directory**:
   ```bash
   mkdir website
   cd website
   ```

3. **Initialize Docusaurus**:
   ```bash
   npx create-docusaurus@latest website classic
   ```

4. **Install dependencies**:
   ```bash
   cd website
   npm install
   ```

5. **Create module directory structure**:
   ```bash
   mkdir -p docs/module-1
   ```

6. **Create the three chapter files**:
   ```bash
   touch docs/module-1/chap-1-ros2-nervous-system.md
   touch docs/module-1/chap-2-communication-control.md
   touch docs/module-1/chap-3-humanoid-structure-urdf.md
   ```

7. **Start development server**:
   ```bash
   npm run start
   ```

## Configuration Updates

1. **Update sidebar configuration** in `sidebars.js`:
   ```javascript
   module.exports = {
     tutorialSidebar: [
       'intro',
       {
         type: 'category',
         label: 'Module 1: The Robotic Nervous System',
         items: [
           'module-1/chap-1-ros2-nervous-system',
           'module-1/chap-2-communication-control',
           'module-1/chap-3-humanoid-structure-urdf',
         ],
       },
     ],
   };
   ```

2. **Add to sidebar** by importing in the relevant category.

## Building for Production
```bash
npm run build
```

The site will be built in the `build` directory and ready for deployment to GitHub Pages.