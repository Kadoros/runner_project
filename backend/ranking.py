import redis
from datetime import date
from sqlalchemy.orm import Session
from sqlalchemy import func
from models.records import Record
from models.score import Score
from models.user import User
from crud.deadline_crud import generate_deadline_id

# Redis 연결
redis_client = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

def get_ranking_key(content_type: str) -> str:
    """현재 시즌의 랭킹 키를 생성"""
    return f"ranking:{generate_deadline_id()}:{content_type}"

def get_awards_key() -> str:
    """현재 시즌의 어워드 키를 생성"""
    return f"awards:{generate_deadline_id()}"

def calculate_user_scores_by_content_type(db: Session, content_type: str) -> dict:
    """특정 content_type(event_type)의 사용자별 점수 계산"""
    user_scores = {}
    
    # 해당 event_type의 기록들을 event_id별로 그룹핑하여 조회
    records = db.query(Record).filter(Record.event_type == content_type).all()
    
    # event_id별로 그룹핑
    events = {}
    for record in records:
        if record.event_id not in events:
            events[record.event_id] = []
        events[record.event_id].append(record)
    
    # 등수별 점수 매핑 (1등: 100점, 2등: 80점, 3등: 60점, ...)
    rank_scores = {
        1: 100, 2: 80, 3: 60, 4: 45, 5: 35,
        6: 28, 7: 22, 8: 17, 9: 13, 10: 10
    }
    
    # 각 이벤트별로 랭킹 계산
    for event_id, event_records in events.items():
        # 각 학생의 최고 기록만 선택 (같은 학생이 같은 이벤트에서 여러 기록을 가질 수 있음)
        student_best_records = {}
        for record in event_records:
            if record.student_id not in student_best_records or record.time < student_best_records[record.student_id].time:
                student_best_records[record.student_id] = record
        
        # 최고 기록들을 시간 순으로 정렬 (짧은 시간이 1등)
        best_records = list(student_best_records.values())
        best_records.sort(key=lambda x: x.time)
        
        # 해당 이벤트에서의 순위별 점수 부여
        for rank, record in enumerate(best_records, 1):
            student_id = record.student_id
            score = rank_scores.get(rank, max(1, 11 - rank))  # 10등 이후는 점수 감소
            
            if student_id not in user_scores:
                user_scores[student_id] = 0
            user_scores[student_id] += score
    
    # Scores 테이블에서 현재 학기 점수 추가
    from crud.score_crud import get_score_by_student_id
    
    for student_id in user_scores.keys():
        score_info = get_score_by_student_id(student_id, db)
        additional_score = score_info.score if hasattr(score_info, 'score') else 0
        user_scores[student_id] += additional_score
    
    return user_scores

def update_ranking(db: Session):
    """모든 event_type별 랭킹 업데이트"""
    # 모든 event_type 조회
    event_types = db.query(Record.event_type).distinct().all()
    event_types = [et[0] for et in event_types if et[0]]
    
    # 각 event_type별 랭킹 업데이트
    for event_type in event_types:
        ranking_key = get_ranking_key(event_type)
        
        # 기존 랭킹 삭제
        redis_client.delete(ranking_key)
        
        # 새로운 점수 계산
        user_scores = calculate_user_scores_by_content_type(db, event_type)
        
        # Redis에 저장
        if user_scores:
            redis_client.zadd(ranking_key, user_scores)
            # 7일 후 만료 설정
            redis_client.expire(ranking_key, 7 * 24 * 60 * 60)
    
    # Awards 업데이트 (MVP, Most Improved)
    update_awards(db)

def is_ranking_exists(content_type: str) -> bool:
    """특정 content_type의 랭킹이 Redis에 존재하는지 확인"""
    ranking_key = get_ranking_key(content_type)
    return redis_client.exists(ranking_key) == 1

def get_user_rank(user_id: str, content_type: str, db: Session) -> dict:
    """특정 사용자의 랭킹 정보 조회"""
    ranking_key = get_ranking_key(content_type)
    
    # 사용자 점수 조회
    score = redis_client.zscore(ranking_key, user_id)
    if score is None:
        return {"rank": None, "name": "", "total_users": 0}
    
    # 사용자 랭킹 조회 (0-based이므로 +1)
    rank = redis_client.zrevrank(ranking_key, user_id)
    if rank is None:
        return {"rank": None, "name": "", "total_users": 0}
    
    # 사용자 정보 조회
    user = db.query(User).filter(User.user_id == user_id).first()
    name = f"{user.first_name} {user.sur_name}({user_id})" if user else f"({user_id})"
    
    # 전체 사용자 수
    total_users = redis_client.zcard(ranking_key)
    
    return {
        "rank": rank + 1,
        "name": name,
        "total_users": total_users
    }

