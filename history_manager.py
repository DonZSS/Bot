#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Модуль для управления историей проверок
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Optional


class HistoryManager:
    def __init__(self, history_file: str = "check_history.json"):
        self.history_file = history_file
        self.history: List[Dict] = self.load_history()
    
    def load_history(self) -> List[Dict]:
        """Загрузка истории из файла"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return []
        return []
    
    def save_history(self):
        """Сохранение истории в файл"""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except IOError as e:
            print(f"Ошибка сохранения истории: {e}")
    
    def add_check_session(self, inspector_name: str, file_name: str, 
                         total_items: int, checked_items: int) -> str:
        """Добавление новой сессии проверки"""
        session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        session = {
            'session_id': session_id,
            'date': datetime.now().isoformat(),
            'inspector': inspector_name,
            'file_name': file_name,
            'total_items': total_items,
            'checked_items': checked_items,
            'completion_rate': (checked_items / total_items * 100) if total_items > 0 else 0,
            'items': []
        }
        
        self.history.append(session)
        self.save_history()
        return session_id
    
    def add_checked_item(self, session_id: str, barcode: str, name: str):
        """Добавление проверенного товара в сессию"""
        for session in self.history:
            if session['session_id'] == session_id:
                session['items'].append({
                    'barcode': barcode,
                    'name': name,
                    'check_time': datetime.now().isoformat()
                })
                self.save_history()
                break
    
    def get_recent_sessions(self, limit: int = 10) -> List[Dict]:
        """Получение последних сессий"""
        return sorted(self.history, key=lambda x: x['date'], reverse=True)[:limit]
    
    def get_session_by_id(self, session_id: str) -> Optional[Dict]:
        """Получение сессии по ID"""
        for session in self.history:
            if session['session_id'] == session_id:
                return session
        return None
    
    def get_statistics(self) -> Dict:
        """Получение общей статистики"""
        if not self.history:
            return {
                'total_sessions': 0,
                'total_items_checked': 0,
                'average_completion_rate': 0,
                'most_active_inspector': 'Нет данных'
            }
        
        total_sessions = len(self.history)
        total_items_checked = sum(session['checked_items'] for session in self.history)
        avg_completion_rate = sum(session['completion_rate'] for session in self.history) / total_sessions
        
        # Находим самого активного проверяющего
        inspector_stats = {}
        for session in self.history:
            inspector = session['inspector']
            if inspector not in inspector_stats:
                inspector_stats[inspector] = 0
            inspector_stats[inspector] += session['checked_items']
        
        most_active_inspector = max(inspector_stats.items(), key=lambda x: x[1])[0] if inspector_stats else 'Нет данных'
        
        return {
            'total_sessions': total_sessions,
            'total_items_checked': total_items_checked,
            'average_completion_rate': avg_completion_rate,
            'most_active_inspector': most_active_inspector
        }