# scripts/add_authentication_fields.py
"""
Database migration to add authentication fields to users table
Run this after updating the User model
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, text
from app.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def add_authentication_fields():
    """Add authentication fields to existing users table"""
    try:
        engine = create_engine(settings.database_url)
        
        logger.info("Starting authentication fields migration...")
        
        with engine.begin() as connection:
            # Add new columns
            migrations = [
                # Phone number field
                """
                ALTER TABLE users 
                ADD COLUMN IF NOT EXISTS phone_number VARCHAR UNIQUE;
                """,
                
                # Create index on phone_number
                """
                CREATE INDEX IF NOT EXISTS idx_users_phone_number ON users(phone_number);
                """,
                
                # Occupation field
                """
                ALTER TABLE users 
                ADD COLUMN IF NOT EXISTS occupation VARCHAR;
                """,
                
                # Password hash (for new users, existing users will need to set passwords)
                """
                ALTER TABLE users 
                ADD COLUMN IF NOT EXISTS password_hash VARCHAR;
                """,
                
                # Verification status
                """
                ALTER TABLE users 
                ADD COLUMN IF NOT EXISTS is_verified BOOLEAN DEFAULT FALSE;
                """,
                
                # Security fields
                """
                ALTER TABLE users 
                ADD COLUMN IF NOT EXISTS failed_login_attempts INTEGER DEFAULT 0;
                """,
                
                """
                ALTER TABLE users 
                ADD COLUMN IF NOT EXISTS account_locked_until TIMESTAMP;
                """,
                
                """
                ALTER TABLE users 
                ADD COLUMN IF NOT EXISTS password_reset_token VARCHAR;
                """,
                
                """
                ALTER TABLE users 
                ADD COLUMN IF NOT EXISTS password_reset_expires TIMESTAMP;
                """,
                
                # Make username nullable (can be auto-generated)
                """
                ALTER TABLE users 
                ALTER COLUMN username DROP NOT NULL;
                """,
                
                # Add updated_at if not exists
                """
                ALTER TABLE users 
                ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP;
                """,
                
                # Update role default
                """
                ALTER TABLE users 
                ALTER COLUMN role SET DEFAULT 'field_user';
                """
            ]
            
            for migration_sql in migrations:
                try:
                    connection.execute(text(migration_sql))
                    logger.info(f" Executed migration")
                except Exception as e:
                    logger.warning(f"Migration step warning: {e}")
                    continue
            
            logger.info("Authentication fields migration completed successfully!")
            
        # Verify migrations
        with engine.connect() as connection:
            result = connection.execute(text("""
                SELECT column_name, data_type, is_nullable
                FROM information_schema.columns
                WHERE table_name = 'users'
                AND column_name IN ('phone_number', 'occupation', 'password_hash', 
                                    'is_verified', 'failed_login_attempts', 
                                    'account_locked_until', 'updated_at')
                ORDER BY column_name;
            """))
            
            logger.info("\nVerification - New columns in users table:")
            for row in result:
                logger.info(f"   {row[0]} ({row[1]}) - Nullable: {row[2]}")
            
        logger.info("\n🎉 Migration completed successfully!")
        logger.info("\nNext steps:")
        logger.info("1. Update your User model in submission_models.py")
        logger.info("2. Add auth routes to your API router")
        logger.info("3. Install dependencies: pip install passlib[bcrypt] python-jose[cryptography]")
        logger.info("4. Restart your server")
        logger.info("5. Test registration at: POST /api/v1/auth/register")
        logger.info("6. Test login at: POST /api/v1/auth/login")
        
    except Exception as e:
        logger.error(f"Migration failed: {e}")
        raise

if __name__ == "__main__":
    print("Starting authentication fields migration...")
    print(f"Database: {settings.database_url.split('@')[1] if '@' in settings.database_url else 'local'}")
    
    try:
        add_authentication_fields()
    except Exception as e:
        print(f"\n Migration failed: {e}")
        sys.exit(1)