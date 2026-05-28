"""
数据库操作层
实现输血事件的CRUD操作和查询接口
"""
import sqlite3
from datetime import datetime
from typing import List, Optional, Dict, Any
from contextlib import contextmanager

from .models import (
    BloodTransfusionEvent,
    TransfusionReaction,
    TransfusionEventType,
    CREATE_TRANSFUSION_EVENTS_TABLE,
    CREATE_TRANSFUSION_REACTIONS_TABLE,
    CREATE_INDEXES
)


class DatabaseManager:
    """数据库管理器"""

    def __init__(self, db_path: str = "data/transfusion.db"):
        """初始化数据库管理器

        Args:
            db_path: 数据库文件路径
        """
        self.db_path = db_path
        self._init_database()

    @contextmanager
    def _get_connection(self):
        """获取数据库连接的上下文管理器"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_database(self):
        """初始化数据库表结构"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.executescript(CREATE_TRANSFUSION_EVENTS_TABLE)
            cursor.executescript(CREATE_TRANSFUSION_REACTIONS_TABLE)
            cursor.executescript(CREATE_INDEXES)

    def insert_event(self, event: BloodTransfusionEvent) -> bool:
        """插入单个输血事件

        Args:
            event: 输血事件对象

        Returns:
            是否插入成功
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO transfusion_events
                (event_id, blood_bag_id, patient_id, event_type, timestamp, registered_time, registered_by, responsible_dept, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event.event_id,
                    event.blood_bag_id,
                    event.patient_id,
                    event.event_type.value,
                    event.timestamp.isoformat(),
                    event.registered_time.isoformat(),
                    event.registered_by,
                    event.responsible_dept,
                    event.notes
                )
            )
            return cursor.rowcount > 0

    def insert_reaction(self, reaction: TransfusionReaction) -> bool:
        """插入输血反应记录

        Args:
            reaction: 输血反应对象

        Returns:
            是否插入成功
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO transfusion_reactions
                (reaction_id, blood_bag_id, patient_id, reaction_type, occurred_time, reported_time, reported_by, severity, investigation_conclusion)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    reaction.reaction_id,
                    reaction.blood_bag_id,
                    reaction.patient_id,
                    reaction.reaction_type,
                    reaction.occurred_time.isoformat(),
                    reaction.reported_time.isoformat(),
                    reaction.reported_by,
                    reaction.severity,
                    reaction.investigation_conclusion
                )
            )
            return cursor.rowcount > 0

    def _row_to_event(self, row: sqlite3.Row) -> BloodTransfusionEvent:
        """将数据库行转换为 BloodTransfusionEvent 对象"""
        return BloodTransfusionEvent(
            event_id=row['event_id'],
            blood_bag_id=row['blood_bag_id'],
            patient_id=row['patient_id'],
            event_type=TransfusionEventType(row['event_type']),
            timestamp=datetime.fromisoformat(row['timestamp']),
            registered_time=datetime.fromisoformat(row['registered_time']),
            registered_by=row['registered_by'],
            responsible_dept=row['responsible_dept'],
            notes=row['notes']
        )

    def _row_to_reaction(self, row: sqlite3.Row) -> TransfusionReaction:
        """将数据库行转换为 TransfusionReaction 对象"""
        return TransfusionReaction(
            reaction_id=row['reaction_id'],
            blood_bag_id=row['blood_bag_id'],
            patient_id=row['patient_id'],
            reaction_type=row['reaction_type'],
            occurred_time=datetime.fromisoformat(row['occurred_time']),
            reported_time=datetime.fromisoformat(row['reported_time']),
            reported_by=row['reported_by'],
            severity=row['severity'],
            investigation_conclusion=row['investigation_conclusion']
        )

    def get_events_by_blood_bag(self, blood_bag_id: str) -> List[BloodTransfusionEvent]:
        """按血袋号查询完整事件链

        Args:
            blood_bag_id: 血袋条码

        Returns:
            按时间排序的事件列表
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM transfusion_events
                WHERE blood_bag_id = ?
                ORDER BY timestamp ASC
                """,
                (blood_bag_id,)
            )
            rows = cursor.fetchall()
            return [self._row_to_event(row) for row in rows]

    def get_events_by_patient(self, patient_id: str) -> List[BloodTransfusionEvent]:
        """按患者ID查询所有输血记录

        Args:
            patient_id: 患者ID

        Returns:
            按时间排序的事件列表
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM transfusion_events
                WHERE patient_id = ?
                ORDER BY timestamp ASC
                """,
                (patient_id,)
            )
            rows = cursor.fetchall()
            return [self._row_to_event(row) for row in rows]

    def get_reactions(self, blood_bag_id: Optional[str] = None) -> List[TransfusionReaction]:
        """查询输血反应记录

        Args:
            blood_bag_id: 可选的血袋条码过滤条件

        Returns:
            输血反应列表
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            if blood_bag_id:
                cursor.execute(
                    """
                    SELECT * FROM transfusion_reactions
                    WHERE blood_bag_id = ?
                    ORDER BY occurred_time ASC
                    """,
                    (blood_bag_id,)
                )
            else:
                cursor.execute(
                    """
                    SELECT * FROM transfusion_reactions
                    ORDER BY occurred_time ASC
                    """
                )
            rows = cursor.fetchall()
            return [self._row_to_reaction(row) for row in rows]

    def search_events(
        self,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
        event_type: Optional[TransfusionEventType] = None,
        department: Optional[str] = None,
        blood_bag_id: Optional[str] = None,
        patient_id: Optional[str] = None
    ) -> List[BloodTransfusionEvent]:
        """多条件组合查询输血事件

        Args:
            date_from: 开始时间
            date_to: 结束时间
            event_type: 事件类型
            department: 责任科室
            blood_bag_id: 血袋条码
            patient_id: 患者ID

        Returns:
            匹配条件的事件列表
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # 构建查询条件
            conditions = []
            params = []

            if date_from:
                conditions.append("timestamp >= ?")
                params.append(date_from.isoformat())

            if date_to:
                conditions.append("timestamp <= ?")
                params.append(date_to.isoformat())

            if event_type:
                conditions.append("event_type = ?")
                params.append(event_type.value)

            if department:
                conditions.append("responsible_dept = ?")
                params.append(department)

            if blood_bag_id:
                conditions.append("blood_bag_id = ?")
                params.append(blood_bag_id)

            if patient_id:
                conditions.append("patient_id = ?")
                params.append(patient_id)

            # 构建SQL
            sql = "SELECT * FROM transfusion_events"
            if conditions:
                sql += " WHERE " + " AND ".join(conditions)
            sql += " ORDER BY timestamp ASC"

            cursor.execute(sql, params)
            rows = cursor.fetchall()
            return [self._row_to_event(row) for row in rows]

    def get_all_blood_bags(self) -> List[str]:
        """获取所有血袋条码（去重）"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT blood_bag_id FROM transfusion_events ORDER BY blood_bag_id")
            return [row[0] for row in cursor.fetchall()]

    def get_all_patients(self) -> List[str]:
        """获取所有患者ID（去重）"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT patient_id FROM transfusion_events ORDER BY patient_id")
            return [row[0] for row in cursor.fetchall()]

    def get_event_count(self) -> int:
        """获取事件总数"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM transfusion_events")
            return cursor.fetchone()[0]

    def get_reaction_count(self) -> int:
        """获取输血反应记录总数"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM transfusion_reactions")
            return cursor.fetchone()[0]

    def delete_event(self, event_id: str) -> bool:
        """删除指定事件"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM transfusion_events WHERE event_id = ?", (event_id,))
            return cursor.rowcount > 0

    def delete_reaction(self, reaction_id: str) -> bool:
        """删除指定输血反应记录"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM transfusion_reactions WHERE reaction_id = ?", (reaction_id,))
            return cursor.rowcount > 0


def main():
    """测试数据库操作层"""
    # 创建数据库管理器
    db = DatabaseManager("data/transfusion.db")

    # 插入测试事件
    test_event = BloodTransfusionEvent(
        event_id="EV20240515001",
        blood_bag_id="BT20240515001",
        patient_id="P0001",
        event_type=TransfusionEventType.BLOOD_BANK_ISSUED,
        timestamp=datetime(2024, 5, 15, 10, 0, 0),
        registered_time=datetime(2024, 5, 15, 10, 5, 0),
        registered_by="张三",
        responsible_dept="血库",
        notes="测试事件"
    )

    result = db.insert_event(test_event)
    print(f"Insert event: {'Success' if result else 'Failed'}")

    # 查询测试
    events = db.get_events_by_blood_bag("BT20240515001")
    print(f"Events by blood bag: {len(events)} found")

    patients = db.get_all_patients()
    print(f"All patients: {patients}")

    event_count = db.get_event_count()
    print(f"Total events: {event_count}")


if __name__ == "__main__":
    main()