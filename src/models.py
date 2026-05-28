"""
输血事件数据模型
定义输血全过程的事件类型和SQLite表结构
"""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional


class TransfusionEventType(Enum):
    """输血事件类型枚举"""
    BLOOD_BANK_ISSUED = "blood_bank_issued"       # 血库发出
    IN_TRANSPORT = "in_transport"                   # 运送中
    WARD_RECEIVED = "ward_received"                # 病房签收
    TRANSFUSION_START = "transfusion_start"         # 输血开始
    TRANSFUSION_END = "transfusion_end"             # 输血结束
    TRANSFUSION_REACTION = "transfusion_reaction"   # 输血反应


@dataclass
class BloodTransfusionEvent:
    """输血事件数据类"""
    event_id: str                    # 事件ID
    blood_bag_id: str                # 血袋条码
    patient_id: str                  # 患者ID
    event_type: TransfusionEventType # 事件类型
    timestamp: datetime             # 发生时间
    registered_time: datetime       # 登记时间
    registered_by: str              # 登记人
    responsible_dept: str           # 责任科室
    notes: Optional[str] = None     # 备注

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "event_id": self.event_id,
            "blood_bag_id": self.blood_bag_id,
            "patient_id": self.patient_id,
            "event_type": self.event_type.value,
            "timestamp": self.timestamp.isoformat(),
            "registered_time": self.registered_time.isoformat(),
            "registered_by": self.registered_by,
            "responsible_dept": self.responsible_dept,
            "notes": self.notes
        }


@dataclass
class TransfusionReaction:
    """输血反应记录"""
    reaction_id: str                 # 反应ID
    blood_bag_id: str               # 血袋ID
    patient_id: str                 # 患者ID
    reaction_type: str              # 反应类型
    occurred_time: datetime         # 发生时间
    reported_time: datetime        # 上报时间
    reported_by: str               # 上报人
    severity: str                   # 严重程度
    investigation_conclusion: Optional[str] = None  # 调查结论

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "reaction_id": self.reaction_id,
            "blood_bag_id": self.blood_bag_id,
            "patient_id": self.patient_id,
            "reaction_type": self.reaction_type,
            "occurred_time": self.occurred_time.isoformat(),
            "reported_time": self.reported_time.isoformat(),
            "reported_by": self.reported_by,
            "severity": self.severity,
            "investigation_conclusion": self.investigation_conclusion
        }


# 数据库建表SQL
CREATE_TRANSFUSION_EVENTS_TABLE = """
CREATE TABLE IF NOT EXISTS transfusion_events (
    event_id TEXT PRIMARY KEY,
    blood_bag_id TEXT NOT NULL,
    patient_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    registered_time TEXT NOT NULL,
    registered_by TEXT NOT NULL,
    responsible_dept TEXT NOT NULL,
    notes TEXT
);
"""

CREATE_TRANSFUSION_REACTIONS_TABLE = """
CREATE TABLE IF NOT EXISTS transfusion_reactions (
    reaction_id TEXT PRIMARY KEY,
    blood_bag_id TEXT NOT NULL,
    patient_id TEXT NOT NULL,
    reaction_type TEXT NOT NULL,
    occurred_time TEXT NOT NULL,
    reported_time TEXT NOT NULL,
    reported_by TEXT NOT NULL,
    severity TEXT NOT NULL,
    investigation_conclusion TEXT
);
"""

# 用于创建索引以提高查询性能
CREATE_INDEXES = """
CREATE INDEX IF NOT EXISTS idx_blood_bag_id ON transfusion_events(blood_bag_id);
CREATE INDEX IF NOT EXISTS idx_patient_id ON transfusion_events(patient_id);
CREATE INDEX IF NOT EXISTS idx_event_type ON transfusion_events(event_type);
CREATE INDEX IF NOT EXISTS idx_timestamp ON transfusion_events(timestamp);
CREATE INDEX IF NOT EXISTS idx_reactions_blood_bag ON transfusion_reactions(blood_bag_id);
"""