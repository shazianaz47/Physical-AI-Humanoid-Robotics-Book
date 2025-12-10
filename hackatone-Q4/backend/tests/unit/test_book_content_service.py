"""
Unit tests for BookContentService
"""
import unittest
from unittest.mock import Mock, MagicMock, patch
from sqlalchemy.orm import Session
from backend.src.models.book_content import BookContent
from backend.src.services.book_content_service import BookContentService
from uuid import uuid4


class TestBookContentService(unittest.TestCase):
    def setUp(self):
        self.service = BookContentService()
        self.mock_db = Mock(spec=Session)
        
        # Sample data
        self.sample_content_id = uuid4()
        self.sample_author_id = uuid4()
        
    @patch('backend.src.services.book_content_service.uuid.uuid4')
    def test_create_content_success(self, mock_uuid):
        # Arrange
        mock_uuid.return_value = self.sample_content_id
        expected_content = {
            'title': 'Test Chapter',
            'content': 'This is test content for a chapter.',
            'content_type': 'chapter',
            'level': 2,
            'author_id': self.sample_author_id,
            'parent_id': None,
            'order': 1,
            'prerequisites': [],
            'learning_objectives': ['Learn testing']
        }
        
        # Act
        result = self.service.create_content(
            db=self.mock_db,
            title=expected_content['title'],
            content=expected_content['content'],
            content_type=expected_content['content_type'],
            level=expected_content['level'],
            author_id=expected_content['author_id'],
            parent_id=expected_content['parent_id'],
            order=expected_content['order'],
            prerequisites=expected_content['prerequisites'],
            learning_objectives=expected_content['learning_objectives']
        )
        
        # Assert
        self.mock_db.add.assert_called_once()
        self.mock_db.commit.assert_called_once()
        self.assertEqual(result.title, expected_content['title'])
        self.assertEqual(result.content_type, expected_content['content_type'])
        
    def test_get_content_by_id_found(self):
        # Arrange
        mock_content = BookContent(
            id=self.sample_content_id,
            title='Test Chapter',
            content='Sample content',
            content_type='chapter',
            level=2,
            author_id=self.sample_author_id,
            order=1
        )
        self.mock_db.query.return_value.filter.return_value.first.return_value = mock_content
        
        # Act
        result = self.service.get_content_by_id(self.mock_db, self.sample_content_id)
        
        # Assert
        self.mock_db.query.assert_called_once()
        self.assertIsNotNone(result)
        self.assertEqual(result.id, self.sample_content_id)
        
    def test_get_content_by_id_not_found(self):
        # Arrange
        self.mock_db.query.return_value.filter.return_value.first.return_value = None
        
        # Act
        result = self.service.get_content_by_id(self.mock_db, self.sample_content_id)
        
        # Assert
        self.assertIsNone(result)
        
    def test_get_content_by_type(self):
        # Arrange
        mock_content_list = [
            BookContent(title='Chapter 1', content='content', content_type='chapter', level=2, author_id=self.sample_author_id, order=1),
            BookContent(title='Chapter 2', content='content', content_type='chapter', level=3, author_id=self.sample_author_id, order=2)
        ]
        self.mock_db.query.return_value.filter.return_value.all.return_value = mock_content_list
        
        # Act
        result = self.service.get_content_by_type(self.mock_db, 'chapter')
        
        # Assert
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0].content_type, 'chapter')
        
    def test_update_content_success(self):
        # Arrange
        existing_content = BookContent(
            id=self.sample_content_id,
            title='Old Title',
            content='Old content',
            content_type='chapter',
            level=2,
            author_id=self.sample_author_id,
            order=1
        )
        self.mock_db.query.return_value.filter.return_value.first.return_value = existing_content
        
        new_title = 'Updated Title'
        new_content = 'Updated content'
        
        # Act
        result = self.service.update_content(
            db=self.mock_db,
            content_id=self.sample_content_id,
            title=new_title,
            content=new_content
        )
        
        # Assert
        self.assertIsNotNone(result)
        self.assertEqual(result.title, new_title)
        self.assertEqual(result.content, new_content)
        self.mock_db.commit.assert_called_once()
        
    def test_update_content_not_found(self):
        # Arrange
        self.mock_db.query.return_value.filter.return_value.first.return_value = None
        
        # Act
        result = self.service.update_content(
            db=self.mock_db,
            content_id=self.sample_content_id,
            title='New Title'
        )
        
        # Assert
        self.assertIsNone(result)
        
    def test_delete_content_success(self):
        # Arrange
        existing_content = BookContent(
            id=self.sample_content_id,
            title='To be deleted',
            content='content',
            content_type='chapter',
            level=2,
            author_id=self.sample_author_id,
            order=1
        )
        self.mock_db.query.return_value.filter.return_value.first.return_value = existing_content
        
        # Act
        result = self.service.delete_content(self.mock_db, self.sample_content_id)
        
        # Assert
        self.assertTrue(result)
        self.mock_db.delete.assert_called_once_with(existing_content)
        self.mock_db.commit.assert_called_once()
        
    def test_delete_content_not_found(self):
        # Arrange
        self.mock_db.query.return_value.filter.return_value.first.return_value = None
        
        # Act
        result = self.service.delete_content(self.mock_db, self.sample_content_id)
        
        # Assert
        self.assertFalse(result)


if __name__ == '__main__':
    unittest.main()