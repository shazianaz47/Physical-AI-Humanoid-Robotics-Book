import React from 'react';
import clsx from 'clsx';
import styles from './ContentDisplay.module.css';

// Define the ContentDisplay component
const ContentDisplay = ({ title, content, level, contentType, learningObjectives, prerequisites }) => {
  return (
    <div className={styles.contentDisplay}>
      <header className={styles.header}>
        <h1 className={styles.title}>{title}</h1>
        <div className={styles.metadata}>
          <span className={clsx(styles.level, styles[`level${level}`])}>Level {level}</span>
          <span className={styles.type}>{contentType}</span>
        </div>
      </header>

      {learningObjectives && learningObjectives.length > 0 && (
        <section className={styles.learningObjectives}>
          <h2>Learning Objectives</h2>
          <ul>
            {learningObjectives.map((objective, index) => (
              <li key={index}>{objective}</li>
            ))}
          </ul>
        </section>
      )}

      <section className={styles.content}>
        <div dangerouslySetInnerHTML={{ __html: content }} />
      </section>

      {prerequisites && prerequisites.length > 0 && (
        <section className={styles.prerequisites}>
          <h2>Prerequisites</h2>
          <ul>
            {prerequisites.map((prereq, index) => (
              <li key={index}>{prereq}</li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
};

export default ContentDisplay;