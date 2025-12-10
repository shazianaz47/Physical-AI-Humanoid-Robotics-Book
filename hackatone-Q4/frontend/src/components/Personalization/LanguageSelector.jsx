import React, { useState, useEffect } from 'react';
import clsx from 'clsx';
import styles from './LanguageSelector.module.css';

const LanguageSelector = ({ onLanguageChange }) => {
  const [selectedLanguage, setSelectedLanguage] = useState('en');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  // List of supported languages
  const languages = [
    { code: 'en', name: 'English' },
    { code: 'ur', name: 'Urdu' },
    { code: 'es', name: 'Spanish' },
    { code: 'fr', name: 'French' },
    { code: 'de', name: 'German' },
  ];

  // Load user's preferred language on component mount
  useEffect(() => {
    const fetchUserLanguage = async () => {
      try {
        const response = await fetch('/api/personalization/language');
        if (!response.ok) {
          throw new Error(`Server error: ${response.status}`);
        }
        
        const data = await response.json();
        setSelectedLanguage(data.language || 'en');
      } catch (err) {
        console.error('Error fetching user language preference:', err);
        setError('Failed to load language preference');
      }
    };

    fetchUserLanguage();
  }, []);

  const handleLanguageChange = async (newLanguage) => {
    setIsLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/personalization/language', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ language: newLanguage }),
      });

      if (!response.ok) {
        throw new Error(`Server error: ${response.status}`);
      }

      // Update the selected language
      setSelectedLanguage(newLanguage);
      
      // Call the parent's onLanguageChange callback
      if (onLanguageChange) {
        onLanguageChange(newLanguage);
      }
    } catch (err) {
      console.error('Error updating language preference:', err);
      setError('Failed to update language preference');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className={styles.languageSelector}>
      <label htmlFor="language-select" className={styles.label}>
        Select Language:
      </label>
      <select
        id="language-select"
        value={selectedLanguage}
        onChange={(e) => handleLanguageChange(e.target.value)}
        className={styles.select}
        disabled={isLoading}
      >
        {languages.map((lang) => (
          <option key={lang.code} value={lang.code}>
            {lang.name}
          </option>
        ))}
      </select>
      
      {isLoading && (
        <div className={styles.loading}>Updating...</div>
      )}
      
      {error && (
        <div className={styles.error}>{error}</div>
      )}
    </div>
  );
};

export default LanguageSelector;