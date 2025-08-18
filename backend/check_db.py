#!/usr/bin/env python3
import sqlite3
import pandas as pd
from datetime import datetime

def check_copy_trades():
    """Check for duplicate copy trades in the database"""
    try:
        # Connect to database
        conn = sqlite3.connect('copyarena.db')
        
        print("=== COPY TRADES TABLE (Recent 20) ===")
        df = pd.read_sql_query('''
            SELECT 
                id,
                master_ticket, 
                follower_ticket,
                follow_id,
                status, 
                created_at,
                executed_at,
                copy_hash
            FROM copy_trades 
            ORDER BY created_at DESC 
            LIMIT 20
        ''', conn)
        print(df.to_string())
        
        print("\n=== COPY TRADE DUPLICATES BY MASTER TICKET ===")
        duplicates = pd.read_sql_query('''
            SELECT 
                master_ticket, 
                follow_id, 
                COUNT(*) as count, 
                status,
                GROUP_CONCAT(id) as copy_trade_ids
            FROM copy_trades 
            WHERE status IN ('pending', 'executed')
            GROUP BY master_ticket, follow_id, status
            HAVING COUNT(*) > 1
            ORDER BY count DESC
        ''', conn)
        print(duplicates.to_string())
        
        print("\n=== ALL COPY TRADES BY FOLLOW RELATIONSHIP ===")
        by_follow = pd.read_sql_query('''
            SELECT 
                follow_id,
                COUNT(*) as total_copy_trades,
                SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END) as pending,
                SUM(CASE WHEN status = 'executed' THEN 1 ELSE 0 END) as executed,
                SUM(CASE WHEN status = 'closed' THEN 1 ELSE 0 END) as closed,
                SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed
            FROM copy_trades
            GROUP BY follow_id
            ORDER BY total_copy_trades DESC
        ''', conn)
        print(by_follow.to_string())
        
        print("\n=== USERS AND FOLLOW RELATIONSHIPS ===")
        users_follows = pd.read_sql_query('''
            SELECT 
                u1.username as follower,
                u2.username as master,
                f.id as follow_id,
                f.is_active,
                f.created_at
            FROM follows f
            JOIN users u1 ON f.follower_id = u1.id
            JOIN users u2 ON f.following_id = u2.id
            ORDER BY f.created_at DESC
        ''', conn)
        print(users_follows.to_string())
        
        conn.close()
        
    except Exception as e:
        print(f"Error checking database: {e}")

if __name__ == "__main__":
    check_copy_trades()
