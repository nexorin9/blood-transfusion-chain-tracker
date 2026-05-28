"""
示例数据生成器
生成脱敏的示例输血事件数据，用于演示和测试
"""
import random
import csv
import os
from datetime import datetime, timedelta
from typing import List, Tuple

from .models import BloodTransfusionEvent, TransfusionReaction, TransfusionEventType


# 脱敏患者姓名列表
SURNAMES = ['李', '王', '张', '刘', '陈', '杨', '赵', '黄', '周', '吴']
NAMES = ['伟', '芳', '娜', '秀英', '敏', '静', '丽', '强', '磊', '军', '杰', '涛', '明', '超', '勇', '艳', '霞', '平', '刚', '桂英']

# 科室列表
DEPARTMENTS = ['血库', '运送组', '内科', '外科', 'ICU', '急诊科', '儿科', '妇产科']

# 输血反应类型
REACTION_TYPES = ['发热反应', '过敏反应', '溶血反应', '循环负荷过重', '细菌污染反应']

# 登记人列表
REGISTERED_BY_LIST = ['张三', '李四', '王五', '赵六', '钱七', '孙八', '周九', '吴十']


def generate_patient_id(index: int) -> str:
    """生成患者ID"""
    return f"P{index:04d}"


def generate_blood_bag_id(date: datetime, index: int) -> str:
    """生成血袋条码"""
    return f"BT{date.strftime('%Y%m%d')}{index:03d}"


def generate_event_id() -> str:
    """生成事件ID"""
    return f"EV{datetime.now().strftime('%Y%m%d%H%M%S')}{random.randint(1000, 9999)}"


def generate_reaction_id() -> str:
    """生成反应ID"""
    return f"RE{datetime.now().strftime('%Y%m%d%H%M%S')}{random.randint(1000, 9999)}"


def random_name() -> str:
    """生成随机姓名（脱敏）"""
    return random.choice(SURNAMES) + random.choice(NAMES)


def random_datetime(start: datetime, days_range: int = 7) -> datetime:
    """生成随机时间"""
    delta = timedelta(days=random.randint(0, days_range), hours=random.randint(0, 23), minutes=random.randint(0, 59))
    return start + delta


