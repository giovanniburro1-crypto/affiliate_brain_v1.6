cat > ~/Desktop/affiliate_brain_v4/components/file_processor.py << 'EOFPROC'
import os
from pathlib import Path
from datetime import datetime
import shutil
from components.data_loader import BionomExcelLoader
from components.monetization_loader import MonetizationLoader
from components.sales_loader import SalesLoader


class FileProcessor:
    
    def __init__(self, input_dir, archive_dir, db_path):
        self.input_dir = Path(input_dir)
        self.archive_dir = Path(archive_dir)
        self.db_path = db_path
        
        self.input_dir.mkdir(parents=True, exist_ok=True)
        self.archive_dir.mkdir(parents=True, exist_ok=True)
        
        self.loader = BionomExcelLoader(str(db_path))
        self.mon_loader = MonetizationLoader(str(db_path))
        self.sales_loader = SalesLoader(str(db_path))
    
    def process_files(self):
        """Сканирует Input_Reports и обрабатывает все новые файлы"""
        
        # Основные файлы (Excel)
        excel_files = list(self.input_dir.glob("*.xlsx")) + list(self.input_dir.glob("*.xls"))
        excel_files = [f for f in excel_files if not any(x in f.name.lower() for x in ['пуш', 'push', 'дл', 'dl', 'sales', 'продажи'])]
        
        # Пуш файлы (CSV)
        push_files = [f for f in self.input_dir.glob("*.csv") if 'пуш' in f.name.lower() or 'push' in f.name.lower()]
        
        # DL файлы (CSV)
        dl_files = [f for f in self.input_dir.glob("*.csv") if 'дл' in f.name.lower() or 'dl' in f.name.lower()]
        
        # Sales файлы (Excel или CSV)
        sales_files = list(self.input_dir.glob("*.xlsx")) + list(self.input_dir.glob("*.xls")) + list(self.input_dir.glob("*.csv"))
        sales_files = [f for f in sales_files if 'sales' in f.name.lower() or 'продажи' in f.name.lower() or 'report_' in f.name.lower()]
        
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
        
        # Обрабатываем Sales
        for file_path in sales_files:
            results.append(self._process_sales_file(file_path))
        
        return results if results else None
    
    def _process_main_file(self, file_path):
        try:
            print(f"🔄 Processing MAIN: {file_path.name}")
            with open(file_path, 'rb') as f:
                result = self.loader.load_excel(f)
            archive_name = self._archive_file(file_path)
            return {
                'file': file_path.name,
                'type': 'Main Data',
                'status': 'success',
                'message': result,
                'archived_as': archive_name
            }
        except Exception as e:
            print(f"❌ Error: {str(e)}")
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
            return {
                'file': file_path.name,
                'type': 'Push Monetization',
                'status': 'success',
                'message': result,
                'archived_as': archive_name
            }
        except Exception as e:
            print(f"❌ Error: {str(e)}")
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
            return {
                'file': file_path.name,
                'type': 'DL Monetization',
                'status': 'success',
                'message': result,
                'archived_as': archive_name
            }
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            return {
                'file': file_path.name,
                'type': 'DL Monetization',
                'status': 'error',
                'message': str(e)
            }
    
    def _process_sales_file(self, file_path):
        try:
            print(f"🔄 Processing SALES: {file_path.name}")
            with open(file_path, 'rb') as f:
                result = self.sales_loader.load_sales(f)
            archive_name = self._archive_file(file_path)
            return {
                'file': file_path.name,
                'type': 'Sales',
                'status': 'success',
                'message': result,
                'archived_as': archive_name
            }
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            return {
                'file': file_path.name,
                'type': 'Sales',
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
EOFPROC