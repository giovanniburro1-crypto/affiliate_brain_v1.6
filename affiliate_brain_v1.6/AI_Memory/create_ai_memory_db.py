"""
AI_MEMORY DATABASE CREATION SCRIPT
Creates the SQLite database for AI learning, patterns, and decision memory
"""

import sqlite3
import os
from datetime import datetime

def create_ai_memory_database():
    """
    Creates ai_memory.db with all necessary tables
    """
    
    # Database path
    db_path = 'AI_Memory/ai_memory.db'
    
    # Check if directory exists
    os.makedirs('AI_Memory', exist_ok=True)
    
    # Connect
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("🔨 Creating AI Memory Database...")
    
    # ===== TABLE 1: LEARNED PATTERNS =====
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS learned_patterns (
            pattern_id TEXT PRIMARY KEY,
            pattern_type TEXT NOT NULL,
            combo TEXT NOT NULL,
            avg_roi REAL,
            total_profit REAL,
            sample_size INTEGER,
            confidence REAL,
            discovered_date TEXT,
            last_updated TEXT,
            is_active BOOLEAN DEFAULT 1
        )
    """)
    print("✅ Table 'learned_patterns' created")
    
    # ===== TABLE 2: DECISION HISTORY =====
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS decision_history (
            decision_id TEXT PRIMARY KEY,
            campaign_id TEXT NOT NULL,
            campaign_name TEXT,
            timestamp TEXT NOT NULL,
            
            -- Snapshot data (JSON)
            snapshot TEXT,
            
            -- Bot recommendation
            bot_verdict TEXT,
            bot_confidence REAL,
            bot_reasoning TEXT,
            
            -- AI Council recommendation
            ai_verdict TEXT,
            ai_confidence REAL,
            ai_reasoning TEXT,
            
            -- User choice
            user_choice TEXT,
            user_action TEXT,
            recheck_days INTEGER,
            
            -- Outcome (filled later)
            outcome TEXT,
            who_was_right TEXT,
            
            -- Processing
            processed BOOLEAN DEFAULT 0,
            recheck_date TEXT
        )
    """)
    print("✅ Table 'decision_history' created")
    
    # ===== TABLE 3: AGENT PERFORMANCE =====
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS agent_performance (
            agent_name TEXT NOT NULL,
            date TEXT NOT NULL,
            total_decisions INTEGER DEFAULT 0,
            correct_decisions INTEGER DEFAULT 0,
            accuracy REAL DEFAULT 0,
            confidence_avg REAL DEFAULT 0,
            PRIMARY KEY (agent_name, date)
        )
    """)
    print("✅ Table 'agent_performance' created")
    
    # ===== TABLE 4: PATTERN PERFORMANCE =====
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pattern_performance (
            pattern_id TEXT PRIMARY KEY,
            times_applied INTEGER DEFAULT 0,
            times_successful INTEGER DEFAULT 0,
            success_rate REAL DEFAULT 0,
            avg_profit_impact REAL DEFAULT 0,
            last_used TEXT
        )
    """)
    print("✅ Table 'pattern_performance' created")
    
    # ===== TABLE 5: LESSONS LEARNED =====
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS lessons_learned (
            lesson_id TEXT PRIMARY KEY,
            situation TEXT,
            ai_said TEXT,
            user_chose TEXT,
            outcome TEXT,
            learning TEXT,
            applied_to TEXT,
            created_date TEXT
        )
    """)
    print("✅ Table 'lessons_learned' created")
    
    # ===== TABLE 6: ACTIVE TESTS =====
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS active_tests (
            test_id TEXT PRIMARY KEY,
            test_type TEXT,
            hypothesis TEXT,
            token1 TEXT,
            expected_roi TEXT,
            budget REAL,
            started_at TEXT,
            status TEXT DEFAULT 'ACTIVE',
            result TEXT,
            completed_at TEXT
        )
    """)
    print("✅ Table 'active_tests' created")
    
    # ===== TABLE 7: PARTNER STOPS =====
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS partner_stops (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            campaign_token1 TEXT,
            source TEXT,
            reason TEXT,
            reported_by TEXT,
            created_at TEXT
        )
    """)
    print("✅ Table 'partner_stops' created")
    
    # ===== INSERT INITIAL AGENT RECORDS =====
    agents = ['BOT', 'ANALYST', 'STRATEGIST', 'RISK_MANAGER', 'MONETIZER', 'CEO']
    today = datetime.now().strftime('%Y-%m-%d')
    
    for agent in agents:
        cursor.execute("""
            INSERT OR IGNORE INTO agent_performance 
            (agent_name, date, total_decisions, correct_decisions, accuracy, confidence_avg)
            VALUES (?, ?, 0, 0, 0, 0.75)
        """, (agent, today))
    
    print(f"✅ Initialized {len(agents)} agents for {today}")
    
    # ===== CREATE INDEXES =====
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_decision_campaign ON decision_history(campaign_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_decision_processed ON decision_history(processed)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_pattern_active ON learned_patterns(is_active)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_tests_status ON active_tests(status)")
    
    print("✅ Indexes created")
    
    # Commit and close
    conn.commit()
    conn.close()
    
    print(f"\n🎉 AI Memory Database created successfully at: {db_path}")
    print(f"📊 Total tables: 7")
    print(f"🤖 Agents initialized: {len(agents)}")

if __name__ == "__main__":
    create_ai_memory_database()
