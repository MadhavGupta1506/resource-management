# Quick Start - Alembic Setup Complete! 

## ✅ What's Done

1. ✅ Alembic installed and initialized
2. ✅ Configuration set up for async SQLAlchemy  
3. ✅ Initial migration created for User model
4. ✅ Migration helper script created (`migrate.py`)
5. ✅ Auto table creation removed from app startup

## 🚀 Getting Started

### Option 1: Fresh Database (No existing users table)

If you haven't created the users table yet, simply run:

```bash
python migrate.py upgrade
```

This will create the users table using Alembic.

### Option 2: Existing users Table

If the users table already exists (created by the old `Base.metadata.create_all`), you have two options:

**A) Mark database as up-to-date (Recommended)**
```bash
python migrate.py stamp
```
This tells Alembic "the database is already at this state" without running the migration.

**B) Drop and recreate**
```bash
# In psql or your database client:
DROP TABLE users;

# Then run migration:
python migrate.py upgrade
```

## 📝 Daily Usage

### Creating a new migration
```bash
python migrate.py create "Add user profile fields"
```

### Applying migrations
```bash
python migrate.py upgrade
```

### Rolling back
```bash
python migrate.py downgrade
```

### Checking status
```bash
python migrate.py current
python migrate.py history
```

## 🔧 Manual Commands (if you prefer)

```bash
# Upgrade
python -m alembic upgrade head

# Create migration  
python -m alembic revision --autogenerate -m "message"

# Downgrade
python -m alembic downgrade -1

# Check current
python -m alembic current
```

## 📚 Full Documentation

See [ALEMBIC_GUIDE.md](ALEMBIC_GUIDE.md) for complete documentation.

## ⚠️ Important Notes

- **Tables are no longer auto-created** on app startup
- **Always use Alembic** to manage schema changes
- **Review auto-generated migrations** before applying
- **Commit migration files** to version control

## 🎯 Next Steps

1. Run `python migrate.py stamp` (if users table exists) OR `python migrate.py upgrade` (if fresh)
2. Start adding new models and creating migrations
3. Restart your app - it will no longer auto-create tables

Happy migrating! 🚀
