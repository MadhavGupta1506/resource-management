# Alembic Database Migrations Guide

## Overview

Alembic is now configured for managing database schema changes in this project. It's set up to work with async SQLAlchemy.

## Common Commands

All commands should be run from the project root directory.

### 1. Apply Migrations (Upgrade Database)

```bash
# Apply all pending migrations
python -m alembic upgrade head

# Apply migrations up to a specific revision
python -m alembic upgrade <revision_id>

# Apply one migration at a time
python -m alembic upgrade +1
```

### 2. Create a New Migration

```bash
# Auto-generate migration from model changes
python -m alembic revision --autogenerate -m "description of changes"

# Create empty migration (manual)
python -m alembic revision -m "description of changes"
```

### 3. Rollback Migrations (Downgrade)

```bash
# Rollback one migration
python -m alembic downgrade -1

# Rollback to a specific revision
python -m alembic downgrade <revision_id>

# Rollback all migrations
python -m alembic downgrade base
```

### 4. View Migration History

```bash
# Show current revision
python -m alembic current

# Show migration history
python -m alembic history

# Show verbose history with SQL
python -m alembic history --verbose
```

### 5. Other Useful Commands

```bash
# Show SQL that would be executed (don't apply)
python -m alembic upgrade head --sql

# Stamp database to specific revision (without running migrations)
python -m alembic stamp head
```

## Workflow for Schema Changes

### Adding a New Model or Modifying Existing Ones:

1. **Update your model** in `app/database.py` or create a new model file
   ```python
   # Example: Add a new field to User model
   class User(Base):
       __tablename__ = "users"
       # ... existing fields ...
       phone_number = Column(String, nullable=True)  # New field
   ```

2. **Generate migration**
   ```bash
   python -m alembic revision --autogenerate -m "Add phone_number to User"
   ```

3. **Review the generated migration**
   - Check the file in `alembic/versions/`
   - Verify the upgrade() and downgrade() functions
   - Adjust if necessary

4. **Apply the migration**
   ```bash
   python -m alembic upgrade head
   ```

## Important Notes

- **Always review auto-generated migrations** before applying them
- **Test migrations** in development before applying to production
- **Commit migration files** to version control
- **Migrations are ordered** by the revision chain, not by filename
- **The database URL** is loaded from `app/config.py` settings
- **Tables are no longer auto-created** - use Alembic to manage schema

## Configuration Files

- **alembic.ini**: Main configuration file
- **alembic/env.py**: Migration environment setup (configured for async)
- **alembic/versions/**: Directory containing all migration files

## Troubleshooting

### Migration shows "pass" with no changes

The table might already exist. Options:
1. Drop the table and rerun migration
2. Use `alembic stamp head` to mark current state
3. Manually edit the migration file

### Database out of sync with migrations

```bash
# Check current state
python -m alembic current

# Force stamp to specific revision
python -m alembic stamp <revision_id>
```

### Need to import new models

Edit `alembic/env.py` and add your import:
```python
from app.database import User, NewModel
```

## First Time Setup (Already Done)

✅ Alembic initialized
✅ env.py configured for async SQLAlchemy
✅ Database URL configured from settings
✅ User model imported
✅ Initial migration created

## Next Steps

Run the migration to apply it to your database:

```bash
python -m alembic upgrade head
```
