import React, { useState } from 'react';
import clsx from 'clsx';
import styles from './UrduTranslationButton.module.css';

const UrduTranslationButton = ({ contentId, onTranslationComplete }) => {
  const [isTranslating, setIsTranslating] = useState(false);
  const [translatedContent, setTranslatedContent] = useState(null);
  const [error, setError] = useState(null);

  const handleTranslateToUrdu = async () => {
    if (!contentId) {
      setError("No content ID provided for translation");
      return;
    }

    setIsTranslating(true);
    setError(null);

    try {
      // First, try to get existing Urdu translation
      const response = await fetch(`/api/translation/${contentId}/ur`);
      
      if (response.ok) {
        // Translation exists, use it
        const data = await response.json();
        setTranslatedContent(data.translated_content);
        if (onTranslationComplete) {
          onTranslationComplete(data.translated_content);
        }
      } else if (response.status === 404) {
        // Translation doesn't exist, create a new one
        const createResponse = await fetch('/api/translation/', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            content_id: contentId,
            target_language: 'ur'
          }),
        });

        if (!createResponse.ok) {
          throw new Error(`Translation creation failed: ${createResponse.status}`);
        }

        // After creation, fetch the new translation
        const fetchResponse = await fetch(`/api/translation/${contentId}/ur`);
        if (!fetchResponse.ok) {
          throw new Error(`Translation fetch failed: ${fetchResponse.status}`);
        }

        const data = await fetchResponse.json();
        setTranslatedContent(data.translated_content);
        if (onTranslationComplete) {
          onTranslationComplete(data.translated_content);
        }
      } else {
        throw new Error(`Translation request failed: ${response.status}`);
      }
    } catch (err) {
      console.error('Error in Urdu translation:', err);
      setError(`Failed to translate content: ${err.message}`);
    } finally {
      setIsTranslating(false);
    }
  };

  return (
    <div className={styles.urduTranslationContainer}>
      <button
        onClick={handleTranslateToUrdu}
        className={clsx(styles.translateButton, {
          [styles.translating]: isTranslating,
        })}
        disabled={isTranslating}
        title="Translate content to Urdu"
      >
        {isTranslating ? 'Translating...' : '.Translate to Urdu'}
      </button>
      
      {error && (
        <div className={styles.error}>
          {error}
        </div>
      )}
      
      {translatedContent && (
        <div className={styles.translatedContent}>
          <h4>Urdu Translation:</h4>
          <div className={styles.content} dir="rtl">
            {translatedContent}
          </div>
        </div>
      )}
    </div>
  );
};

export default UrduTranslationButton;