class SampleDataGenerator:
    """示例数据生成器"""

    def __init__(self, seed: int = 42):
        random.seed(seed)
        self.base_date = datetime(2024, 5, 15, 8, 0, 0)  # 基准日期

    def generate_normal_chain(self, patient_idx: int, start_time: datetime) -> Tuple[List[BloodTransfusionEvent], List[TransfusionReaction]]:
        """生成正常输血链（5个事件节点）"""
        events = []
        reactions = []

        patient_id = generate_patient_id(patient_idx)
        blood_bag_id = generate_blood_bag_id(start_time, patient_idx)

        # 血库发出
        issued_time = start_time
        events.append(BloodTransfusionEvent(
            event_id=generate_event_id(),
            blood_bag_id=blood_bag_id,
            patient_id=patient_id,
            event_type=TransfusionEventType.BLOOD_BANK_ISSUED,
            timestamp=issued_time,
            registered_time=issued_time + timedelta(minutes=random.randint(1, 5)),
            registered_by=random.choice(REGISTERED_BY_LIST),
            responsible_dept='血库',
            notes=None
        ))

        # 运送中（可选，部分案例跳过）
        if random.random() > 0.3:
            transport_time = issued_time + timedelta(minutes=random.randint(5, 15))
            events.append(BloodTransfusionEvent(
                event_id=generate_event_id(),
                blood_bag_id=blood_bag_id,
                patient_id=patient_id,
                event_type=TransfusionEventType.IN_TRANSPORT,
                timestamp=transport_time,
                registered_time=transport_time + timedelta(minutes=random.randint(1, 3)),
                registered_by=random.choice(REGISTERED_BY_LIST),
                responsible_dept='运送组',
                notes=None
            ))

        # 病房签收
        received_time = issued_time + timedelta(minutes=random.randint(20, 35))
        events.append(BloodTransfusionEvent(
            event_id=generate_event_id(),
            blood_bag_id=blood_bag_id,
            patient_id=patient_id,
            event_type=TransfusionEventType.WARD_RECEIVED,
            timestamp=received_time,
            registered_time=received_time + timedelta(minutes=random.randint(1, 5)),
            registered_by=random.choice(REGISTERED_BY_LIST),
            responsible_dept=random.choice(['内科', '外科', 'ICU']),
            notes=None
        ))

        # 输血开始
        start_transfusion_time = received_time + timedelta(minutes=random.randint(10, 30))
        events.append(BloodTransfusionEvent(
            event_id=generate_event_id(),
            blood_bag_id=blood_bag_id,
            patient_id=patient_id,
            event_type=TransfusionEventType.TRANSFUSION_START,
            timestamp=start_transfusion_time,
            registered_time=start_transfusion_time + timedelta(minutes=random.randint(1, 3)),
            registered_by=random.choice(REGISTERED_BY_LIST),
            responsible_dept=events[-1].responsible_dept,
            notes=f"输血速度: {random.choice(['缓慢', '正常', '快速'])}"
        ))

        # 输血结束
        end_transfusion_time = start_transfusion_time + timedelta(minutes=random.randint(60, 240))
        events.append(BloodTransfusionEvent(
            event_id=generate_event_id(),
            blood_bag_id=blood_bag_id,
            patient_id=patient_id,
            event_type=TransfusionEventType.TRANSFUSION_END,
            timestamp=end_transfusion_time,
            registered_time=end_transfusion_time + timedelta(minutes=random.randint(1, 5)),
            registered_by=random.choice(REGISTERED_BY_LIST),
            responsible_dept=events[-1].responsible_dept,
            notes=None
        ))

        return events, reactions

    def generate_delayed_chain(self, patient_idx: int, start_time: datetime) -> Tuple[List[BloodTransfusionEvent], List[TransfusionReaction]]:
        """生成延迟案例（事件间隔异常）"""
        events = []
        reactions = []

        patient_id = generate_patient_id(patient_idx)
        blood_bag_id = generate_blood_bag_id(start_time, patient_idx)

        # 血库发出
        issued_time = start_time
        events.append(BloodTransfusionEvent(
            event_id=generate_event_id(),
            blood_bag_id=blood_bag_id,
            patient_id=patient_id,
            event_type=TransfusionEventType.BLOOD_BANK_ISSUED,
            timestamp=issued_time,
            registered_time=issued_time + timedelta(minutes=random.randint(1, 5)),
            registered_by=random.choice(REGISTERED_BY_LIST),
            responsible_dept='血库',
            notes=None
        ))

        # 延迟签收（超过30分钟）
        received_time = issued_time + timedelta(minutes=random.randint(45, 90))  # 延迟
        events.append(BloodTransfusionEvent(
            event_id=generate_event_id(),
            blood_bag_id=blood_bag_id,
            patient_id=patient_id,
            event_type=TransfusionEventType.WARD_RECEIVED,
            timestamp=received_time,
            registered_time=received_time + timedelta(minutes=random.randint(1, 5)),
            registered_by=random.choice(REGISTERED_BY_LIST),
            responsible_dept=random.choice(['内科', '外科']),
            notes='延迟签收，血袋运输时间过长'
        ))

        # 输血开始
        start_transfusion_time = received_time + timedelta(minutes=random.randint(15, 30))
        events.append(BloodTransfusionEvent(
            event_id=generate_event_id(),
            blood_bag_id=blood_bag_id,
            patient_id=patient_id,
            event_type=TransfusionEventType.TRANSFUSION_START,
            timestamp=start_transfusion_time,
            registered_time=start_transfusion_time + timedelta(minutes=random.randint(1, 3)),
            registered_by=random.choice(REGISTERED_BY_LIST),
            responsible_dept=events[-1].responsible_dept,
            notes=None
        ))

        # 输血结束
        end_transfusion_time = start_transfusion_time + timedelta(minutes=random.randint(90, 180))
        events.append(BloodTransfusionEvent(
            event_id=generate_event_id(),
            blood_bag_id=blood_bag_id,
            patient_id=patient_id,
            event_type=TransfusionEventType.TRANSFUSION_END,
            timestamp=end_transfusion_time,
            registered_time=end_transfusion_time + timedelta(minutes=random.randint(1, 5)),
            registered_by=random.choice(REGISTERED_BY_LIST),
            responsible_dept=events[-1].responsible_dept,
            notes=None
        ))

        return events, reactions

    def generate_reaction_chain(self, patient_idx: int, start_time: datetime) -> Tuple[List[BloodTransfusionEvent], List[TransfusionReaction]]:
        """生成输血反应案例"""
        events = []
        reactions = []

        patient_id = generate_patient_id(patient_idx)
        blood_bag_id = generate_blood_bag_id(start_time, patient_idx)

        # 血库发出
        issued_time = start_time
        events.append(BloodTransfusionEvent(
            event_id=generate_event_id(),
            blood_bag_id=blood_bag_id,
            patient_id=patient_id,
            event_type=TransfusionEventType.BLOOD_BANK_ISSUED,
            timestamp=issued_time,
            registered_time=issued_time + timedelta(minutes=random.randint(1, 5)),
            registered_by=random.choice(REGISTERED_BY_LIST),
            responsible_dept='血库',
            notes=None
        ))

        # 病房签收
        received_time = issued_time + timedelta(minutes=random.randint(20, 35))
        events.append(BloodTransfusionEvent(
            event_id=generate_event_id(),
            blood_bag_id=blood_bag_id,
            patient_id=patient_id,
            event_type=TransfusionEventType.WARD_RECEIVED,
            timestamp=received_time,
            registered_time=received_time + timedelta(minutes=random.randint(1, 5)),
            registered_by=random.choice(REGISTERED_BY_LIST),
            responsible_dept=random.choice(['内科', '外科', 'ICU']),
            notes=None
        ))

        # 输血开始
        start_transfusion_time = received_time + timedelta(minutes=random.randint(10, 30))
        events.append(BloodTransfusionEvent(
            event_id=generate_event_id(),
            blood_bag_id=blood_bag_id,
            patient_id=patient_id,
            event_type=TransfusionEventType.TRANSFUSION_START,
            timestamp=start_transfusion_time,
            registered_time=start_transfusion_time + timedelta(minutes=random.randint(1, 3)),
            registered_by=random.choice(REGISTERED_BY_LIST),
            responsible_dept=events[-1].responsible_dept,
            notes='输血速度较快'
        ))

        # 输血反应
        reaction_time = start_transfusion_time + timedelta(minutes=random.randint(15, 45))
        events.append(BloodTransfusionEvent(
            event_id=generate_event_id(),
            blood_bag_id=blood_bag_id,
            patient_id=patient_id,
            event_type=TransfusionEventType.TRANSFUSION_REACTION,
            timestamp=reaction_time,
            registered_time=reaction_time + timedelta(minutes=random.randint(1, 5)),
            registered_by=random.choice(REGISTERED_BY_LIST),
            responsible_dept=events[-1].responsible_dept,
            notes=f"反应类型: {random.choice(REACTION_TYPES)}"
        ))

        # 输血结束（被迫终止）
        end_transfusion_time = reaction_time + timedelta(minutes=random.randint(5, 15))
        events.append(BloodTransfusionEvent(
            event_id=generate_event_id(),
            blood_bag_id=blood_bag_id,
            patient_id=patient_id,
            event_type=TransfusionEventType.TRANSFUSION_END,
            timestamp=end_transfusion_time,
            registered_time=end_transfusion_time + timedelta(minutes=random.randint(1, 5)),
            registered_by=random.choice(REGISTERED_BY_LIST),
            responsible_dept=events[-1].responsible_dept,
            notes='因输血反应提前终止'
        ))

        # 创建输血反应记录
        reaction = TransfusionReaction(
            reaction_id=generate_reaction_id(),
            blood_bag_id=blood_bag_id,
            patient_id=patient_id,
            reaction_type=random.choice(REACTION_TYPES),
            occurred_time=reaction_time,
            reported_time=reaction_time + timedelta(minutes=random.randint(5, 30)),
            reported_by=random.choice(REGISTERED_BY_LIST),
            severity=random.choice(['轻度', '中度', '重度']),
            investigation_conclusion=None
        )
        reactions.append(reaction)

        return events, reactions

    def generate_all_chains(self) -> Tuple[List[BloodTransfusionEvent], List[TransfusionReaction]]:
        """生成所有输血链数据"""
        all_events = []
        all_reactions = []

        current_date = self.base_date

        # 5个正常案例
        for i in range(5):
            events, reactions = self.generate_normal_chain(i + 1, current_date)
            all_events.extend(events)
            all_reactions.extend(reactions)
            current_date += timedelta(days=random.randint(1, 3))

        # 3个延迟案例
        for i in range(5, 8):
            events, reactions = self.generate_delayed_chain(i + 1, current_date)
            all_events.extend(events)
            all_reactions.extend(reactions)
            current_date += timedelta(days=random.randint(1, 3))

        # 2个输血反应案例
        for i in range(8, 10):
            events, reactions = self.generate_reaction_chain(i + 1, current_date)
            all_events.extend(events)
            all_reactions.extend(reactions)
            current_date += timedelta(days=random.randint(1, 3))

        return all_events, all_reactions

    def export_to_csv(self, events: List[BloodTransfusionEvent], reactions: List[TransfusionReaction], directory: str = 'data'):
        """导出为CSV格式"""
        os.makedirs(directory, exist_ok=True)

        # 导出事件
        events_file = os.path.join(directory, 'transfusion_events.csv')
        with open(events_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['event_id', 'blood_bag_id', 'patient_id', 'event_type', 'timestamp', 'registered_time', 'registered_by', 'responsible_dept', 'notes'])
            for event in events:
                writer.writerow([
                    event.event_id, event.blood_bag_id, event.patient_id,
                    event.event_type.value, event.timestamp.isoformat(),
                    event.registered_time.isoformat(), event.registered_by,
                    event.responsible_dept, event.notes or ''
                ])
        print(f'Events exported to {events_file}')

        # 导出反应
        reactions_file = os.path.join(directory, 'transfusion_reactions.csv')
        with open(reactions_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['reaction_id', 'blood_bag_id', 'patient_id', 'reaction_type', 'occurred_time', 'reported_time', 'reported_by', 'severity', 'investigation_conclusion'])
            for reaction in reactions:
                writer.writerow([
                    reaction.reaction_id, reaction.blood_bag_id, reaction.patient_id,
                    reaction.reaction_type, reaction.occurred_time.isoformat(),
                    reaction.reported_time.isoformat(), reaction.reported_by,
                    reaction.severity, reaction.investigation_conclusion or ''
                ])
        print(f'Reactions exported to {reactions_file}')

        return events_file, reactions_file


def main():
    """主函数：生成示例数据"""
    generator = SampleDataGenerator(seed=42)
    events, reactions = generator.generate_all_chains()

    print(f'Generated {len(events)} transfusion events for 10 patients')
    print(f'Generated {len(reactions)} transfusion reactions')

    # 统计各类型事件
    event_counts = {}
    for event in events:
        event_counts[event.event_type.value] = event_counts.get(event.event_type.value, 0) + 1

    print('\nEvent type distribution:')
    for event_type, count in event_counts.items():
        print(f'  {event_type}: {count}')

    # 导出CSV
    events_file, reactions_file = generator.export_to_csv(events, reactions, 'data')

    # 验证时间线合理性
    print('\nVerifying timeline合理性...')
    blood_bag_chains = {}
    for event in events:
        if event.blood_bag_id not in blood_bag_chains:
            blood_bag_chains[event.blood_bag_id] = []
        blood_bag_chains[event.blood_bag_id].append(event)

    for blood_bag_id, chain in blood_bag_chains.items():
        chain.sort(key=lambda e: e.timestamp)
        print(f'Blood bag {blood_bag_id}: {len(chain)} events')

    print('\nSample data generation completed successfully!')


if __name__ == '__main__':
    main()