def get_top_rankings(content_type: str, limit: int = 10, db: Session = None) -> list:
    """상위 랭킹 조회"""
    ranking_key = get_ranking_key(content_type)
    
    # 상위 N명 조회 (점수 높은 순)
    top_users = redis_client.zrevrange(ranking_key, 0, limit - 1, withscores=True)
    
    rankings = []
    for rank, (user_id, score) in enumerate(top_users, 1):
        # 사용자 정보 조회
        name = f"({user_id})"  # 기본값
        if db:
            user = db.query(User).filter(User.user_id == user_id).first()
            if user:
                name = f"{user.first_name} {user.sur_name}({user_id})"
        
        rankings.append({
            "rank": rank,
            "name": name
        })
    
    return rankings

def get_rankings_by_content_type(db: Session, content_type: str, limit: int = 10) -> list:
    """content_type별 랭킹 조회 (Redis에서 직접 조회)"""
    return get_top_rankings(content_type, limit, db)

def get_content_type_winners(db: Session) -> dict:
    """각 event_type별 1등 조회"""
    winners = {}
    
    # 모든 event_type 조회
    event_types = db.query(Record.event_type).distinct().all()
    event_types = [et[0] for et in event_types if et[0]]
    
    for event_type in event_types:
        rankings = get_top_rankings(event_type, limit=1, db=db)
        if rankings:
            winners[event_type] = rankings[0]
    
    return winners

def should_update_ranking(db: Session) -> bool:
    """랭킹 업데이트가 필요한지 확인"""
    from crud.deadline_crud import get_deadline
    
    # 현재 시즌의 데드라인 조회
    deadline_record = get_deadline(db)
    
    if not deadline_record:
        return False
    
    # 데드라인이 지났는지 확인
    return deadline_record.deadline < date.today()

def calculate_mvp(db: Session) -> dict:
    """MVP 계산 - 모든 종목의 점수를 합해서 가장 높은 점수를 받은 학생"""
    all_user_scores = {}
    
    # 모든 event_type 조회
    event_types = db.query(Record.event_type).distinct().all()
    event_types = [et[0] for et in event_types if et[0]]
    
    # 각 종목별 점수를 모두 합산 (Scores 테이블 점수 제외)
    for event_type in event_types:
        user_scores = calculate_user_scores_by_content_type_without_scores(db, event_type)
        for user_id, score in user_scores.items():
            if user_id not in all_user_scores:
                all_user_scores[user_id] = 0
            all_user_scores[user_id] += score
    
    # 모든 학생에게 Scores 테이블 점수를 한 번만 추가
    from crud.score_crud import get_score_by_student_id
    
    for student_id in all_user_scores.keys():
        score_info = get_score_by_student_id(student_id, db)
        additional_score = score_info.score if hasattr(score_info, 'score') else 0
        all_user_scores[student_id] += additional_score
    
    if not all_user_scores:
        return None
    
    # 가장 높은 점수를 받은 학생 찾기
    mvp_user_id = max(all_user_scores.items(), key=lambda x: x[1])[0]
    
    # 사용자 정보 조회
    user = db.query(User).filter(User.user_id == mvp_user_id).first()
    if user:
        return {"name": f"{user.first_name} {user.sur_name}"}
    return None

def calculate_user_scores_by_content_type_without_scores(db: Session, content_type: str) -> dict:
    """특정 content_type(event_type)의 사용자별 점수 계산 (Scores 테이블 점수 제외)"""
    user_scores = {}
    
    # 해당 event_type의 기록들을 event_id별로 그룹핑하여 조회
    records = db.query(Record).filter(Record.event_type == content_type).all()
    
    # event_id별로 그룹핑
    events = {}
    for record in records:
        if record.event_id not in events:
            events[record.event_id] = []
        events[record.event_id].append(record)
    
    # 등수별 점수 매핑 (1등: 100점, 2등: 80점, 3등: 60점, ...)
    rank_scores = {
        1: 100, 2: 80, 3: 60, 4: 45, 5: 35,
        6: 28, 7: 22, 8: 17, 9: 13, 10: 10
    }
    
    # 각 이벤트별로 랭킹 계산
    for event_id, event_records in events.items():
        # 각 학생의 최고 기록만 선택 (같은 학생이 같은 이벤트에서 여러 기록을 가질 수 있음)
        student_best_records = {}
        for record in event_records:
            if record.student_id not in student_best_records or record.time < student_best_records[record.student_id].time:
                student_best_records[record.student_id] = record
        
        # 최고 기록들을 시간 순으로 정렬 (짧은 시간이 1등)
        best_records = list(student_best_records.values())
        best_records.sort(key=lambda x: x.time)
        
        # 해당 이벤트에서의 순위별 점수 부여
        for rank, record in enumerate(best_records, 1):
            student_id = record.student_id
            score = rank_scores.get(rank, max(1, 11 - rank))  # 10등 이후는 점수 감소
            
            if student_id not in user_scores:
                user_scores[student_id] = 0
            user_scores[student_id] += score
    
    return user_scores

