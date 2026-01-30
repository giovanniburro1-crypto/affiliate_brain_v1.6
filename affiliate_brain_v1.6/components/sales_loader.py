import pandas as pd
import sqlite3
from datetime import datetime
import io


class SalesLoader:
    
    def __init__(self, db_path):
        self.db_path = db_path
        self.batch_size = 5000
    
    def load_sales(self, file_obj):
        """Загружает файл продажи"""
        try:
            print("🔄 Reading SALES file...")
            
            # Читаем как Excel
            df = pd.read_excel(file_obj, sheet_name=0, header=None)
            
            # Первая строка это заголовок
            df_parsed = self._parse_csv_in_excel(df)
            print(f"📊 Loaded {len(df_parsed)} rows")
            
            df_processed = self._process_data(df_parsed)
            print(f"✅ Processed {len(df_processed)} rows")
            
            self._save_to_database(df_processed)
            print("✅ Saved to database")
            
            return f"✅ Loaded {len(df_processed)} sales records successfully"
        
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            import traceback
            traceback.print_exc()
            return f"❌ Error: {str(e)}"
    
    def _parse_csv_in_excel(self, df):
        """Парсит CSV внутри Excel файла"""
        
        # Первая строка это заголовок
        header_line = str(df.iloc[0, 0])
        
        # Остальные строки это данные
        data_lines = []
        for idx in range(1, len(df)):
            data_lines.append(str(df.iloc[idx, 0]))
        
        # Собираем CSV
        csv_content = header_line + '\n' + '\n'.join(data_lines)
        
        # Парсим
        df_parsed = pd.read_csv(io.StringIO(csv_content), sep=';')
        
        return df_parsed
    
    def _process_data(self, df):
        """Обрабатываем данные продажи"""
        
        result = pd.DataFrame()
        
        # Берём дату
        date_col = df.columns[0]  # Первая колонка - дата
        result['date'] = pd.to_datetime(df[date_col]).dt.date
        
        # Берём Sub ID 1 (Campaign ID)
        sub_id_col = df.columns[1]  # Вторая колонка - Sub ID 1
        # Извлекаем только первый токен (число до первого _)
        result['campaign_id'] = df[sub_id_col].str.extract(r'^(\d+)')[0].astype(str)
        
        # Берём Revenue (последняя колонка)
        revenue_col = df.columns[-1]  # Последняя колонка - Доход
        result['revenue'] = pd.to_numeric(df[revenue_col], errors='coerce').fillna(0.0)
        
        result['source'] = 'sales'
        result['cost'] = 0.0  # Продажи не имеют стоимости
        result['profit'] = result['revenue']
        
        return result
    
    def _save_to_database(self, df):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Создаём таблицу если её нет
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
