# Utilities

## 🔧 Tools for debugging and maintenance

### `redis_data_checker.py`
- View current Redis data
- Compare prices between different sources
- Monitor real-time updates

**Usage:**
```bash
cd utils
python redis_data_checker.py
```

### `fix_redis_consistency.py`
- Fix conflicting Redis data formats
- Clean up old/duplicate keys
- Verify data consistency

**Usage:**
```bash
cd utils
python fix_redis_consistency.py
```

## 🎯 When to use:
- **redis_data_checker.py**: To see what's currently in Redis
- **fix_redis_consistency.py**: If you have data conflicts or need cleanup