"""
Migration script to set up production database
Run this after creating the database with DATABASE_SETUP.sql
"""

import asyncio
import asyncpg
from datetime import datetime, timedelta
import random
import hashlib

DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/ai_alchemist"

async def generate_demo_data():
    """Generate demo data for testing"""
    conn = await asyncpg.connect(DATABASE_URL)
    
    try:
        print("🚀 Starting migration...")
        
        # Check if data already exists
        count = await conn.fetchval("SELECT COUNT(*) FROM clients")
        if count > 0:
            print(f"✅ Database already has {count} clients. Skipping demo data generation.")
            return
        
        print("📝 Generating demo data...")
        
        # Generate some demo security events for existing clients
        clients = await conn.fetch("SELECT id FROM clients")
        
        if not clients:
            print("❌ No clients found. Run DATABASE_SETUP.sql first!")
            return
        
        event_types = ['authentication', 'access_control', 'error', 'security_threat', 'general']
        severities = ['critical', 'high', 'medium', 'low', 'info']
        users = ['john@example.com', 'sarah@example.com', 'admin@example.com', 'user@example.com']
        ips = ['192.168.1.1', '10.0.0.1', '172.16.0.1', '203.0.113.1']
        
        print("📊 Creating sample security events...")
        
        for client in clients:
            client_id = client['id']
            
            # Generate 50 events per client
            for i in range(50):
                timestamp = datetime.utcnow() - timedelta(hours=random.randint(0, 72))
                event_type = random.choice(event_types)
                severity = random.choice(severities)
                user = random.choice(users)
                ip = random.choice(ips)
                
                raw_log = f"{timestamp.isoformat()} | {severity.upper()} | User {user} from {ip} - {event_type}"
                
                await conn.execute("""
                    INSERT INTO security_events 
                    (client_id, event_type, severity, source_ip, user_identifier, 
                     timestamp, raw_log, parsed_data, is_anomaly, threat_score, created_at)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, NOW())
                """, 
                    client_id,
                    event_type,
                    severity,
                    ip,
                    user,
                    timestamp,
                    raw_log,
                    {'event_type': event_type, 'user': user, 'ip': ip},
                    random.random() > 0.9,  # 10% anomalies
                    random.randint(0, 100)
                )
            
            print(f"  ✅ Created 50 events for client {client_id}")
        
        # Create some alerts
        print("🚨 Creating sample alerts...")
        
        critical_events = await conn.fetch("""
            SELECT id, client_id, event_type, severity, user_identifier
            FROM security_events 
            WHERE severity IN ('critical', 'high') 
            LIMIT 10
        """)
        
        for event in critical_events:
            await conn.execute("""
                INSERT INTO alerts 
                (client_id, event_id, alert_type, severity, confidence, status, 
                 title, description, created_at)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, NOW())
            """,
                event['client_id'],
                event['id'],
                event['event_type'],
                event['severity'],
                random.uniform(0.7, 0.99),
                random.choice(['open', 'investigating', 'resolved']),
                f"Security Alert: {event['event_type']}",
                f"Detected {event['severity']} severity event for user {event['user_identifier']}"
            )
        
        print(f"  ✅ Created {len(critical_events)} alerts")
        
        # Create notifications for users
        print("🔔 Creating sample notifications...")
        
        users_db = await conn.fetch("SELECT id FROM users LIMIT 3")
        
        for user in users_db:
            for i in range(5):
                await conn.execute("""
                    INSERT INTO notifications 
                    (user_id, type, severity, title, message, is_read, created_at)
                    VALUES ($1, $2, $3, $4, $5, $6, NOW())
                """,
                    user['id'],
                    random.choice(['alert', 'system', 'info']),
                    random.choice(['critical', 'high', 'medium', 'low']),
                    f"Notification {i+1}",
                    f"This is a sample notification message {i+1}",
                    random.random() > 0.5
                )
        
        print(f"  ✅ Created notifications for {len(users_db)} users")
        
        # Summary
        print("\n📊 Migration Summary:")
        
        stats = await conn.fetchrow("""
            SELECT 
                (SELECT COUNT(*) FROM clients) as clients,
                (SELECT COUNT(*) FROM users) as users,
                (SELECT COUNT(*) FROM security_events) as events,
                (SELECT COUNT(*) FROM alerts) as alerts,
                (SELECT COUNT(*) FROM notifications) as notifications
        """)
        
        print(f"  Clients: {stats['clients']}")
        print(f"  Users: {stats['users']}")
        print(f"  Security Events: {stats['events']}")
        print(f"  Alerts: {stats['alerts']}")
        print(f"  Notifications: {stats['notifications']}")
        
        print("\n✅ Migration complete!")
        print("\n🔑 Default Login:")
        print("  Email: demo_user@demo.com")
        print("  Password: demo_pass")
        print("\n🔑 API Keys:")
        
        api_keys = await conn.fetch("SELECT name, api_key FROM clients")
        for client in api_keys:
            print(f"  {client['name']}: {client['api_key']}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        raise
    finally:
        await conn.close()

if __name__ == "__main__":
    print("=" * 60)
    print("AI Alchemist - Production Migration")
    print("=" * 60)
    print()
    
    try:
        asyncio.run(generate_demo_data())
        print("\n🎉 Ready to use!")
        print("   Start backend: cd backend/app && python main.py")
        print("   Start frontend: cd frontend && npm run dev")
        print("   Login at: http://localhost:5174")
    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        print("\nMake sure:")
        print("  1. PostgreSQL is running")
        print("  2. Database 'ai_alchemist' exists")
        print("  3. DATABASE_SETUP.sql has been run")
        print("  4. Connection string is correct")
