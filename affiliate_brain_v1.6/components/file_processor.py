import os
from pathlib import Path
from datetime import datetime
import shutil
from components.data_loader import BionomExcelLoader
from components.monetization_loader import MonetizationLoader
import sqlite3
import re


class FileProcessor:
    
    def __init__(self, input_dir, archive_dir, db_path):
        self.input_dir = Path(input_dir)
        self.archive_dir = Path(archive_dir)
        self.db_path = db_path
        
        self.input_dir.mkdir(parents=True, exist_ok=True)
        self.archive_dir.mkdir(parents=True, exist_ok=True)
        
        self.loader = BionomExcelLoader(str(db_path))
        self.mon_loader = MonetizationLoader(str(db_path))
    
    def process_files(self):
        """Сканирует Input_Reports и обрабатывает все новые файлы"""
        
        # Основные файлы (Excel)
        excel_files = list(self.input_dir.glob("*.xlsx")) + list(self.input_dir.glob("*.xls"))
        
        # Пуш файлы (CSV с пуш/push в названии)
        push_files = [f for f in self.input_dir.glob("*.csv") if 'пуш' in f.name.lower() or 'push' in f.name.lower()]
        
        # DL файлы (CSV с дл/dl в названии)
        dl_files = [f for f in self.input_dir.glob("*.csv") if 'дл' in f.name.lower() or 'dl' in f.name.lower()]
        
        results = []
        
        # Обрабатываем основные файлы
        for file_path in excel_files:
            results.append(self._process_main_file(file_path))
        
        # Обрабатываем пуш
        for file_path in push_files:
            results.append(self._process_push_file(file_path))
        
        # Обрабатываем DL
        for file_path in dl_files:
            results.append(self._process_dl_file(file_path))
        
        return results if results else None
    
    def _process_main_file(self, file_path):
        try:
            print(f"🔄 Processing MAIN: {file_path.name}")
            
            with open(file_path, 'rb') as f:
                result = self.loader.load_excel(f)
            
            archive_name = self._archive_file(file_path)
            print(f"✅ Archived: {archive_name}")
            # После загрузки основного трафика — пытаемся перематчить сирот
            try:
                self.match_orphans()
            except Exception:
                pass
            
            return {
                'file': file_path.name,
                'type': 'Main Data',
                'status': 'success',
                'message': result,
                'archived_as': archive_name
            }
        except Exception as e:
            print(f"❌ Error processing {file_path.name}: {str(e)}")
            return {
                'file': file_path.name,
                'type': 'Main Data',
                'status': 'error',
                'message': str(e)
            }
    
    def _process_push_file(self, file_path):
        try:
            print(f"🔄 Processing PUSH: {file_path.name}")
            
            with open(file_path, 'rb') as f:
                result = self.mon_loader.load_push(f)
            
            archive_name = self._archive_file(file_path)
            print(f"✅ Archived: {archive_name}")
            # После загрузки пуша — пробуем перематчить сирот
            try:
                self.match_orphans()
            except Exception:
                pass
            
            return {
                'file': file_path.name,
                'type': 'Push Monetization',
                'status': 'success',
                'message': result,
                'archived_as': archive_name
            }
        except Exception as e:
            print(f"❌ Error processing {file_path.name}: {str(e)}")
            return {
                'file': file_path.name,
                'type': 'Push Monetization',
                'status': 'error',
                'message': str(e)
            }
    
    def _process_dl_file(self, file_path):
        try:
            print(f"🔄 Processing DL: {file_path.name}")
            
            with open(file_path, 'rb') as f:
                result = self.mon_loader.load_dl(f)
            
            archive_name = self._archive_file(file_path)
            print(f"✅ Archived: {archive_name}")
            # После загрузки DL — пробуем перематчить сирот
            try:
                self.match_orphans()
            except Exception:
                pass
            
            return {
                'file': file_path.name,
                'type': 'DL Monetization',
                'status': 'success',
                'message': result,
                'archived_as': archive_name
            }
        except Exception as e:
            print(f"❌ Error processing {file_path.name}: {str(e)}")
            return {
                'file': file_path.name,
                'type': 'DL Monetization',
                'status': 'error',
                'message': str(e)
            }
    
    def _archive_file(self, file_path):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_stem = file_path.stem
        file_suffix = file_path.suffix
        archive_name = f"{file_stem}_{timestamp}{file_suffix}"
        archive_path = self.archive_dir / archive_name
        
        shutil.move(str(file_path), str(archive_path))
        return archive_name

    def match_orphans(self):
        """Ищет родителей для записей в таблице `orphans` и перемещает их в additional_monetization.

        Логика:
        - Берём `token1_prefix` из orphans; если пустой — извлекаем цифры из `token1`.
        - Ищем запись в `traffic_stats` по `token1 LIKE '{prefix}%'` или `click_id LIKE '%{prefix}%'`.
        - Если найден — добавляем запись в `additional_monetization` и удаляем из orphans.
        """
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='orphans'")
        if not cursor.fetchone():
            conn.close()
            return 0

        cursor.execute("SELECT id, date, campaign_id, token1, token1_prefix, source, revenue, profit FROM orphans")
        orphans = cursor.fetchall()

        moved = 0
        for orphan in orphans:
            orphan_id, date, campaign_id, token1, token_prefix, source, revenue, profit = orphan

            # если нет префикса — извлекаем ведущие цифры из token1
            if not token_prefix:
                if token1:
                    m = re.match(r"(\d+)", str(token1))
                    token_prefix = m.group(1) if m else ''

            if not token_prefix:
                continue

            # Попытаемся найти родительскую запись в traffic_stats — сначала по token1, затем по click_id
            cursor.execute("PRAGMA table_info(traffic_stats)")
            cols = [r[1] for r in cursor.fetchall()]

            found = False
            if 'token1' in cols:
                cursor.execute("SELECT COUNT(*) FROM traffic_stats WHERE token1 LIKE ?", (f"{token_prefix}%",))
                if cursor.fetchone()[0] > 0:
                    found = True

            if not found and 'click_id' in cols:
                cursor.execute("SELECT COUNT(*) FROM traffic_stats WHERE click_id LIKE ?", (f"%{token_prefix}%",))
                if cursor.fetchone()[0] > 0:
                    found = True

            if found:
                # Вставляем/обновляем в additional_monetization
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS additional_monetization (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        date TEXT,
                        campaign_id TEXT,
                        token1 TEXT,
                        source TEXT,
                        revenue REAL,
                        cost REAL,
                        profit REAL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        UNIQUE(date, campaign_id, token1, source)
                    )
                """)

                try:
                    cursor.execute("""
                        INSERT INTO additional_monetization
                        (date, campaign_id, token1, source, revenue, cost, profit)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (date, campaign_id, token1, source, revenue, 0, profit))
                except sqlite3.IntegrityError:
                    cursor.execute("""
                        UPDATE additional_monetization SET revenue = ?, cost = ?, profit = ?
                        WHERE date = ? AND campaign_id = ? AND token1 = ? AND source = ?
                    """, (revenue, 0, profit, date, campaign_id, token1, source))

                cursor.execute("DELETE FROM orphans WHERE id = ?", (orphan_id,))
                moved += 1

        conn.commit()
        conn.close()

        if moved:
            print(f"✅ Matched orphans with parents: {moved}")

        return moved
