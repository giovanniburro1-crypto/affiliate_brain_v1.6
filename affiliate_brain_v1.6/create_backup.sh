#!/bin/bash

# Бекап текущей директории
CURRENT_DIR=$(basename "$PWD")
PARENT_DIR=$(dirname "$PWD")
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_NAME="${CURRENT_DIR}_backup_${TIMESTAMP}"

echo "🔄 Creating backup..."
echo "📁 Project: $CURRENT_DIR"
echo "⏰ Timestamp: $TIMESTAMP"
echo ""

# Создаём папку backups в родительской директории
mkdir -p "$PARENT_DIR/backups"

# Создаём архив
cd "$PARENT_DIR"

tar -czf "backups/${BACKUP_NAME}.tar.gz" \
    --exclude="$CURRENT_DIR/__pycache__" \
    --exclude="$CURRENT_DIR/*.pyc" \
    --exclude="$CURRENT_DIR/.git" \
    --exclude="$CURRENT_DIR/venv" \
    --exclude="$CURRENT_DIR/backups" \
    "$CURRENT_DIR"

if [ $? -eq 0 ]; then
    echo "✅ Backup created!"
    echo "📍 Location: backups/${BACKUP_NAME}.tar.gz"
    
    SIZE=$(du -h "backups/${BACKUP_NAME}.tar.gz" | cut -f1)
    echo "📊 Size: $SIZE"
    
    echo ""
    echo "📋 All backups:"
    ls -lht backups/ | head -6
else
    echo "❌ Backup failed!"
    exit 1
fi

cd "$CURRENT_DIR"
echo ""
echo "🎉 Done!"
