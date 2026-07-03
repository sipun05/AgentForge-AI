import sys
import os
import time

# Add current directory to python path
sys.path.append(os.getcwd())

# Set environment
os.environ["DATABASE_URL"] = "sqlite:///./app.db"

try:
    from backend.app.database import Base, engine, SessionLocal
    from backend.app.models import User, ICPConfig, DiscoveryRun, Prospect, AgentLog, Tool, AgentConfig, Plugin
    from backend.app.auth import get_password_hash
    print("[OK] Successfully imported database and model definitions (v2.0)!")
except Exception as e:
    print(f"[ERROR] Failed to import database or models: {str(e)}")
    sys.exit(1)

# Initialize database schemas
try:
    # This also runs startup seed logic in main.py
    from backend.app.main import seed_default_platform_data
    Base.metadata.create_all(bind=engine)
    seed_default_platform_data()
    print("[OK] Successfully created database tables and seeded default tools & plugins!")
except Exception as e:
    print(f"[ERROR] Failed to initialize database: {str(e)}")
    sys.exit(1)

db = SessionLocal()
try:
    # 1. Verify Tools
    tools_count = db.query(Tool).count()
    print(f"[OK] Seeding Check: {tools_count} default Tools verified in registry.")
    
    # 2. Verify Plugins
    plugins_count = db.query(Plugin).count()
    print(f"[OK] Seeding Check: {plugins_count} default Plugins verified in marketplace.")

    # 3. Setup default user account
    test_email = "test@test.com"
    test_password = "password123"
    
    existing_user = db.query(User).filter(User.email == test_email).first()
    if not existing_user:
        user = User(
            email=test_email,
            hashed_password=get_password_hash(test_password),
            is_active=True
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        print(f"[OK] Created default demo account: Email: '{test_email}' | Password: '{test_password}'")
    else:
        user = existing_user
        print(f"[INFO] Demo user account '{test_email}' already exists.")

    # 4. Setup default custom agents templates
    from backend.app.routes.agents import check_and_seed_agents
    check_and_seed_agents(db, user.id)
    agents_count = db.query(AgentConfig).filter(AgentConfig.user_id == user.id).count()
    print(f"[OK] Seeding Check: {agents_count} Custom Agents registered in Builder database.")
        
    # 5. Create default ICP Configuration
    existing_icp = db.query(ICPConfig).filter(ICPConfig.user_id == user.id).first()
    if not existing_icp:
        icp = ICPConfig(
            user_id=user.id,
            name="US Fintech Series A hiring SDRs",
            min_size=50,
            max_size=300,
            industries="Fintech, SaaS",
            triggers="Series A Funding, Hiring Surge",
            personas="VP of Human Resources, VP of Sales",
            geography="United States"
        )
        db.add(icp)
        db.commit()
        print("[OK] Created default ICP template profile!")
    else:
        print("[INFO] Sample ICP template profiles already loaded.")
        
    print("\n--- Platform database verification successfully completed! ---")
    print("Run the system using: 'python run.py'")
    print("Authentication Credentials:")
    print("   Email:    test@test.com")
    print("   Password: password123")
except Exception as e:
    print(f"[ERROR] Error during database validation: {str(e)}")
finally:
    db.close()
