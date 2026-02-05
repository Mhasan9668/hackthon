import React from 'react';
import clsx from 'clsx';
import styles from './LearningObjectives.module.css';

export default function LearningObjectives({children}) {
  return (
    <div className={clsx('learning-objectives')}>
      <h3>🎯 Learning Objectives</h3>
      <ul>
        {children}
      </ul>
    </div>
  );
}