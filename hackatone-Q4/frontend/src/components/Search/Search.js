import React, { useState } from 'react';
import clsx from 'clsx';
import styles from './Search.module.css';

const Search = ({ onSearch }) => {
  const [query, setQuery] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;

    setIsLoading(true);
    setError(null);

    try {
      // Call the search API
      const response = await fetch('/api/content/search?q=' + encodeURIComponent(query));
      
      if (!response.ok) {
        throw new Error('Search request failed');
      }
      
      const results = await response.json();
      
      // Call the parent's onSearch callback with results
      if (onSearch) {
        onSearch(results);
      }
    } catch (err) {
      setError(err.message);
      console.error('Search error:', err);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className={styles.searchContainer}>
      <form onSubmit={handleSubmit} className={styles.searchForm}>
        <div className={styles.searchInputContainer}>
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search book content..."
            className={styles.searchInput}
            aria-label="Search book content"
          />
          <button 
            type="submit" 
            className={styles.searchButton}
            disabled={isLoading}
            aria-label="Submit search"
          >
            {isLoading ? 'Searching...' : 'Search'}
          </button>
        </div>
      </form>
      
      {error && (
        <div className={styles.error}>
          Error: {error}
        </div>
      )}
    </div>
  );
};

export default Search;