def calculate_most_improved(db: Session) -> dict:
    """Most Improved 계산 - 이벤트 날짜 순서로 같은 종목에서 이전 기록 대비 단축된 시간의 누적이 가장 큰 학생"""
    from models.event import Event
    
    improvements = {}
    
    # 모든 학생 조회
    student_ids = db.query(Record.student_id).distinct().all()
    student_ids = [sid[0] for sid in student_ids if sid[0]]
    
    for student_id in student_ids:
        # 해당 학생의 모든 기록을 이벤트 정보와 함께 조회하고 날짜순으로 정렬
        student_records = db.query(Record, Event).join(Event, Record.event_id == Event.event_id)\
                           .filter(Record.student_id == student_id)\
                           .order_by(Event.date, Record.event_id)\
                           .all()
        
        if len(student_records) < 2:
            continue
        
        # event_type별로 이벤트들을 그룹핑 (같은 종목끼리만 비교)
        event_type_records = {}
        for record, event in student_records:
            if record.event_type not in event_type_records:
                event_type_records[record.event_type] = []
            event_type_records[record.event_type].append((record, event))
        
        # 각 종목별로 시간 개선도 계산
        for event_type, records_events in event_type_records.items():
            if len(records_events) < 2:  # 해당 종목에 이벤트가 2개 미만이면 개선도 계산 불가
                continue

            # 날짜순으로 정렬되어 있으므로 순차적으로 비교
            for i in range(1, len(records_events)):
                current_record, current_event = records_events[i]
                previous_record, previous_event = records_events[i-1]
                
                # 현재 이벤트에서 이전 이벤트보다 시간이 단축되었을 때만 개선으로 인정
                if current_record.time < previous_record.time:
                    improvement = previous_record.time - current_record.time
                    
                    if student_id not in improvements:
                        improvements[student_id] = 0
                    improvements[student_id] += improvement
    
    if not improvements:
        return None
    
    # 가장 많이 개선된 학생 찾기 (총 누적 개선량이 가장 큰 학생)
    most_improved_user_id = max(improvements.items(), key=lambda x: x[1])[0]
    
    # 사용자 정보 조회
    user = db.query(User).filter(User.user_id == most_improved_user_id).first()
    if user:
        return {"name": f"{user.first_name} {user.sur_name}"}
    return None

def update_awards(db: Session):
    """어워드 정보 업데이트 (MVP, Most Improved)"""
    awards_key = get_awards_key()
    
    # MVP 계산
    mvp = calculate_mvp(db)
    if mvp:
        redis_client.hset(awards_key, "mvp", mvp["name"])
    
    # Most Improved 계산
    most_improved = calculate_most_improved(db)
    if most_improved:
        redis_client.hset(awards_key, "most_improved", most_improved["name"])
    
    # 7일 후 만료 설정
    redis_client.expire(awards_key, 7 * 24 * 60 * 60)

def set_coach_award(student_id: str, db: Session):
    """코치 어워드 설정"""
    awards_key = get_awards_key()
    
    # 사용자 정보 조회
    user = db.query(User).filter(User.user_id == student_id).first()
    if not user:
        raise ValueError(f"Student with ID {student_id} not found")
    
    # 이름 조합
    student_name = f"{user.first_name} {user.sur_name}"
    
    redis_client.hset(awards_key, "coach_award", student_name)
    # 7일 후 만료 설정
    redis_client.expire(awards_key, 7 * 24 * 60 * 60)

def get_awards() -> dict:
    """모든 어워드 정보 조회"""
    awards_key = get_awards_key()
    
    awards_data = redis_client.hgetall(awards_key)
    
    # 기본 구조로 반환
    awards = {
        "mvp": {"name": awards_data.get("mvp", "")},
        "most_improved": {"name": awards_data.get("most_improved", "")},
        "coach_award": {"name": awards_data.get("coach_award", "")}
    }
    
    return awards