import pandas as pd
import sqlite3
from datetime import datetime
from pathlib import Path
import re


class MonetizationLoader:
    
    def __init__(self, db_path):
        self.db_path = db_path
        self.batch_size = 5000
    
    def load_push(self, file_obj):
        """Загружает пуш монетизацию"""
        return self._load_monetization_file(file_obj, source='push')
    
    def load_dl(self, file_obj):
        """Загружает DL монетизацию"""
        return self._load_monetization_file(file_obj, source='dl')
    
    def load_sales(self, file_obj):
        """Загружает продажи (когда будет)"""
        return self._load_monetization_file(file_obj, source='sales')
    
    def _load_monetization_file(self, file_obj, source):
        try:
            print(f"🔄 Reading {source.upper()} file...")
            
            # Читаем с разделителем ;
            df = pd.read_csv(file_obj, sep=';')
            print(f"📊 Loaded {len(df)} rows")
            
            df = self._process_data(df, source)
            print(f"✅ Processed {len(df)} rows")
            
            self._save_to_database(df)
            print("✅ Saved to database")
            
            return f"✅ Loaded {len(df)} {source} records successfully"
        
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            import traceback
            traceback.print_exc()
            return f"❌ Error: {str(e)}"
    
    def _process_data(self, df, source):
        """Обрабатываем монетизацию данные"""
        
        result = pd.DataFrame()
        
        # Парсим Name - берём только число до первого _
        result['campaign_id'] = df['Name'].str.extract(r'^(\d+)')[0].astype(str)
        
        # Очищаем Revenue от $ и конвертируем
        result['revenue'] = df['Revenue'].str.replace('$', '').str.replace(' ', '').astype(float)
        result['cost'] = df['Cost'].str.replace('$', '').str.replace(' ', '').astype(float)
        result['profit'] = df['Profit'].str.replace('$', '').str.replace(' ', '').astype(float)
        
        result['source'] = source
        result['date'] = datetime.now().date()
        
        return result
    
    def _save_to_database(self, df):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Создаём таблицу
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS additional_monetization (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                campaign_id TEXT,
                revenue REAL,
                cost REAL,
                profit REAL,
                source TEXT,
                date DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Вставляем батчами
        for i in range(0, len(df), self.batch_size):
            batch = df.iloc[i:i+self.batch_size]
            
            try:
                batch.to_sql(
                    'additional_monetization',
                    conn,
                    if_exists='append',
                    index=False,
                    method='multi'
                )
                print(f"  ✓ {min(i + len(batch), len(df))}/{len(df)} rows inserted")
            except Exception as e:
                print(f"  ⚠️ Error: {str(e)}")
        
        conn.commit()
        conn.close()
