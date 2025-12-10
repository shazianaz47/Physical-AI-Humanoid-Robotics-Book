# Data Model: Docusaurus Book Builder for Physical AI & Humanoid Robotics

## Entities

### BookContent
- **id**: UUID (primary key)
- **title**: String (required)
- **content**: String (Markdown/MDX format, required)
- **contentType**: Enum (module, chapter, lesson, exercise, project, glossary)
- **level**: Integer (1-5, representing difficulty level)
- **prerequisites**: Array of BookContent.id (optional)
- **learningObjectives**: Array of strings (optional)
- **createdAt**: DateTime (required)
- **updatedAt**: DateTime (required)
- **authorId**: UUID (foreign key to User, required)
- **parentId**: UUID (foreign key to parent BookContent for hierarchy, optional)
- **order**: Integer (for ordering within parent, required)

### User
- **id**: UUID (primary key)
- **email**: String (unique, required)
- **passwordHash**: String (required)
- **role**: Enum (student, instructor, admin, contentCreator)
- **preferences**: JSON (for personalization settings)
- **createdAt**: DateTime (required)
- **lastLoginAt**: DateTime (optional)
- **isEmailVerified**: Boolean (default: false)

### UserProgress
- **id**: UUID (primary key)
- **userId**: UUID (foreign key to User, required)
- **contentId**: UUID (foreign key to BookContent, required)
- **status**: Enum (not_started, in_progress, completed)
- **completionPercentage**: Integer (0-100)
- **lastAccessedAt**: DateTime (required)
- **notes**: Text (optional)

### ChatbotInteraction
- **id**: UUID (primary key)
- **userId**: UUID (foreign key to User, optional for anonymous users)
- **query**: Text (required)
- **response**: Text (required)
- **sourceReferences**: Array of BookContent.id (required, from which content the response was generated)
- **timestamp**: DateTime (required)
- **confidenceScore**: Float (0-1, required)

### Translation
- **id**: UUID (primary key)
- **contentId**: UUID (foreign key to BookContent, required)
- **targetLanguage**: String (ISO 639-1 code, required)
- **translatedContent**: Text (required)
- **status**: Enum (pending, approved, rejected)
- **translatorId**: UUID (foreign key to User, optional)
- **createdAt**: DateTime (required)
- **updatedAt**: DateTime (required)

### UserPersonalization
- **id**: UUID (primary key)
- **userId**: UUID (foreign key to User, required)
- **preferenceKey**: String (required)
- **preferenceValue**: JSON (required)
- **createdAt**: DateTime (required)
- **updatedAt**: DateTime (required)

## Relationships

- BookContent has parent-child relationships (hierarchical structure)
- User creates multiple BookContent items
- User has multiple UserProgress records
- User has multiple ChatbotInteraction records
- BookContent has multiple Translation records
- User has multiple UserPersonalization records

## Validation Rules

1. **BookContent**:
   - Title must be 1-200 characters
   - Content type must be one of the defined enum values
   - Level must be between 1-5
   - Order must be unique within parent context

2. **User**:
   - Email must be unique and valid format
   - Password must be at least 8 characters with complexity requirements
   - Role must be one of the defined enum values

3. **UserProgress**:
   - User and content combination must be unique
   - Status must be one of the defined enum values
   - Completion percentage must be between 0-100

4. **ChatbotInteraction**:
   - Query and response must not be empty
   - Confidence score must be between 0-1
   - Source references must point to valid BookContent items

5. **Translation**:
   - Content ID must point to a valid BookContent item
   - Target language must be a valid ISO 639-1 code
   - Status must be one of the defined enum values

## State Transitions

### BookContent
- Draft → Review → Published (for content creation workflow)

### UserProgress
- not_started → in_progress → completed (for learning progress)

### Translation
- pending → approved/rejected (for translation review process)