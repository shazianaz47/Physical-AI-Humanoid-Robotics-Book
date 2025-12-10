import React, { useState, useEffect } from 'react';
import clsx from 'clsx';
import styles from './Editor.module.css';

const Editor = ({ 
  initialContent = null, 
  onSave, 
  onCancel,
  allowedContentTypes = ['module', 'chapter', 'lesson', 'exercise', 'project', 'glossary']
}) => {
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [contentType, setContentType] = useState('lesson');
  const [level, setLevel] = useState(1);
  const [status, setStatus] = useState('draft');
  const [tags, setTags] = useState('');
  const [learningObjectives, setLearningObjectives] = useState('');
  const [editorsNotes, setEditorsNotes] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);

  // Load initial content if provided
  useEffect(() => {
    if (initialContent) {
      setTitle(initialContent.title || '');
      setContent(initialContent.content || '');
      setContentType(initialContent.contentType || 'lesson');
      setLevel(initialContent.level || 1);
      setStatus(initialContent.status || 'draft');
      setTags(initialContent.tags ? initialContent.tags.join(', ') : '');
      setLearningObjectives(initialContent.learningObjectives ? initialContent.learningObjectives.join('\n') : '');
      setEditorsNotes(initialContent.editorsNotes || '');
    }
  }, [initialContent]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);
    setError(null);
    setSuccess(null);

    try {
      // Prepare the content data
      const contentData = {
        title,
        content,
        content_type: contentType,
        level: parseInt(level, 10),
        status,
        tags: tags.split(',').map(tag => tag.trim()).filter(tag => tag),
        learning_objectives: learningObjectives.split('\n').map(obj => obj.trim()).filter(obj => obj),
        editors_notes: editorsNotes
      };

      // If initialContent has an ID, we're updating existing content
      let response;
      if (initialContent && initialContent.id) {
        response = await fetch(`/api/content-management/${initialContent.id}`, {
          method: 'PUT',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(contentData),
        });
      } else {
        // Creating new content
        response = await fetch('/api/content-management/', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(contentData),
        });
      }

      if (!response.ok) {
        throw new Error(`Server error: ${response.status}`);
      }

      const result = await response.json();
      setSuccess('Content saved successfully!');
      
      // Call the onSave callback with the result
      if (onSave) {
        onSave(result);
      }
    } catch (err) {
      console.error('Error saving content:', err);
      setError(`Failed to save content: ${err.message}`);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className={styles.editorContainer}>
      <h2>{initialContent ? 'Edit Content' : 'Create New Content'}</h2>
      
      <form onSubmit={handleSubmit} className={styles.editorForm}>
        <div className={styles.formGroup}>
          <label htmlFor="title">Title *</label>
          <input
            id="title"
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            required
            className={styles.input}
            placeholder="Content title"
          />
        </div>
        
        <div className={styles.formGroup}>
          <label htmlFor="contentType">Content Type *</label>
          <select
            id="contentType"
            value={contentType}
            onChange={(e) => setContentType(e.target.value)}
            className={styles.input}
          >
            {allowedContentTypes.map(type => (
              <option key={type} value={type}>
                {type.charAt(0).toUpperCase() + type.slice(1)}
              </option>
            ))}
          </select>
        </div>
        
        <div className={styles.formGroup}>
          <label htmlFor="level">Difficulty Level *</label>
          <select
            id="level"
            value={level}
            onChange={(e) => setLevel(e.target.value)}
            className={styles.input}
          >
            {[1, 2, 3, 4, 5].map(level => (
              <option key={level} value={level}>
                Level {level}
              </option>
            ))}
          </select>
        </div>
        
        <div className={styles.formGroup}>
          <label htmlFor="status">Status</label>
          <select
            id="status"
            value={status}
            onChange={(e) => setStatus(e.target.value)}
            className={styles.input}
          >
            <option value="draft">Draft</option>
            <option value="review">Review</option>
            <option value="published">Published</option>
          </select>
        </div>
        
        <div className={styles.formGroup}>
          <label htmlFor="tags">Tags (comma separated)</label>
          <input
            id="tags"
            type="text"
            value={tags}
            onChange={(e) => setTags(e.target.value)}
            className={styles.input}
            placeholder="tag1, tag2, tag3"
          />
        </div>
        
        <div className={styles.formGroup}>
          <label htmlFor="learningObjectives">Learning Objectives (one per line)</label>
          <textarea
            id="learningObjectives"
            value={learningObjectives}
            onChange={(e) => setLearningObjectives(e.target.value)}
            className={clsx(styles.input, styles.textarea)}
            placeholder="List learning objectives, one per line"
            rows={3}
          />
        </div>
        
        <div className={styles.formGroup}>
          <label htmlFor="content">Content *</label>
          <textarea
            id="content"
            value={content}
            onChange={(e) => setContent(e.target.value)}
            required
            className={clsx(styles.input, styles.textarea)}
            placeholder="Write your content in Markdown format..."
            rows={15}
          />
        </div>
        
        <div className={styles.formGroup}>
          <label htmlFor="editorsNotes">Editor's Notes (private)</label>
          <textarea
            id="editorsNotes"
            value={editorsNotes}
            onChange={(e) => setEditorsNotes(e.target.value)}
            className={clsx(styles.input, styles.textarea)}
            placeholder="Private notes for editors and reviewers"
            rows={5}
          />
        </div>
        
        {error && (
          <div className={styles.error}>
            {error}
          </div>
        )}
        
        {success && (
          <div className={styles.success}>
            {success}
          </div>
        )}
        
        <div className={styles.buttonGroup}>
          <button 
            type="submit" 
            className={styles.saveButton}
            disabled={isLoading}
          >
            {isLoading ? 'Saving...' : (initialContent ? 'Update Content' : 'Create Content')}
          </button>
          
          <button 
            type="button" 
            className={styles.cancelButton}
            onClick={onCancel}
          >
            Cancel
          </button>
        </div>
      </form>
    </div>
  );
};

export default Editor;