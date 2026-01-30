import pandas as pd
import sqlite3
from datetime import datetime
from pathlib import Path


class BionomExcelLoader:
    
    def __init__(self, db_path):
        self.db_path = db_path
        self.batch_size = 5000
    
    def load_excel(self, file_obj):
        try:
            print("🔄 Reading Excel file...")
            df = pd.read_excel(file_obj, sheet_name=0)
            print(f"📊 Loaded {len(df)} rows")
            
            df = self._process_data(df)
            print(f"✅ Processed {len(df)} rows")
            
            self._save_to_database(df)
            print("✅ Saved to database")
            
            return f"✅ Loaded {len(df)} rows successfully"
        
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            import traceback
            traceback.print_exc()
            return f"❌ Error: {str(e)}"
    
    def _process_data(self, df):
        """Обрабатываем Binom Excel"""
        
        result = pd.DataFrame()
        
        result['click_id'] = df.get('Click ID', '')
        
        # Фиксим дату - если это Timestamp, конвертируем
        date_col = df.get('Date Click', datetime.now())
        if isinstance(date_col, pd.Series):
            result['date'] = pd.to_datetime(date_col).dt.date
        else:
            result['date'] = datetime.now().date()
        
        result['campaign'] = df.get('Campaign', 'Unknown').fillna('Unknown')
        result['offer'] = df.get('Offer', 'Unknown').fillna('Unknown')
        result['lander'] = df.get('Landing Page', 'Unknown').fillna('Unknown')
        result['path'] = df.get('Path', 'Unknown').fillna('Unknown')
        result['traffic_source'] = df.get('Traffic Source', 'Unknown').fillna('Unknown')
        result['os'] = df.get('OS', 'Unknown').fillna('Unknown')
        result['country'] = df.get('Country', 'Unknown').fillna('Unknown')
        
        result['clicks'] = 1
        result['conversions'] = df.get('Conversion', 0).fillna(0).astype(int)
        result['cost'] = pd.to_numeric(df.get('Cost', 0), errors='coerce').fillna(0.0)
        result['revenue'] = pd.to_numeric(df.get('Payout', 0), errors='coerce').fillna(0.0)
        
        for col in ['campaign', 'offer', 'lander', 'path', 'traffic_source', 'os', 'country', 'click_id']:
            result[col] = result[col].astype(str).str.strip()
        
        return result
    
    def _save_to_database(self, df):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS traffic_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                click_id TEXT UNIQUE,
                date DATE,
                campaign TEXT,
                offer TEXT,
                lander TEXT,
                path TEXT,
                traffic_source TEXT,
                os TEXT,
                country TEXT,
                clicks INTEGER,
                conversions INTEGER,
                cost REAL,
                revenue REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        for i in range(0, len(df), self.batch_size):
            batch = df.iloc[i:i+self.batch_size]
            
            try:
                batch.to_sql(
                    'traffic_stats',
                    conn,
                    if_exists='append',
                    index=False,
                    method='multi'
                )
                print(f"  ✓ {min(i + len(batch), len(df))}/{len(df)} rows inserted")
            except sqlite3.IntegrityError:
                print(f"  ⚠️ Skipping duplicates")
            except Exception as e:
                print(f"  ⚠️ Error: {str(e)}")
        
        conn.commit()
        conn.close()
