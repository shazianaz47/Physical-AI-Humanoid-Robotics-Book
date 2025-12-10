import React, { useState, useEffect } from 'react';
import clsx from 'clsx';
import styles from './ProgressTracker.module.css';

const ProgressTracker = ({ contentId, userId }) => {
  const [progress, setProgress] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  // Load user progress when component mounts or when contentId changes
  useEffect(() => {
    if (!contentId || !userId) return;

    const fetchProgress = async () => {
      setIsLoading(true);
      setError(null);

      try {
        // In a real implementation, we would fetch progress data from the API
        // For now, we'll simulate with mock data
        const mockProgress = {
          id: '123e4567-e89b-12d3-a456-426614174000',
          userId: userId,
          contentId: contentId,
          status: 'in_progress',
          completionPercentage: 65,
          lastAccessedAt: new Date().toISOString(),
          notes: 'Good understanding of kinematics concepts'
        };

        setProgress(mockProgress);
      } catch (err) {
        console.error('Error fetching progress:', err);
        setError('Failed to load progress data');
      } finally {
        setIsLoading(false);
      }
    };

    fetchProgress();
  }, [contentId, userId]);

  // Function to update progress
  const updateProgress = async (status, percentage, notes = '') => {
    if (!contentId || !userId) return;

    setIsLoading(true);
    setError(null);

    try {
      // In a real implementation, we would send progress data to the API
      // For now, we'll just update the local state
      const updatedProgress = {
        id: progress?.id || 'new-id',
        userId: userId,
        contentId: contentId,
        status: status,
        completionPercentage: percentage,
        lastAccessedAt: new Date().toISOString(),
        notes: notes
      };

      setProgress(updatedProgress);
    } catch (err) {
      console.error('Error updating progress:', err);
      setError('Failed to update progress data');
    } finally {
      setIsLoading(false);
    }
  };

  // Function to mark as completed
  const markAsCompleted = async () => {
    await updateProgress('completed', 100);
  };

  // Function to mark as in progress
  const markAsInProgress = async () => {
    const currentPercentage = progress?.completionPercentage || 0;
    await updateProgress('in_progress', Math.min(95, currentPercentage + 10));
  };

  if (error) {
    return (
      <div className={styles.progressContainer}>
        <div className={styles.error}>{error}</div>
      </div>
    );
  }

  return (
    <div className={styles.progressContainer}>
      <div className={styles.progressBar}>
        <div 
          className={styles.progressFill}
          style={{ width: `${progress?.completionPercentage || 0}%` }}
        ></div>
        <div className={styles.progressText}>
          {progress?.completionPercentage || 0}%
        </div>
      </div>
      
      <div className={styles.status}>
        <span className={styles.statusText}>Status: {progress?.status || 'Not started'}</span>
      </div>
      
      <div className={styles.controls}>
        <button 
          onClick={markAsInProgress}
          className={styles.controlButton}
          disabled={isLoading}
        >
          Mark In Progress
        </button>
        <button 
          onClick={markAsCompleted}
          className={clsx(styles.controlButton, styles.completeButton)}
          disabled={isLoading}
        >
          Mark Complete
        </button>
      </div>
      
      {isLoading && (
        <div className={styles.loading}>Updating progress...</div>
      )}
      
      {progress?.notes && (
        <div className={styles.notes}>
          <strong>Notes:</strong> {progress.notes}
        </div>
      )}
    </div>
  );
};

export default ProgressTracker;